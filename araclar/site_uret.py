#!/usr/bin/env python3
"""Web sitesini üretir (K-028): ciktilar/ altında

    index.html        ana sayfa: proje, sayılar, bütün bölümlere bağlantılar
    manevi.html      Kur'an ve hadis kartları (ayetler Arapça ve Diyanet mealiyle, vurgular aynı renkte) ve Risale-i Nur çizgeleri
    maddi/            her bilimsel yasa için ayrı sayfa (canlı görsel, denklem, çalışma prensibi...) ve
                      solda alanlara göre ağaç; görseller gorseller/canli/<kart>.js → canli/ (K-030)
    harita.html       ilişki haritası: kartlar, kavramlar, bağlantılar ve keşif adayları
    adaylar.html      keşif adayları (+ adaylar.csv)
    olgular.html      olgular: ayet, hadis ve Risale'nin vurguladığı maddi olgular, kaynaklarıyla (K-049)
    durum.html        ilerleme: kart ve bağlantı sayıları, tekrar eden doğrulama işleri, hakem bekleyen
                      bağlantılar, görseli ya da kavramı eksik kartlar (K-037)
    veritabani.html   veritabanı: indirme, korpuslar ve lisansları, tablolar, örnek sorgular
    site.css          ortak stil

Slaytlar siteye konmaz; gerekince yerelde slayt_uret.py + Quarto ile üretilir (K-030). Veri ciktilar/nizam.db'den okunur; önce
python araclar/vt_derle.py çalıştırılmalı. GitHub her birleştirmede siteyi derleyip yayınlar:
https://meaningshare.github.io/sanattaki-intizam/

Kullanım:
    python araclar/site_uret.py              # ciktilar/nizam.db → ciktilar/*.html
    python araclar/site_uret.py --vt baska.db --cikti baska/klasor
"""
from __future__ import annotations

import argparse
import csv
import html
import json
import os
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

import ortak
from slayt_uret import ETIKET

# GitHub'da derlenirken deponun güncel adı ortamdan gelir (depo yeniden adlandırılırsa bağlantılar bozulmasın)
DEPO = "https://github.com/" + os.environ.get("GITHUB_REPOSITORY", "meaningshare/sanattaki-intizam")
DOSYA_URL = DEPO + "/blob/main/"
SAYFALAR = [("index.html", "Ana sayfa"), ("esma.html", "Esmâ"), ("maksad.html", "Maksatlar"), ("manevi.html", "Manevi"), ("maddi/index.html", "Maddi"),
            ("harita.html", "İlişki haritası"), ("durum.html", "Durum"),
            ("veritabani.html", "Veritabanı")]
ROL_ADI = {"dayanak": "dayanak", "ornek": "örnek"}   # olgunun hakikatteki rolü (K-051)
TUR_ADI = {"ayet": "Kur'an", "hadis": "Hadisler", "risale": "Risale-i Nur", "yasa": "Bilim", "kavram": "Kavram", "olgu": "Olgu", "esma": "Esmâ", "maksad": "Maksat"}
TUR_SIRASI = ("ayet", "hadis", "yasa")   # kart türleri
KATALOG_TURLERI = ("ayet", "hadis", "risale")   # Manevi: iki kart türü ve çizgeler; bilimsel yasaların kendi bölümü var (maddi/)
DURUM_ADI = {"taslak": "taslak", "incelemede": "incelemede", "onayli": "onaylı"}
ADAY_DURUM = {"bekliyor": "İnceleme bekliyor", "kabul": "Kabul edildi (bağlantı oldu)",
              "bagli": "Kartlar zaten bağlı", "reddedildi": "Reddedildi", "ertelendi": "Ertelendi"}
KURAN_ADI = {"kaynak_metin": "kaynak metin", "klasik_tefsir": "klasik tefsir", "ekip_yorumu": "ekip yorumu"}
RENK_SAYISI = 8
e = html.escape


# --- Veri ---------------------------------------------------------------------

class Veri:
    def __init__(self, yol: Path):
        db = sqlite3.connect(yol)
        db.row_factory = sqlite3.Row
        q = lambda s, *a: db.execute(s, a).fetchall()  # noqa: E731
        self.meta = {r["anahtar"]: r["deger"] for r in q("SELECT * FROM meta")}
        self.dugum = {r["id"]: dict(r) | {"v": json.loads(r["veri"])} for r in q("SELECT * FROM dugum")}
        self.kenar = [dict(r) for r in q("SELECT * FROM kenar ORDER BY id")]
        self.turler = {r["ad"]: dict(r) for r in q("SELECT * FROM baglanti_turu")}
        self.kavram_bag = [dict(r) for r in q("SELECT * FROM dugum_kavram")]
        self.olgu_bag = [dict(r) for r in q("SELECT * FROM dugum_olgu")]
        self.esma_atif = [dict(r) for r in q("SELECT * FROM esma_atif ORDER BY rowid")]   # Esmâ (K-053)
        self.esma_fen = [dict(r) for r in q("SELECT * FROM esma_fen ORDER BY rowid")]
        self.fen_alan = [dict(r) for r in q("SELECT * FROM fen_alan ORDER BY rowid")]   # K-061
        self.esma_cevsen = [dict(r) for r in q("SELECT * FROM esma_cevsen ORDER BY rowid")]   # Cevşen (K-054)
        # Çizgeler (K-072, K-073): Risale-i Nur'un bölümleri
        self.cizgeler = sorted((dict(r) | {"v": json.loads(r["veri"])} for r in q("SELECT * FROM cizge")),
                               key=lambda c: (ortak.risale_sirasi(c["bolum"] + "/c001"), c["id"]))   # Onuncu Söz, sonra Zeyli
        self.cizge_olgu = [dict(r) for r in q("SELECT * FROM cizge_olgu ORDER BY rowid")]
        self.cizge_esma = [dict(r) for r in q("SELECT * FROM cizge_esma ORDER BY rowid")]
        self.cizge_maksad = [dict(r) for r in q("SELECT * FROM cizge_maksad ORDER BY rowid")]
        self.aday = [dict(r) | {"kanit_v": json.loads(r["kanit"] or "{}"), "turler_v": json.loads(r["olasi_turler"] or "[]")}
                     for r in q("SELECT * FROM aday ORDER BY durum != 'bekliyor', skor DESC, kimlik")]
        self.basari = [dict(r) for r in q("SELECT * FROM yontem_basarisi ORDER BY yontem")]
        self.korpus = [dict(r) for r in q("SELECT * FROM korpus ORDER BY ad")]
        self.kuran = {(r["sure"], r["ayet"]): r["metin"] for r in q(
            "SELECT sure, ayet, metin FROM ayet WHERE korpus = 'quran-ai-onbellek'")}
        self.meal = {(r["sure"], r["ayet"]): r["metin"] for r in q(
            "SELECT sure, ayet, metin FROM meal WHERE korpus = 'quran-ai-diyanet'")}
        self.capraz = [dict(r) for r in q(
            "SELECT tur, korpus_a, korpus_b, COUNT(*) n, SUM(esit) esit, AVG(benzerlik) ort FROM capraz_denetim "
            "GROUP BY tur, korpus_a, korpus_b")]
        self.tablolar = [(r["name"], db.execute(f'SELECT COUNT(*) FROM "{r["name"]}"').fetchone()[0])
                         for r in q("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE '%_ara%' "
                                    "AND name NOT LIKE 'sqlite_%' ORDER BY name")]
        self.gorunumler = [r["name"] for r in q("SELECT name FROM sqlite_master WHERE type = 'view' ORDER BY name")]
        self.boyut = yol.stat().st_size
        db.close()

    def kartlar(self, tur: str | None = None) -> list[dict]:
        return [d for d in self.dugum.values() if d["tur"] not in ("kavram", "olgu", "esma", "maksad") and (tur is None or d["tur"] == tur)]

    def esmalar(self) -> list[dict]:
        return [d for d in self.dugum.values() if d["tur"] == "esma"]

    def maksadlar(self) -> list[dict]:
        return [d for d in self.dugum.values() if d["tur"] == "maksad"]

    def olgular(self) -> list[dict]:
        return [d for d in self.dugum.values() if d["tur"] == "olgu"]

    def ad(self, kid: str) -> str:
        d = self.dugum.get(kid)
        return (d["ad_tr"] if d else None) or kid


# --- Ortak sayfa iskeleti -------------------------------------------------------

def kart_adresi(veri: "Veri", kid: str, kok: str = "") -> str:
    """Kartın sitedeki sayfası: yasa → maddi/<ad>.html, ayet ve hadis → manevi.html#<id>."""
    d = veri.dugum.get(kid)
    if d and d["tur"] == "yasa":
        return f"{kok}maddi/{bilim_dosyasi(d)}"
    return f"{kok}manevi.html#{kid}"


def cizge_dugum_adresi(veri: "Veri", cizge_id: str, dugum_id: str, kok: str = "") -> str:
    """Çizge sayfası; düğüm seçmeli bir kapının içindeyse o kapının paneline (ör. Onuncu Söz'ün kapıları)."""
    c = next(x for x in veri.cizgeler if x["id"] == cizge_id)
    dugumler = {d["id"]: d for d in c["v"]["dugumler"]}
    x, onceki = dugumler.get(dugum_id), None
    while x:
        ust = dugumler.get(x.get("ust"))
        if ust and ust.get("duzen") == "secmeli":
            return f'{kok}manevi/{cizge_dosyasi(c)}#{cizge_id.replace(".", "-")}-{x["id"]}'
        x = ust
    return f"{kok}manevi/{cizge_dosyasi(c)}"


def gorunen_olgular(veri: "Veri") -> set[str]:
    """Sitede bir yerde (ayet, hadis kartı ya da çizge) anılan olgular (K-073)."""
    return {b["olgu"] for b in veri.olgu_bag} | {b["olgu"] for b in veri.cizge_olgu}


def kart_baglantisi(veri: "Veri", kid: str, metin: str, kok: str = "") -> str:
    """Kartın bağlantısı (metin hazır HTML)."""
    return f'<a href="{e(kart_adresi(veri, kid, kok))}">{metin}</a>'


def bilim_dosyasi(d: dict) -> str:
    return Path(d["dosya"]).stem + ".html"


KAYNAK_SATIRI = """<footer>quran.ai ve <a href="https://tanzil.net">Tanzil Project</a> · Meal: Diyanet İşleri Başkanlığı
· Risale-i Nur: e-Risale · Hadis: sunnah.com · <b>Kartlar taslaktır; hakem incelemesinden geçmemiştir.</b></footer>"""


def sayfa(veri: Veri, dosya: str, baslik: str, govde: str, bas_ek: str = "", son_ek: str = "", kok: str = "",
          menu: str | None = None, kaynak_satiri: bool = True) -> str:
    """'menu': menüde seçili görünecek sayfa (ör. çizge sayfaları için manevi.html); yazılmazsa 'dosya'.
    'kaynak_satiri': alttaki kaynak satırı; çizge sayfalarında yok (danışman, 2026-12-20). Ayet metni, meal ve
    Risale alıntısı gösteren sayfalarda kalır: Tanzil ve e-Risale kaynağın anılmasını şart koşar."""
    aktif = ' class="aktif"'
    secili = menu or dosya
    bolum = secili.split("/")[0] + "/" if "/" in secili else secili
    nav = "".join(f'<a href="{kok}{d}"{aktif if d == secili or (d.startswith(bolum) and "/" in d) else ""}>{e(a)}</a>'
                  for d, a in SAYFALAR)
    return f"""<!DOCTYPE html>
<html lang="tr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(baslik)} · Sanattaki İntizam</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource/amiri@5/400.css">
<link rel="stylesheet" href="{kok}site.css">{bas_ek}
</head><body>
<header class="ust"><nav>{nav}
<a href="{DEPO}" class="dis">GitHub ↗</a></nav></header>
<main>{govde}</main>
{KAYNAK_SATIRI if kaynak_satiri else ""}
{son_ek}</body></html>
"""


CSS = """
:root { --zemin:#fbf8f1; --kagit:#fffdf8; --cizgi:#e5dcc8; --metin:#25221c; --soluk:#6b7280; --vurgu:#6b5d3f;
  --ayet:#24804f; --hadis:#0f766e; --risale:#6d28d9; --yasa:#2563c9; --kavram:#8a8a8a; --olgu:#c27803; --esma:#9b1c47; --maksad:#1e3a5f; }
* { box-sizing: border-box; }
body { margin:0; background:var(--zemin); color:var(--metin); font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif; }
a { color:#1f5fbf; } a:hover { text-decoration:underline; }
header.ust { position:sticky; top:0; z-index:10; display:flex; flex-wrap:wrap; gap:.4rem 1.2rem; align-items:center;
  padding:.6rem 1.4rem; background:#f4eddc; border-bottom:1px solid var(--cizgi); }
header.ust nav { display:flex; flex-wrap:wrap; gap:.2rem .9rem; }
header.ust nav a { color:#3b3428; text-decoration:none; padding:.15rem 0; border-bottom:2px solid transparent; }
header.ust nav a.aktif { border-color:var(--vurgu); font-weight:600; }
header.ust nav a.dis { color:var(--soluk); }
main { max-width:1180px; margin:0 auto; padding:1.4rem 1.2rem 3rem; }
footer { max-width:1180px; margin:0 auto; padding:1rem 1.2rem 2rem; color:var(--soluk); font-size:.82rem; border-top:1px solid var(--cizgi); }
h1 { font-size:2rem; margin:.4rem 0 .2rem; color:#2b261d; } h2 { margin-top:2rem; color:#2b261d; }
.alt { color:var(--soluk); margin-top:0; font-size:1.05rem; }
.kutular { display:grid; grid-template-columns:repeat(auto-fill,minmax(250px,1fr)); gap:1rem; margin:1.2rem 0; }
.kutu { display:block; background:var(--kagit); border:1px solid var(--cizgi); border-radius:10px; padding:1rem 1.1rem;
  color:inherit; text-decoration:none; transition:box-shadow .15s; }
a.kutu:hover { box-shadow:0 3px 12px rgba(80,60,20,.12); text-decoration:none; }
.kutu h3 { margin:.1rem 0 .35rem; font-size:1.1rem; color:var(--vurgu); } .kutu p { margin:0; color:#4a4438; font-size:.93rem; }
.sayilar { display:grid; grid-template-columns:repeat(auto-fill,minmax(128px,1fr)); gap:.7rem; margin:1rem 0; }
.sayi { background:var(--kagit); border:1px solid var(--cizgi); border-radius:10px; padding:.7rem .9rem; }
a.sayi, a.sayi:hover { display:block; color:inherit; text-decoration:none; } a.sayi:hover { box-shadow:0 3px 12px rgba(80,60,20,.12); }
a.sayi b { color:var(--vurgu); }
.cerceve-giris { font-size:1.08rem; margin:.4rem 0 .9rem; }
.kopru { display:grid; grid-template-columns:minmax(0,3fr) auto minmax(0,1.25fr) auto minmax(0,1.25fr); gap:.5rem;
  align-items:stretch; margin:1.2rem 0 1.4rem; }
.kanat { border:1px solid var(--cizgi); border-top:4px solid; border-radius:10px; padding:.7rem .9rem .5rem; background:#fffdf8; }
.kanat h2 { margin:0 0 .2rem; font-size:1rem; letter-spacing:.04em; text-transform:uppercase; }
.kanat .sayilar { margin:.5rem 0; grid-template-columns:repeat(auto-fill,minmax(110px,1fr)); }
.k-manevi { border-top-color:var(--ayet); } .k-manevi h2 { color:var(--ayet); }
.k-kopru { border-top-color:var(--olgu); background:#fff8ec; } .k-kopru h2 { color:var(--olgu); }
.k-maddi { border-top-color:var(--yasa); } .k-maddi h2 { color:var(--yasa); }
.k-esma { border-top-color:var(--esma); background:#fdf6f8; margin:1rem 0 .2rem; } .k-esma h2 { color:var(--esma); }
.k-esma .sayilar { grid-template-columns:repeat(auto-fill,minmax(150px,1fr)); }
.ust-katman { display:grid; grid-template-columns:minmax(0,1fr) minmax(0,1fr); gap:.6rem; margin:1rem 0 .2rem; }
.ust-katman .k-esma { margin:0; }
.k-maksad { border-top-color:var(--maksad); background:#f4f7fb; } .k-maksad h2 { color:var(--maksad); }
.k-maksad .sayilar { grid-template-columns:repeat(auto-fill,minmax(150px,1fr)); }
a.maksad { display:inline-block; color:var(--maksad); border:1px solid #b8c6d8; background:#f4f7fb; border-radius:999px;
  padding:0 .55rem; margin:0 .25rem .2rem 0; font-size:.85rem; text-decoration:none; }
.kart.t-maksad { border-left-color:var(--maksad); } .kart.t-maksad.alt-kat { margin-left:1.6rem; }
@media (max-width: 700px) { .ust-katman { grid-template-columns:1fr; } }
.esma-ok { text-align:center; font-size:1.6rem; color:var(--esma); line-height:1; margin:.1rem 0 -.6rem; }
.isimler a, a.isim { color:var(--esma); } .kart.t-esma { border-left-color:var(--esma); }
.kart.t-esma ul.kaynak { margin:.3rem 0 .2rem; padding-left:1.2rem; } .kart.t-esma ul.kaynak li { margin:.12rem 0; }
.ar-kisa { font-family:"Amiri","Scheherazade New","Traditional Arabic",serif; font-size:1.2rem; direction:rtl; unicode-bidi:isolate; }
.cevsen { color:var(--esma); }
.kopru .ok { align-self:center; font-size:1.8rem; color:var(--olgu); }
.cizge-sayilar h2 { font-size:1rem; letter-spacing:.04em; text-transform:uppercase; color:var(--soluk); margin:0; }
@media (max-width: 820px) { .kopru { grid-template-columns:minmax(0,1fr); } .kopru .ok { justify-self:center; transform:rotate(90deg); line-height:1; } }
.sayi b { display:block; font-size:1.7rem; line-height:1.1; } .sayi span { color:var(--soluk); font-size:.85rem; }
.olgular a { color:var(--olgu); }
.kart.t-olgu { border-left-color:var(--olgu); }
.kart.t-olgu ul.kaynak { margin:.3rem 0 .2rem; padding-left:1.2rem; } .kart.t-olgu ul.kaynak li { margin:.12rem 0; }
.suzgec { position:sticky; top:52px; z-index:5; display:flex; flex-wrap:wrap; gap:.5rem; align-items:center; padding:.6rem 0; background:var(--zemin); }
.suzgec input { flex:1 1 240px; padding:.45rem .7rem; border:1px solid var(--cizgi); border-radius:6px; font:inherit; background:#fff; }
.suzgec button { padding:.35rem .8rem; border:1px solid var(--cizgi); border-radius:999px; background:#fff; cursor:pointer; font:inherit; font-size:.9rem; }
.suzgec button.secili { background:var(--vurgu); color:#fff; border-color:var(--vurgu); }
.kart { background:var(--kagit); border:1px solid var(--cizgi); border-left:5px solid var(--kavram); border-radius:8px;
  padding:1rem 1.2rem; margin:1rem 0; scroll-margin-top:110px; }
.kart.t-ayet { border-left-color:var(--ayet); } .kart.t-hadis { border-left-color:var(--hadis); }
.kart.t-risale { border-left-color:var(--risale); } .kart.t-yasa { border-left-color:var(--yasa); }
.isimler { margin:.3rem 0 0; } a.isim { display:inline-block; font-size:.8rem; padding:.02rem .5rem; margin:.1rem .25rem .1rem 0;
  border-radius:999px; background:#f7e8ee; color:var(--esma); text-decoration:none; }
details.kisim { margin:.35rem 0; } details.kisim > summary { cursor:pointer; font-weight:600; color:#3b3428; padding:.45rem .7rem;
  background:var(--kagit); border:1px solid var(--cizgi); border-left:5px solid var(--risale); border-radius:8px; }
details.kisim > summary span { color:var(--soluk); font-weight:400; font-size:.85rem; margin-left:.3rem; }
details.kisim[open] > summary { margin-bottom:.2rem; } details.kisim > .kart { margin-left:1rem; }
.kart h3 { margin:0 0 .2rem; font-size:1.15rem; } .kart .kunye { color:var(--soluk); font-size:.85rem; margin-bottom:.5rem; }
.rozet { display:inline-block; font-size:.75rem; padding:.05rem .5rem; border-radius:999px; background:#efe7d4; color:#5b4f36; margin-right:.3rem; }
.arapca { font-family:"Amiri","Scheherazade New","Traditional Arabic",serif; font-size:1.65rem; line-height:2.1; direction:rtl; text-align:right; margin:.3rem 0 .6rem; }
.meal { font-size:1.05rem; margin:.2rem 0 .6rem; }
.oz { color:#3d382e; } .soluk { color:var(--soluk); font-size:.88rem; }
.v { font-weight:700; }
.v1{color:#c0392b}.v2{color:#1f6fd1}.v3{color:#1e8449}.v4{color:#b9770e}.v5{color:#7d3c98}.v6{color:#117a8b}.v7{color:#c2185b}.v8{color:#8a8a00}
.etiketler span { display:inline-block; font-size:.78rem; padding:.05rem .45rem; margin:.15rem .2rem 0 0; border:1px solid var(--cizgi); border-radius:4px; color:#5b5345; }
.baglar { margin:.5rem 0 0; padding-left:1.1rem; font-size:.9rem; }
blockquote { margin:.5rem 0; padding:.4rem .9rem; border-left:3px solid var(--risale); background:#f7f3fd; }
table { border-collapse:collapse; width:100%; margin:.6rem 0 1.4rem; font-size:.9rem; background:var(--kagit); }
th,td { border-bottom:1px solid var(--cizgi); padding:.4rem .55rem; text-align:left; vertical-align:top; }
th { background:#f4eddc; } code { font-size:.82rem; word-break:break-all; }
pre { background:#2b2a27; color:#f1ede4; padding:.8rem 1rem; border-radius:6px; overflow:auto; font-size:.85rem; }
.uyari { background:#fff7e0; border-left:4px solid #d9a400; padding:.6rem 1rem; border-radius:4px; }
#harita { height:72vh; background:#fff; border:1px solid var(--cizgi); border-radius:8px; }
.lejant span { display:inline-flex; align-items:center; gap:.3rem; margin-right:1rem; font-size:.88rem; }
.lejant i { display:inline-block; width:12px; height:12px; border-radius:50%; }
.denklem { font-size:1.15rem; margin:.4rem 0; overflow-x:auto; }
/* Maddi: sol ağaç + yasa sayfası (K-030, K-031) */
.bilim { display:grid; grid-template-columns:250px minmax(0,1fr); gap:1.6rem; align-items:start; }
.agac { position:sticky; top:64px; max-height:calc(100vh - 80px); overflow:auto; background:var(--kagit);
  border:1px solid var(--cizgi); border-radius:10px; padding:.8rem .7rem; font-size:.93rem; }
.agac input { width:100%; padding:.4rem .55rem; border:1px solid var(--cizgi); border-radius:6px; font:inherit; font-size:.9rem; margin-bottom:.4rem; }
.agac details { margin:.25rem 0; } .agac summary { cursor:pointer; font-weight:600; color:#3b3428; padding:.2rem .2rem; }
.agac summary span { color:var(--soluk); font-weight:400; font-size:.8rem; }
.agac ul { list-style:none; margin:.15rem 0 .3rem; padding:0 0 0 .9rem; border-left:1px solid var(--cizgi); }
.agac li a { display:block; padding:.22rem .5rem; border-radius:5px; color:#2b261d; text-decoration:none; }
.agac li a:hover { background:#f4eddc; } .agac li a.aktif { background:var(--yasa); color:#fff; }
.agac-cubuk { margin:0 0 .6rem; }
.agac-dugme { padding:.35rem .85rem; border:1px solid var(--cizgi); border-radius:999px; background:#fff; color:#3b3428;
  cursor:pointer; font:inherit; font-size:.88rem; }
.agac-dugme:hover { background:#f4eddc; }
.bilim.kapali { grid-template-columns:minmax(0,1fr); } .bilim.kapali .agac { display:none; }
.yasa h1 { margin-top:0; } .yasa h2 { font-size:1.2rem; margin-top:1.6rem; color:var(--yasa); }
.yasa .kunye { margin:.2rem 0 1rem; }
.canli-bolum { background:#fff; border:1px solid var(--cizgi); border-radius:12px; padding:.9rem 1rem 1rem; margin:1rem 0 1.2rem; }
.canli-bolum.bos { color:var(--soluk); text-align:center; padding:2rem 1rem; }
.canli-tuval { display:block; max-width:100%; }
.canli-denetim { display:flex; flex-wrap:wrap; gap:.6rem 1.2rem; align-items:center; margin:.6rem 0 .3rem; }
.canli-kaydirici { display:flex; align-items:center; gap:.5rem; font-size:.92rem; }
.canli-kaydirici input { width:170px; accent-color:var(--yasa); } .canli-kaydirici output { min-width:4.5rem; font-weight:600; }
.canli-denetim button { padding:.38rem .8rem; border:1px solid var(--cizgi); border-radius:999px; background:#fff; cursor:pointer; font:inherit; font-size:.9rem; }
.canli-denetim button.canli-oynat { background:var(--yasa); color:#fff; border-color:var(--yasa); }
.canli-denetim button[aria-pressed="true"] { background:var(--yasa); color:#fff; border-color:var(--yasa); }
.canli-kutucuk { font-size:.92rem; }
.canli-okuma { font-size:.95rem; margin:.3rem 0; } .canli-not { color:var(--soluk); font-size:.82rem; margin:.4rem 0 0; }
.maxwell-grid { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:1rem; margin:1rem 0 1.4rem; }
.maxwell-yasa { min-width:0; background:#fff; border:1px solid var(--cizgi); border-radius:12px; padding:.8rem 1rem; }
.maxwell-yasa h3 { margin:.1rem 0 .4rem; color:var(--yasa); font-size:1.05rem; }
.maxwell-yasa p { margin:.35rem 0; }
.maxwell-ekleme h4 { margin:.8rem 0 .25rem; color:#25221c; font-size:.96rem; }
.maxwell-formul { display:block; font-size:1.05rem; font-weight:650; color:#2b261d; }
.maxwell-yasa .canli-denetim { gap:.4rem; }
.maxwell-ekleme { margin-top:.9rem; padding:.75rem; background:#faf7f2; border:1px solid #e6dec9; border-radius:10px; }
.maxwell-ekleme .canli-denetim { margin-top:0; }
.maxwell-kondansator-svg { display:block; width:100%; max-width:560px; height:auto; margin:0 auto; border:1px solid #e6dec9; border-radius:8px; background:#fffdf9; }
.maxwell-kondansator-svg text { fill:#25221c; font:14px system-ui,-apple-system,'Segoe UI',sans-serif; text-anchor:middle; }
.maxwell-ekleme-not { margin:.45rem 0 0; color:#4b5563; font-size:.88rem; line-height:1.5; }
.maxwell-ekleme-aciklama { margin:.6rem 0; color:#4b5563; font-size:.9rem; line-height:1.55; }
.maxwell-ekleme-aciklama ul { margin:.35rem 0 .55rem; padding-left:1.4rem; }
.maxwell-ekleme-aciklama li { margin:.2rem 0; }
.maxwell-ekleme-formul { display:block; margin:.45rem 0; color:#2b261d; font-size:1rem; font-weight:650; }
.maxwell-uygulamalar { display:grid; gap:1rem; margin:1rem 0 1.4rem; }
.maxwell-uygulama { min-width:0; background:#faf7f2; border:1px solid var(--cizgi); border-radius:14px; padding:1rem 1.1rem; }
.maxwell-uygulama h3 { margin:.2rem 0 .4rem; color:#25221c; font-size:1.08rem; }
.maxwell-uygulama p { margin:.35rem 0; }
.maxwell-uygulama .uygulama-turu { color:var(--uygulama-renk, var(--yasa)); font-size:.75rem; font-weight:700; letter-spacing:.06em; text-transform:uppercase; }
.maxwell-wireless-baslik { display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:.7rem; }
.maxwell-wireless #canli-kullanim .canli-denetim { margin:.7rem 0; }
.maxwell-wireless .wireless-sahne { max-width:640px; margin:.7rem auto; overflow:hidden; border:1px solid #e6dec9; border-radius:10px; background:#fffdf9; }
.maxwell-wireless .wireless-sahne svg { display:block; width:100%; height:auto; }
.maxwell-wireless .wireless-sahne text { fill:#25221c; font:14px system-ui,-apple-system,'Segoe UI',sans-serif; text-anchor:middle; }
.maxwell-wireless .wireless-lejant { display:flex; flex-wrap:wrap; gap:.45rem 1rem; margin:.4rem 0 .7rem; font-size:.86rem; font-weight:650; }
.maxwell-wireless .wireless-e { color:#b63836; }
.maxwell-wireless .wireless-b { color:#286eb1; }
.maxwell-wireless .wireless-adimlar { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:.55rem; margin:.7rem 0; }
.maxwell-wireless .wireless-adim { min-width:0; padding:.5rem .35rem; text-align:center; background:#eef0f5; border:1px solid transparent; border-radius:8px; opacity:.5; }
.maxwell-wireless .wireless-adim.aktif { border-color:#7f77dd; opacity:1; }
.maxwell-wireless .wireless-adim b,.maxwell-wireless .wireless-adim span { display:block; }
.maxwell-wireless .wireless-adim b { margin-bottom:.2rem; font-size:.85rem; }
.maxwell-wireless .wireless-adim span { font-size:.76rem; }
.maxwell-wireless .wireless-mesaj { min-height:1.5em; margin:.45rem 0 0; color:#4b5563; font-size:.9rem; }
.maxwell-wireless .wireless-aciklama { margin:.8rem 0 .55rem; color:#4b5563; line-height:1.55; }
.maxwell-wireless .wireless-sonuc { margin:.6rem 0 0; padding:.7rem .85rem; background:#f4efe6; border-left:3px solid #7f77dd; border-radius:5px; line-height:1.5; }
@media (max-width: 520px) { .maxwell-wireless .wireless-adimlar { grid-template-columns:repeat(2,minmax(0,1fr)); } }
.maxwell-optik .optik-sahne { max-width:680px; margin:.75rem auto; overflow:hidden; border:1px solid #e6dec9; border-radius:10px; background:#fffdf9; }
.maxwell-optik svg { display:block; width:100%; height:auto; }
.maxwell-optik svg text { fill:#25221c; font:14px system-ui,-apple-system,'Segoe UI',sans-serif; }
.maxwell-optik .optik-kontroller { display:flex; flex-wrap:wrap; align-items:center; gap:.65rem 1rem; margin:.65rem 0; }
.maxwell-optik .optik-kontroller label { display:inline-flex; align-items:center; gap:.3rem; font-size:.88rem; }
.maxwell-optik .optik-kontroller input[type="range"] { width:min(190px,32vw); accent-color:#6d28d9; }
.maxwell-optik .optik-okuma { min-height:1.5em; margin:.45rem 0; color:#4b5563; font-size:.9rem; }
.maxwell-optik .optik-aciklama { margin:.75rem 0 .4rem; color:#4b5563; line-height:1.55; }
.maxwell-optik .optik-deney { margin:.5rem 0; padding:.65rem .8rem; background:#f4efe6; border-left:3px solid #6d28d9; border-radius:5px; line-height:1.5; }
.maxwell-optik .optik-not { color:var(--soluk); font-size:.82rem; }
.maxwell-uygulama-kartlari { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:1rem; }
.maxwell-uygulama-kartlari .maxwell-uygulama { border-top:3px solid var(--uygulama-renk); }
.maxwell-uygulama-kartlari .maxwell-optik-kart { grid-column:1/-1; }
.maxwell-radar .radar-sahne { max-width:680px; margin:.7rem auto; overflow:hidden; border:1px solid #d9d5c9; border-radius:14px; background:#f8f7f3; }
.maxwell-radar .radar-sahne svg { display:block; width:100%; height:auto; }
.maxwell-radar .radar-sahne text { fill:#1d2430; font:13px system-ui,-apple-system,'Segoe UI',sans-serif; }
.maxwell-radar .radar-kontroller { display:flex; flex-wrap:wrap; align-items:center; gap:.45rem 1rem; margin:.4rem 0 .7rem; }
.maxwell-radar .radar-kontroller .canli-kutucuk { display:inline-flex; align-items:center; gap:.3rem; }
.maxwell-radar .radar-kontroller input[type="range"] { width:min(190px,32vw); accent-color:#3566c9; }
.maxwell-radar .radar-okuma { min-height:1.5em; margin:.4rem 0; color:#4b5563; font-size:.9rem; }
.maxwell-radar .radar-alan-lejant { display:flex; flex-wrap:wrap; gap:.35rem 1rem; margin:.3rem 0; font-size:.84rem; font-weight:650; }
.maxwell-radar .radar-e { color:#b63836; }
.maxwell-radar .radar-b { color:#286eb1; }
.maxwell-radar .radar-aciklama { margin:.6rem 0; color:#4b5563; font-size:.9rem; line-height:1.55; }
.maxwell-uygulama-kartlari .maxwell-radar-kart { grid-column:1/-1; }

@media (max-width: 820px) { .maxwell-grid { grid-template-columns:minmax(0,1fr); } }
@media (max-width: 820px) { .maxwell-uygulama-kartlari { grid-template-columns:minmax(0,1fr); } }
.vech { background:#f1ecfd; border-radius:3px; padding:0 .12em; }
.vech sup { color:var(--risale); font-weight:700; margin-right:.15em; }
.vech:target { background:#e2d6fb; outline:2px solid var(--risale); }
.oz .ref { color:var(--soluk); font-size:.88em; }
.vech-dis { margin:.2rem 0 .6rem; padding-left:1.6rem; } .vech-dis li { margin:.15rem 0; }
.vech-dis li.vech { background:none; } .vech-dis li::marker { color:var(--risale); font-weight:700; }
.derleme-vech { border-top:1px solid #e6e6e6; margin-top:.7rem; padding-top:.3rem; }
.derleme-vech h4 { margin:.3rem 0 .4rem; font-size:1rem; color:var(--ayet); }
.vech-liste { font-size:.9rem; color:var(--soluk); } .vech-liste a { color:var(--risale); text-decoration:none; }
.mana { background:#edf7f1; border-left:4px solid #24804f; padding:.6rem .9rem; border-radius:4px; margin:1.4rem 0 .6rem; }
.mana p { margin:.3rem 0 0; }
.sayfa-gez { display:flex; justify-content:space-between; gap:1rem; margin-top:2rem; padding-top:1rem; border-top:1px solid var(--cizgi); }
.durum-tablo td.n { text-align:right; font-variant-numeric:tabular-nums; } .durum-tablo td.sifir { color:var(--soluk); }
details.liste { margin:.3rem 0; } details.liste summary { cursor:pointer; white-space:nowrap; } details.liste ul { margin:.3rem 0 .6rem; }
@media (max-width: 820px) { .bilim { grid-template-columns:minmax(0,1fr); } .agac { position:static; max-height:none; order:2; }
  table.durum-tablo { display:block; overflow-x:auto; } }
@media (max-width: 480px) { .canli-kaydirici input { width:120px; } }
/* Çizgeler (K-072, K-073) */
h1 .cz-maksad { font-size:.6em; font-weight:500; color:var(--soluk); }
h1 .cz-maksad a { color:inherit; text-decoration:none; } h1 .cz-maksad a:hover { text-decoration:underline; }
.cz { margin:1rem 0 1.6rem; }
.cz-k { background:#fbf8f1; border:1px solid var(--cizgi); border-radius:10px; padding:.55rem .75rem; font-size:.95rem; }
.cz-k.t-temsil { background:#f5f0fd; border-color:#ddd0f6; }
.cz-k.t-olgu { background:#fff5e3; border-color:#f0d6a4; }
.cz-k.t-not { background:transparent; border-style:dashed; color:var(--soluk); font-size:.88rem; text-align:center; }
.cz-k.kok { max-width:480px; margin:0 auto; text-align:center; }
.cz-k .b { font-weight:600; color:#2b261d; } .cz-k .s { color:#4a4438; font-size:.9rem; margin-top:.15rem; }
.cz-k .kb { font-size:.72rem; text-transform:uppercase; letter-spacing:.06em; color:var(--soluk); font-weight:600; margin-bottom:.15rem; }
.cz-k.t-temsil .kb { color:var(--risale); } .cz-k.t-olgu .kb, .cz-k.t-olgu > .b { color:#8a5a00; }
.cz-meta { color:var(--soluk); font-size:.82rem; }
.cz .isim { display:inline-block; font-size:.78rem; padding:.02rem .5rem; margin:.25rem .25rem 0 0; border-radius:999px; background:#f7e8ee; color:var(--esma); }
.cz a.maksad { margin:.25rem .25rem 0 0; }
.cz-ok { text-align:center; color:var(--soluk); line-height:1; margin:.3rem 0; }
.cz-sutunlar { display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr)); gap:.9rem; margin-top:.6rem; align-items:start; }
.cz-akis { display:flex; gap:.4rem; align-items:stretch; }
.cz-akis > .cz-k { flex:1 1 0; min-width:0; } .cz-akis > .ok { align-self:center; color:var(--soluk); }
.cz-alt { margin-top:.5rem; }
ul.cz-ic, ul.cz-liste { margin:.35rem 0 0; padding-left:1.1rem; } ul.cz-ic li, ul.cz-liste li { font-size:.9rem; margin:.2rem 0; }
.cz-karsi { display:grid; grid-template-columns:minmax(0,1fr) 150px minmax(0,1fr); gap:.45rem .6rem; margin-top:.5rem; }
.cz-karsi .bs { font-size:.8rem; color:var(--soluk); text-align:center; }
.cz-karsi .cz-k { font-size:.9rem; } .cz-karsi .orta, .cz-karsi .bas { text-align:center; font-weight:600; display:flex; align-items:center; justify-content:center; }
.cz-karsi.cok { grid-template-columns:minmax(6rem,.6fr) repeat(var(--n),minmax(0,1fr)); }
.cz-karsi.cok .sat, .cz-karsi.iki .sat { display:contents; }
.cz-karsi .bos { opacity:.5; }
.cz-dugmeler { display:grid; grid-template-columns:repeat(auto-fill,minmax(150px,1fr)); gap:.4rem; margin:.6rem 0 .2rem; }
.cz-dugmeler button { text-align:left; padding:.4rem .6rem; border:1px solid var(--cizgi); border-radius:8px; background:#fff; cursor:pointer; font:inherit; font-size:.88rem; line-height:1.3; }
.cz-dugmeler button small { display:block; color:var(--soluk); font-size:.78rem; }
.cz-dugmeler button.secili { background:var(--vurgu); border-color:var(--vurgu); color:#fff; } .cz-dugmeler button.secili small { color:#efe7d4; }
.cz-panel { border:1px dashed var(--cizgi); border-radius:10px; padding:.7rem; margin-top:.5rem; scroll-margin-top:110px; }
.cz-panel > h3 { margin:0 0 .5rem; font-size:1.05rem; display:flex; flex-wrap:wrap; gap:.4rem; align-items:center; }
@media (max-width: 820px) { .cz-akis { flex-direction:column; } .cz-akis > .ok { transform:rotate(90deg); }
  .cz-karsi { grid-template-columns:minmax(0,1fr) 88px minmax(0,1fr); }
  .cz-karsi.cok { display:block; } .cz-karsi.cok .bas-sat, .cz-karsi.cok .bos { display:none; }
  .cz-karsi.cok .sat { display:grid; grid-template-columns:minmax(0,1fr); gap:.3rem; margin-bottom:.8rem; }
  .cz-karsi.cok .sat.bas-sat { display:none; }
  .cz-karsi.cok .cz-k[data-ad]::before { content:attr(data-ad); display:block; font-size:.72rem; color:var(--soluk); }
  .cz-karsi.iki { display:block; } .cz-karsi.iki .sat.bas-sat { display:none; }
  .cz-karsi.iki .sat { display:grid; grid-template-columns:minmax(0,1fr); gap:.3rem; margin-bottom:.8rem; }
  .cz-karsi.iki .orta { order:-1; } .cz-karsi.iki .sat > div:empty { display:none; }
  .cz-karsi.iki .cz-k[data-ad]::before { content:attr(data-ad); display:block; font-size:.72rem; color:var(--soluk); } }
"""


# --- Ayet: Arapça ve meal, vurgular aynı renkte ----------------------------------

def arapca_html(v: dict, kuran: dict) -> str:
    s, ay = v["sure"]["numara"], v["ayetler"]
    renk = ortak.arapca_renkleri(v.get("vurgu"))
    parcalar = []
    for a in range(ay["baslangic"], ay["bitis"] + 1):
        metin = kuran.get((s, a))
        if not metin:
            return '<p class="soluk">Arapça metin önbellekte yok.</p>'
        kelimeler = ortak.arapca_kelimeler(metin)
        renkler = [renk.get((s, a, n)) if n else None for _, n in kelimeler]
        for i, (_, n) in enumerate(kelimeler):  # iki yanı aynı renkteki durak işareti o renge katılır
            if n is None and 0 < i < len(kelimeler) - 1 and renkler[i - 1] is not None and renkler[i - 1] == renkler[i + 1]:
                renkler[i] = renkler[i - 1]
        gruplar: list[list] = []
        for (p, _), r in zip(kelimeler, renkler):
            if gruplar and gruplar[-1][0] == r:
                gruplar[-1][1].append(p)
            else:
                gruplar.append([r, [p]])
        parcalar.append(" ".join(
            f'<span class="v v{r % RENK_SAYISI + 1}">{e(" ".join(p))}</span>' if r is not None else e(" ".join(p))
            for r, p in gruplar) + f" ({str(a).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))})")
    return f'<div class="arapca" lang="ar">{" ".join(parcalar)}</div>'


def meal_html(metin: str, vurgu) -> str:
    ifadeler = [" ".join(x["meal"].split()) for x in ortak.vurgu_ogeleri(vurgu)]
    konumlar, _ = ortak.vurgu_konumlari(metin, ifadeler)
    parca, onceki = [], 0
    for bas, son, i in konumlar:
        if bas < onceki:
            continue
        parca += [e(metin[onceki:bas]), f'<span class="v v{i % RENK_SAYISI + 1}">{e(metin[bas:son])}</span>']
        onceki = son
    parca.append(e(metin[onceki:]))
    return "".join(parca)


def ayet_etiketi(v: dict) -> str:
    if ortak.derleme_mi(v):
        return ", ".join(ayet_etiketi(y) for y in ortak.ayet_parcalari(v))
    ay = v["ayetler"]
    aralik = str(ay["baslangic"]) if ay["baslangic"] == ay["bitis"] else f"{ay['baslangic']}-{ay['bitis']}"
    return f"{v['sure']['ad']} {v['sure']['numara']}:{aralik}"


def ayet_grubu(v: dict) -> str:
    konu = set(v.get("konu") or [])
    for g, ad in (("kasem", "Üzerine yemin edilenler"), ("tefekkür", "Hiç düşünmezler mi?"),
                  ("akıl", "Hiç akletmezler mi?"), ("nazar", "Hiç bakmazlar mı?")):
        if g in konu:
            return ad
    return "RisoNur"   # Risale-i Nur'un tefsir ettiği ayetler


# --- Katalog -----------------------------------------------------------------------

def kart_bagları(veri: Veri, kid: str) -> str:
    satirlar = []
    for k in veri.kenar:
        if kid not in (k["kaynak"], k["hedef"]):
            continue
        diger = k["hedef"] if k["kaynak"] == kid else k["kaynak"]
        yon = "→" if k["kaynak"] == kid else "←"
        satirlar.append(f'<li>{yon} <b>{e(k["tur"])}</b> {kart_baglantisi(veri, diger, e(veri.ad(diger)))} '
                        f'<span class="soluk">({e(KURAN_ADI.get(k["kuran"], k["kuran"]))}, güven: {e(k["guven"] or "-")}, '
                        f'{"hakem onaylı" if k["onayli"] else "hakem bekliyor"})</span></li>')
    return f'<ul class="baglar">{"".join(satirlar)}</ul>' if satirlar else ""


def ilgili_cizgeler(veri: "Veri", v: dict) -> list[dict]:
    """Ayet kartının tefsir notlarındaki cümle aralıklarıyla örtüşen düğümü olan çizgeler (K-073)."""
    notlar = [n["metin_id"] for n in v.get("tefsir_notlari") or [] if isinstance(n.get("metin_id"), str)]
    return [c for c in veri.cizgeler
            if any(ortak.araliklar_ortusur(a, b) for a in notlar for b in ortak.cizge_metin_idleri(c["v"]))]


def kart_html(veri: Veri, d: dict) -> str:
    v, kid, tur = d["v"], d["id"], d["tur"]
    kavramlar = sorted({b["kavram"] for b in veri.kavram_bag if b["dugum"] == kid})
    etiket = "".join(f"<span>{e(veri.ad(k))}</span>" for k in kavramlar)
    govde = []
    if tur == "ayet" and ortak.derleme_mi(v):
        govde.append(f'<p class="oz soluk">{e(v["oz"]["tr"])}</p>')
        govde.append(derleme_html(veri, kid, v))
    elif tur == "ayet":
        govde.append(arapca_html(v, veri.kuran))
        meal = ortak.kart_meali(v, veri.meal)
        if meal:
            govde.append(f'<p class="meal">{meal_html(meal, v.get("vurgu"))} <span class="soluk">({e(ayet_etiketi(v))})</span></p>')
        govde.append(f'<p class="oz soluk">{e(v["oz"]["tr"])}</p>')
        # Risale tefsir notları (K-044)
        for n in v.get("tefsir_notlari") or []:
            if n.get("not"):
                govde.append(f'<p><b>Risale:</b> {e(" ".join(n["not"].split()))}</p>')
        # Ayetin anlatıldığı yerin çizgesi (K-073): tefsir notunun cümle aralığıyla örtüşen düğümü olan çizge.
        # Saklanan bir bağlantı değil, cümle kimliklerinden her derlemede çıkarılır.
        ilgili = ilgili_cizgeler(veri, v)
        if ilgili:
            govde.append('<p class="soluk"><b>Çizgesi:</b> ' + ", ".join(
                f'<a href="manevi/{e(cizge_dosyasi(c))}">{e(c["ad_tr"])}</a>' for c in ilgili) + "</p>")
    elif tur == "yasa":
        govde.append(f'<p class="oz">{e(v["oz"]["tr"])}</p>')
        if (v.get("denklem") or {}).get("latex"):
            govde.append(f'<div class="denklem">\\[{e(v["denklem"]["latex"])}\\]</div>')
        if v.get("kullanim"):
            govde.append("<p><b>Kullanım:</b> " + ", ".join(e(str(x)) for x in v["kullanim"]) + "</p>")
        if v.get("gecerlilik"):
            govde.append(f'<p class="soluk"><b>Sınır:</b> {e(" ".join(str(v["gecerlilik"]).split()))}</p>')
    elif tur == "hadis":
        # Hadis metni yazılmaz (K-024, K-046): öz, Risale'deki yeri, e-Risale dipnotundaki kaynak, varsa sunnah.com
        ry = v.get("risale_yeri") or {}
        yer = " › ".join(x for x in (ry.get("eser"), ry.get("bolum")) if x)
        govde.append(f'<p class="oz">{e(v["oz"]["tr"])}' + (f' <span class="ref">— {e(yer)}</span>' if yer else "") + "</p>")
        govde.append(vecheler_html(kid, v.get("vecheler")))
        if v.get("risale_kaynagi"):
            govde.append(f'<p class="soluk"><b>Kaynak (e-Risale dipnotu):</b> {e(v["risale_kaynagi"])}</p>')
        if v.get("sunnah"):
            govde.append(f'<p class="soluk">sunnah.com: {e(v["sunnah"])}</p>')
        atif = ", ".join(f'{a["sure"]}:{a["ayet"]}' for a in v.get("kuran_atiflari") or [])
        if atif:
            govde.append(f'<p class="soluk">Andığı ayetler: {e(atif)}</p>')
    olgu_idler = list(dict.fromkeys(b["olgu"] for b in veri.olgu_bag if b["dugum"] == kid))
    if olgu_idler:   # maddi olgular: hakikat ile yasa arasındaki köprü (K-049); özellik ipucunda (K-051)
        ozellik = {}
        for b in veri.olgu_bag:
            if b["dugum"] == kid and b["ozellik"]:
                ozellik.setdefault(b["olgu"], b["ozellik"])
        govde.append('<p class="olgular"><b>Olgular:</b> ' + " · ".join(
            f'<a href="olgular.html#{e(o)}"' + (f' title="{e(ozellik[o])}"' if o in ozellik else "")
            + f'>{e(veri.ad(o))}</a>' for o in olgu_idler) + "</p>")
    durum = DURUM_ADI.get(d["durum"], d["durum"] or "")
    ara = " ".join([d["ad_tr"] or "", d["oz_tr"] or "", kid, ayet_etiketi(v) if tur == "ayet" else ""]
                   + [veri.ad(o) for o in olgu_idler]).lower()
    return (f'<article class="kart t-{tur}" id="{e(kid)}" data-tur="{tur}" data-ara="{e(ara)}">'
            f'<h3>{e(d["ad_tr"] or kid)}</h3>'
            f'<div class="kunye"><span class="rozet">{e(TUR_ADI[tur])}</span><span class="rozet">{e(durum)}</span>'
            f'{e(ayet_etiketi(v)) + " · " if tur == "ayet" else ""}<a href="{DOSYA_URL}{e(d["dosya"])}">kart dosyası</a></div>'
            + "".join(govde)
            + (f'<div class="etiketler">{etiket}</div>' if etiket else "")
            + kart_bagları(veri, kid) + "</article>")


def vecheler_html(kid: str, vecheler) -> str:
    """Hadis tema kartının veçheleri (K-038, K-047): ad, öz ve Risale'deki yerler kısaltılmış."""
    vech = []
    for n, x in enumerate(vecheler or [], 1):
        yerler = ortak.yer_ozeti([y["bolum"] for y in x["yerler"]])
        refs = list(dict.fromkeys(r for y in x["yerler"] for r in y.get("sunnah") or []))   # K-062
        sunnah = (' <span class="soluk">· sunnah.com: ' + ", ".join(
            f'<a href="https://sunnah.com/{e(r)}" rel="noopener">{e(r)}</a>' for r in refs) + "</span>") if refs else ""
        vech.append(f'<li class="vech" id="{e(kid)}--{e(x["id"])}" value="{n}"><b>{e(x["ad"])}:</b> '
                    f'{e(" ".join(x["oz"]["tr"].split()))} <span class="ref">— {e(yerler)}</span>{sunnah}</li>')
    return f'<p class="vech-liste"><b>Veçheler:</b></p><ol class="vech-dis">{"".join(vech)}</ol>' if vech else ""


def derleme_html(veri: "Veri", kid: str, v: dict) -> str:
    """Derleme ayet kartı (K-047, ör. Mucizeler): her veçhe başlığı, ayetleri (Arapça ve meal) ve Risale notu."""
    parca = []
    for x in v.get("vecheler") or []:
        ic = [f'<h4 id="{e(kid)}--{e(x["id"])}">{e(x["ad"])}</h4>']
        for y in x.get("ayet_yerleri") or []:
            ic.append(arapca_html(y, veri.kuran))
            meal = ortak.kart_meali(y, veri.meal)
            if meal:
                ic.append(f'<p class="meal">{meal_html(meal, y.get("vurgu"))} <span class="soluk">({e(ayet_etiketi(y))})</span></p>')
        ic.append(f'<p class="oz soluk">{e(" ".join(x["oz"]["tr"].split()))}</p>')
        for n in x.get("tefsir_notlari") or []:
            if n.get("not"):
                ic.append(f'<p><b>Risale:</b> {e(" ".join(n["not"].split()))}</p>')
        parca.append(f'<div class="derleme-vech">{"".join(ic)}</div>')
    return "".join(parca)


def katalog(veri: Veri) -> str:
    bolumler = []
    for tur in KATALOG_TURLERI:
        if tur == "risale":   # Risale-i Nur: her bölüm bir çizge (K-072, K-073)
            if veri.cizgeler:
                bolumler.append(f'<section data-bolum="risale"><h2>{e(TUR_ADI["risale"])} ({len(veri.cizgeler)})</h2>'
                                f'{cizge_listesi(veri)}</section>')
            continue
        kartlar = veri.kartlar(tur)
        if not kartlar:
            continue
        if tur == "ayet":
            gruplar = defaultdict(list)
            for d in kartlar:
                gruplar["derleme" if ortak.derleme_mi(d["v"]) else ayet_grubu(d["v"])].append(d)
            ic = ""
            for g in ("Hiç bakmazlar mı?", "Hiç düşünmezler mi?", "Hiç akletmezler mi?", "Üzerine yemin edilenler", "derleme", "RisoNur"):
                if g == "derleme":   # derleme kartı (K-047, ör. Mucizeler): adı başlık olur
                    ic += "".join(kart_html(veri, d) for d in sorted(gruplar[g], key=lambda d: d["ad_tr"] or ""))
                elif gruplar.get(g):
                    sirali = sorted(gruplar[g], key=lambda d: (d["v"]["sure"]["numara"], d["v"]["ayetler"]["baslangic"]))
                    ic += f'<h3 class="grup">{e(g)} ({len(sirali)})</h3>' + "".join(kart_html(veri, d) for d in sirali)
        else:
            ic = "".join(kart_html(veri, d) for d in sorted(kartlar, key=lambda d: d["ad_tr"] or ""))
        bolumler.append(f'<section data-bolum="{tur}"><h2>{e(TUR_ADI[tur])} ({len(kartlar)})</h2>{ic}</section>')
    dugmeler = '<button class="secili" data-tur="">Hepsi</button>' + "".join(
        f'<button data-tur="{t}">{e(TUR_ADI[t])}</button>' for t in KATALOG_TURLERI)
    govde = f"""<div class="suzgec"><input id="ara" type="search" placeholder="Ara: ad, öz, sure…">{dugmeler}</div>
{''.join(bolumler)}"""
    betik = """<script>
(function(){var tur='',ara=document.getElementById('ara');
function suz(){var q=ara.value.toLowerCase().trim();
document.querySelectorAll('article.kart').forEach(function(k){
var g=(!tur||k.dataset.tur===tur)&&(!q||k.dataset.ara.indexOf(q)>=0);k.style.display=g?'':'none';});
document.querySelectorAll('section[data-bolum]').forEach(function(s){
s.style.display=s.querySelector('article.kart:not([style*="none"])')?'':'none';});
document.querySelectorAll('details.kisim').forEach(function(x){
var g=x.querySelector('article.kart:not([style*="none"])');x.style.display=g?'':'none';
if(q){x.open=!!g;}else if(x.dataset.aranan){x.open=false;}x.dataset.aranan=q?'1':'';});}
ara.addEventListener('input',suz);
document.querySelectorAll('.suzgec button').forEach(function(b){b.addEventListener('click',function(){
document.querySelectorAll('.suzgec button').forEach(function(x){x.classList.remove('secili');});
b.classList.add('secili');tur=b.dataset.tur;suz();});});
function adres(){var h=decodeURIComponent(location.hash.slice(1)),b=document.querySelector('.suzgec button[data-tur="'+h+'"]');
if(b){b.click();return;}var k=h&&document.getElementById(h);
if(k){for(var x=k.parentElement;x;x=x.parentElement){if(x.tagName==='DETAILS'){x.open=true;}}k.scrollIntoView();}}
window.addEventListener('hashchange',adres);adres();})();
</script>"""
    mathjax = '\n<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-chtml.js"></script>'
    return sayfa(veri, "manevi.html", "Manevi", govde, bas_ek=mathjax, son_ek=betik)


# --- İlişki haritası ------------------------------------------------------------------

RENK = {"ayet": "#24804f", "hadis": "#0f766e", "yasa": "#2563c9", "kavram": "#9a9a9a", "olgu": "#c27803",
        "esma": "#9b1c47", "maksad": "#1e3a5f"}


def harita(veri: Veri) -> str:
    dugumler, kenarlar = [], []
    kavram_kullanim = Counter(b["kavram"] for b in veri.kavram_bag)
    for d in veri.dugum.values():
        if d["tur"] == "kavram" and not kavram_kullanim.get(d["id"]):
            continue
        etiket = d["ad_tr"] or d["id"]
        if d["tur"] == "ayet" and not ortak.derleme_mi(d["v"]):   # derleme kartı adıyla görünür (K-047)
            etiket = ayet_etiketi(d["v"])
        dugumler.append({"id": d["id"], "label": etiket, "group": d["tur"], "title": f'{TUR_ADI[d["tur"]]}: {d["ad_tr"] or d["id"]}',
                         "adres": "" if d["tur"] == "kavram" else (f'olgular.html#{d["id"]}' if d["tur"] == "olgu" else
                                   f'esma.html#{d["id"]}' if d["tur"] == "esma" else
                                   f'maksad.html#{d["id"]}' if d["tur"] == "maksad" else kart_adresi(veri, d["id"])),
                         "color": RENK[d["tur"]], "shape": {"olgu": "diamond", "esma": "star", "maksad": "hexagon"}.get(d["tur"], "dot"),
                         "size": 9 if d["tur"] == "kavram" else 12 if d["tur"] == "olgu" else 15 if d["tur"] == "esma" else 20 if d["tur"] == "maksad" else 16,
                         "font": {"size": 11 if d["tur"] == "kavram" else 14, "color": "#555" if d["tur"] == "kavram" else "#222"}})
    for k in veri.kenar:
        kenarlar.append({"from": k["kaynak"], "to": k["hedef"], "label": k["tur"], "katman": "baglanti",
                         **({"arrows": "to"} if veri.turler.get(k["tur"], {}).get("yonlu", 1) else {}),
                         "dashes": k["kuran"] == "ekip_yorumu", "width": 2.5 if k["kuran"] == "kaynak_metin" else 1.8,
                         "color": {"color": "#3b3428"}, "font": {"size": 11, "align": "middle"},
                         "title": f'{k["tur"]} · {KURAN_ADI.get(k["kuran"], k["kuran"])} · güven: {k["guven"]}'})
    for b in veri.kavram_bag:
        kenarlar.append({"from": b["dugum"], "to": b["kavram"], "katman": "kavram", "width": 0.6,
                         "color": {"color": "#c9c3b5"}, "title": b["nereden"]})
    for b in {(b["dugum"], b["olgu"]) for b in veri.olgu_bag}:
        kenarlar.append({"from": b[0], "to": b[1], "katman": "olgu", "width": 1,
                         "color": {"color": "#e2b46a"}, "title": "olgu"})
    cizge_isim = defaultdict(set)   # çizgede olgu düğümünün kendi andığı isimler (K-073)
    for x in veri.cizge_esma:
        cizge_isim[(x["cizge"], x["dugum"])].add(x["esma"])
    for b in ({(a["esma"], a["olgu"]) for a in veri.esma_atif}
              | {(c["esma"], c["olgu"]) for c in veri.esma_cevsen if c["olgu"]}   # isim → olgu (K-053, K-054)
              | {(i, o["olgu"]) for o in veri.cizge_olgu for i in cizge_isim[(o["cizge"], o["dugum"])]}):
        kenarlar.append({"from": b[0], "to": b[1], "katman": "esma", "width": 1,
                         "color": {"color": "#d48aa3"}, "title": "Esmâ"})
    for d in veri.maksadlar():   # ikinci kat → bağlı olduğu maksat (K-067)
        if d["v"].get("ust"):
            kenarlar.append({"from": d["id"], "to": f'maksad.{d["v"]["ust"]}', "katman": "maksad", "width": 2,
                             "color": {"color": "#1e3a5f"}, "title": "ikinci kat"})
    for a in veri.aday:
        if a["durum"] != "bekliyor":
            continue
        kenarlar.append({"from": a["a"], "to": a["b"], "katman": "aday", "dashes": [4, 6], "width": 1.4,
                         "label": a["tur_onerisi"] or "", "color": {"color": "#d98c1f"}, "font": {"size": 10, "color": "#b06f10"},
                         "title": f'aday · {a["yontem"]} · skor {a["skor"]:.2f}'})
    gorunen = {x["id"] for x in dugumler}
    kenarlar = [k for k in kenarlar if k["from"] in gorunen and k["to"] in gorunen]
    lejant = "".join(f'<span><i style="background:{RENK[t]}"></i>{e(TUR_ADI[t])}</span>'
                     for t in (*TUR_SIRASI, "olgu", "esma", "maksad", "kavram"))
    govde = f"""<h1>İlişki haritası</h1>
<p class="alt">Bilimsel yasalar, Kur'anî hakikatler, Risale-i Nur'un açıkladığı hadisler ve Risale-i Nur'daki kanunlar:
her biri kendi ölçütüyle derlenen ve türü belli bağlantılarla birbirine bağlanan bir bilgi çizgesi.</p>
<p class="soluk">Kartlar, kavramlar ve aralarındaki ilişkiler. Düğüme tıklayınca adı, çift tıklayınca kartın sayfası açılır.
Düz çizgi: metnin kurduğu bağlantı · kesik çizgi: ekip yorumu · turuncu kesik: incelenmemiş keşif adayı · ince gri: kavram bağı
· sarı: olgu bağı (eşkenar dörtgen düğümler olgulardır; K-049) · pembe: isim bağı (yıldızlar Esmâ'dır; K-053)
· mavi: maksat bağı (altıgenler manevi çekirdeklerdir; K-067).</p>
<div class="suzgec"><label><input type="checkbox" id="k-olgu" checked> Olgu bağları</label>
<label><input type="checkbox" id="k-esma" checked> Esmâ bağları</label>
<label><input type="checkbox" id="k-maksad" checked> Maksat bağları</label>
<label><input type="checkbox" id="k-kavram" checked> Kavram bağları</label>
<label><input type="checkbox" id="k-aday" checked> Keşif adayları</label><span class="lejant">{lejant}</span></div>
<div id="harita"></div>
<p id="secim" class="soluk">Bir düğüme tıklayın.</p>"""
    betik = f"""<script src="https://cdn.jsdelivr.net/npm/vis-network@9.1.9/standalone/umd/vis-network.min.js"></script>
<script>
(function(){{
var dugumler=new vis.DataSet({json.dumps(dugumler, ensure_ascii=False)});
var tum={json.dumps(kenarlar, ensure_ascii=False)};
tum.forEach(function(k,i){{k.id=i;}});
var kenarlar=new vis.DataSet(tum);
function suz(){{var kv=document.getElementById('k-kavram').checked, ad=document.getElementById('k-aday').checked,
ol=document.getElementById('k-olgu').checked, es=document.getElementById('k-esma').checked,
mk=document.getElementById('k-maksad').checked;
kenarlar.forEach(function(k){{var gizli=(k.katman==='kavram'&&!kv)||(k.katman==='aday'&&!ad)||(k.katman==='olgu'&&!ol)||(k.katman==='esma'&&!es)||(k.katman==='maksad'&&!mk);
if(k.hidden!==gizli)kenarlar.update({{id:k.id,hidden:gizli}});}});}}
document.getElementById('k-kavram').addEventListener('change',suz);
document.getElementById('k-aday').addEventListener('change',suz);
document.getElementById('k-olgu').addEventListener('change',suz);
document.getElementById('k-esma').addEventListener('change',suz);
document.getElementById('k-maksad').addEventListener('change',suz);
var ag=new vis.Network(document.getElementById('harita'),{{nodes:dugumler,edges:kenarlar}},
{{physics:{{solver:'forceAtlas2Based',forceAtlas2Based:{{gravitationalConstant:-45,springLength:110}},stabilization:{{iterations:300}}}},
interaction:{{hover:true,tooltipDelay:120}},edges:{{smooth:{{type:'continuous'}}}}}});
var secim=document.getElementById('secim');
ag.on('click',function(p){{if(!p.nodes.length)return;var d=dugumler.get(p.nodes[0]);
var kavram=String(d.id).indexOf('kavram.')===0;
secim.innerHTML='<b>'+d.title.replace(/</g,'&lt;')+'</b>'+(d.adres?' · <a href="'+d.adres+'">sayfasını aç</a>':'');}});
ag.on('doubleClick',function(p){{if(!p.nodes.length)return;var d=dugumler.get(p.nodes[0]);if(d.adres)location.href=d.adres;}});
}})();
</script>"""
    return sayfa(veri, "harita.html", "İlişki haritası", govde, son_ek=betik)


# --- Keşif adayları -------------------------------------------------------------

def adaylar(veri: Veri, dizin: Path) -> str:
    with open(dizin / "adaylar.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["kimlik", "yontem", "a", "b", "skor", "tur_onerisi", "durum", "kanit"])
        for a in veri.aday:
            w.writerow([a["kimlik"], a["yontem"], a["a"], a["b"], a["skor"], a["tur_onerisi"] or "", a["durum"], a["kanit"]])

    def kart(kid):
        return f'{kart_baglantisi(veri, kid, e(veri.ad(kid)))}<br><span class="soluk">{e(kid)}</span>'

    def kanit(a):
        k = a["kanit_v"]
        if "ortak_kavramlar" in k:
            return "ortak kavram: " + ", ".join(e(veri.ad(f"kavram.{x}")) for x in k["ortak_kavramlar"])
        if "ortak_ayetler" in k:
            return "ortak ayet: " + ", ".join(e(x) for x in k["ortak_ayetler"])
        if "ortak_terimler" in k:
            return "ortak terimler: " + ", ".join(e(x) for x in k["ortak_terimler"])
        return e(json.dumps(k, ensure_ascii=False))

    def turler(a):
        return "<br>".join(f'{e(t["tur"])} ({e(veri.dugum[t["kaynak"]]["tur"])}→{e(veri.dugum[t["hedef"]]["tur"])})'
                           + ("" if t.get("ekip_yorumu_olur", True) else
                              " <i>yalnız kaynak metinle</i>" if t.get("yalniz_kaynak_metin") else " <i>ekip yorumuyla kurulamaz</i>")
                           for t in a["turler_v"])

    bolumler = []
    for durum, ad in ADAY_DURUM.items():
        grup = [a for a in veri.aday if a["durum"] == durum]
        if not grup:
            continue
        satir = "".join(
            f'<tr><td>{a["skor"]:.3f}</td><td>{e(a["yontem"])}</td><td>{kart(a["a"])}</td><td>{kart(a["b"])}</td>'
            f'<td>{kanit(a)}{("<br><span class=soluk>" + e(a["karar_gerekce"]) + "</span>") if a["karar_gerekce"] else ""}</td>'
            f'<td>{turler(a)}{("<br><b>öneri: " + e(a["tur_onerisi"]) + "</b>") if a["tur_onerisi"] else ""}</td>'
            f'<td><code>{e(a["kimlik"])}</code></td></tr>' for a in grup)
        bolumler.append(f"<h2>{e(ad)} ({len(grup)})</h2><table><tr><th>Skor</th><th>Yöntem</th><th>Kart</th><th>Kart</th>"
                        f"<th>Neden</th><th>Kurulabilecek türler</th><th>Aday kimliği</th></tr>{satir}</table>")
    basari = "".join(f'<tr><td>{e(b["yontem"])}</td>' + "".join(
        f"<td>{'' if b[k] is None else b[k]}</td>" for k in ("onerilen", "bekleyen", "kabul", "ret", "ertelenen", "zaten_bagli", "isabet"))
        + "</tr>" for b in veri.basari)
    govde = f"""<h1>Keşif adayları</h1>
<p class="uyari"><b>Makine önerisi, incelenmemiş.</b> Bir aday bir iddia değildir: “bu iki karta bir insan baksın”
demektir. Bağlantının türünü, yönünü ve dayanağını inceleyen kişi seçer (K-023). Kabul: bağlantıyı
<code>baglantilar/</code> altındaki dosyaya ekleyin ve <code>aday</code> alanına kimliği yazın. Ret veya erteleme:
<code>adaylar/kararlar.yaml</code> dosyasına bir kayıt ekleyin.</p>
<p class="soluk">Tablo olarak: <a href="adaylar.csv">adaylar.csv</a></p>
<h2>Yöntemlerin isabeti</h2>
<table><tr><th>Yöntem</th><th>Önerilen</th><th>Bekleyen</th><th>Kabul</th><th>Ret</th><th>Ertelenen</th><th>Zaten bağlı</th><th>İsabet</th></tr>{basari}</table>
{''.join(bolumler) or '<p>Aday yok.</p>'}"""
    return sayfa(veri, "adaylar.html", "Keşif adayları", govde)


# --- Veritabanı ----------------------------------------------------------------------

def veritabani(veri: Veri) -> str:
    def lisans(k):
        bag = f' · <a href="{e(k["lisans_url"])}">lisans</a>' if k["lisans_url"] else ""
        return e(k["lisans"] or "") + bag

    korpus = "".join(
        f'<tr><td><code>{e(k["ad"])}</code><br>{e(k["baslik"] or "")}</td><td>{e(k["tur"] or "")}</td>'
        f'<td>{e(k["surum"] or "")}</td><td>{k["satir_sayisi"]:,}</td><td>{lisans(k)}</td></tr>'
        for k in veri.korpus)
    capraz = "".join(
        f'<li><b>{e(c["tur"])}</b>: {e(c["korpus_a"])} ↔ {e(c["korpus_b"])}: {c["esit"]}/{c["n"]} ayet aynı'
        + (f', ortalama benzerlik {c["ort"]:.2f}' if c["ort"] is not None else "") + "</li>" for c in veri.capraz)
    tablolar = "".join(f"<tr><td><code>{e(t)}</code></td><td>{n:,}</td></tr>" for t, n in veri.tablolar)
    govde = f"""<h1>Veritabanı</h1>
<p class="alt">Kartlar, kavramlar, bağlantılar, keşif adayları ve dış korpuslar tek bir SQLite dosyasında.
Her birleştirmede git'teki YAML dosyalarından baştan derlenir (K-021); elle değiştirilmez.</p>
<div class="kutular">
<a class="kutu" href="nizam.db" download><h3>⬇ nizam.db</h3><p>{veri.boyut / 1e6:.1f} MB · SQLite</p></a>
<a class="kutu" href="https://sqlitebrowser.org/"><h3>DB Browser for SQLite</h3><p>Windows'ta açmak ve sorgulamak için ücretsiz program.</p></a>
<a class="kutu" href="{DEPO}/blob/main/notlar/mimari.md"><h3>Mimari notu</h3><p>Katmanlar, kimlikler, tablolar, korpuslar ve keşif döngüsü.</p></a>
</div>
<h2>Korpuslar</h2>
<p class="soluk">Yayınlanan dosyada yalnız yayımlanmasına izin verilen korpuslar vardır; Tanzil'in Diyanet meali ve
sunnah.com koleksiyonlarının tamamı yalnız yerelde ve sunucuda durur.</p>
<table><tr><th>Korpus</th><th>Tür</th><th>Sürüm</th><th>Kayıt</th><th>Lisans</th></tr>{korpus}</table>
<h2>Çapraz denetim</h2><ul>{capraz or "<li>Yok</li>"}</ul>
<h2>Tablolar</h2>
<table><tr><th>Tablo</th><th>Satır</th></tr>{tablolar}</table>
<p class="soluk">Görünümler: {", ".join(f"<code>{e(g)}</code>" for g in veri.gorunumler)}</p>
<h2>Örnek sorgular</h2>
<pre>-- Bir kartın bütün ilişkileri (bağlantılar, kavram bağları, bekleyen adaylar)
SELECT * FROM iliski WHERE a = 'yasa.larmor' OR b = 'yasa.larmor';

-- Kur'an'da harf iskeletiyle arama (ör. 75:1'in ikinci kelimesi: "lâ uksimu" yeminleri)
SELECT sure, ayet FROM ayet_ara
WHERE ayet_ara MATCH (SELECT substr(iskelet, instr(iskelet, ' ') + 1, 4) FROM ayet
                      WHERE sure = 75 AND ayet = 1 AND korpus = 'tanzil-uthmani')
  AND korpus = 'tanzil-uthmani';

-- Diyanet mealinde kelime arama
SELECT sure, ayet, metin FROM meal_ara WHERE meal_ara MATCH 'yörüngeler';

-- Keşif yöntemlerinin isabeti
SELECT * FROM yontem_basarisi;</pre>"""
    return sayfa(veri, "veritabani.html", "Veritabanı", govde)


# --- Ana sayfa -------------------------------------------------------------------------

def ana_sayfa(veri: Veri) -> str:
    say = Counter(d["tur"] for d in veri.dugum.values())
    # Her sayı, gösterdiği şeyin sayfasına gider; Manevi'deki türler adresteki #tür ile süzülür
    def kutular(liste):
        return "".join(f'<a class="sayi" href="{e(h)}"><b>{n:,}</b><span>{e(a)}</span></a>' for n, a, h in liste)
    # Köprü (K-049): Manevi (ayet, hadis, Risale) ← Olgular → Maddi (bilimsel yasalar)
    manevi = kutular([(say["ayet"], "Ayetler", "manevi.html#ayet"), (say["hadis"], "Hadisler", "manevi.html#hadis"),
                      (len(veri.cizgeler), "RisoNur", "manevi.html#risale")])
    gorunen = gorunen_olgular(veri)
    kopru = kutular([(len(gorunen), "Olgular", "olgular.html")])
    maddi = kutular([(say["yasa"], "Bilimsel", "maddi/index.html")])
    esmali_dugum = {(x["cizge"], x["dugum"]) for x in veri.cizge_esma}
    isimli = ({a["olgu"] for a in veri.esma_atif if a["dugum"]}
              | {c["olgu"] for c in veri.esma_cevsen if c["olgu"]}
              | {b["olgu"] for b in veri.cizge_olgu if (b["cizge"], b["dugum"]) in esmali_dugum})
    esma = kutular([(say["esma"], "İsim", "esma.html"), (len(isimli & gorunen), "İsme dayanan olgu", "esma.html")])
    maksadli = {m["cizge"] for m in veri.cizge_maksad}
    maksad = kutular([(say["maksad"], "Maksat", "maksad.html"), (len(maksadli), "Maksada bağlı yer", "maksad.html")])
    # "Çizge ve keşif" kutuları (kavramlar, bağlantılar, keşif adayları) Faz 1 boyunca ana sayfada yok (K-052);
    # sayfaları duruyor: İlişki haritası, Durum ve Veritabanı'ndan ulaşılır
    govde = f"""<p class="cerceve-giris">Kâinat ve Kur'an, aynı Zât'ın birbirini tefsir eden iki eseri. Biri kudretin eseri,
diğeri kelâmın.</p>
<div class="ust-katman">
<section class="kanat k-esma"><h2>Esmâ · temel</h2><div class="sayilar">{esma}</div></section>
<section class="kanat k-maksad"><h2>Maksatlar · çekirdek</h2><div class="sayilar">{maksad}</div></section>
</div>
<div class="esma-ok" aria-hidden="true">↓</div>
<div class="kopru">
<section class="kanat k-manevi"><h2>Manevi</h2><div class="sayilar">{manevi}</div></section>
<div class="ok" aria-hidden="true">⟷</div>
<section class="kanat k-kopru"><h2>Köprü</h2><div class="sayilar">{kopru}</div></section>
<div class="ok" aria-hidden="true">⟷</div>
<section class="kanat k-maddi"><h2>Maddi</h2><div class="sayilar">{maddi}</div></section>
</div>"""
    return sayfa(veri, "index.html", "Ana sayfa", govde)


# --- Olgular: manevi hakikat ile bilimsel yasa arasındaki köprü (K-049) -------------------

def olgular_sayfasi(veri: Veri) -> str:
    kaynak = defaultdict(list)
    for b in veri.olgu_bag:
        kaynak[b["olgu"]].append(b)
    isim_kart = defaultdict(list)   # Esmâ (K-053)
    for a in veri.esma_atif:
        if a["dugum"]:
            isim_kart[(a["dugum"], a["olgu"], a["vech"], a["yer_metin_id"])].append(a)
    cizge_ad = {c["id"]: c["ad_tr"] for c in veri.cizgeler}
    etiketler = {(c["id"], n["id"]): n["etiket"] for c in veri.cizgeler for n in c["v"]["dugumler"]}

    cevsen = defaultdict(dict)   # olgu -> (metin_id, ifade) -> {bab, isimler} (K-054)
    for c in veri.esma_cevsen:
        if c["olgu"]:
            cevsen[c["olgu"]].setdefault((c["metin_id"], c["ifade"]), {"bab": c["bab"], "isimler": []})["isimler"].append(c["esma"])

    def isimler(liste, notu):
        if liste:
            adlar = list(dict.fromkeys(a["esma"] for a in liste))
            return (' <span class="isimler">· ' + ", ".join(
                f'<a href="esma.html#{e(i)}" title="{e("; ".join(a["ifade"] for a in liste if a["esma"] == i))}">{e(veri.ad(i))}</a>'
                for i in adlar) + "</span>")
        return f' <span class="soluk">· {e(notu)}</span>' if notu else ""
    gruplar: dict[str, list[dict]] = defaultdict(list)
    for d in veri.olgular():
        alan = (d["v"].get("alan") or ["diger"])[0]
        gruplar[ETIKET.get(alan, alan)].append(d)
    bolumler = []
    for alan in sorted(gruplar, key=lambda a: a.casefold()):
        kartlar = []
        for d in sorted(gruplar[alan], key=lambda d: (d["ad_tr"] or "").casefold()):
            satir, gorulen = [], set()
            for b in sorted(kaynak[d["id"]], key=lambda b: (TUR_SIRASI.index(veri.dugum[b["dugum"]]["tur"]), b["dugum"])):
                k = veri.dugum[b["dugum"]]
                vech = next((x["ad"] for x in k["v"].get("vecheler") or [] if x.get("id") == b["vech"]), None) if b["vech"] else None
                anahtar = (b["dugum"], vech, b["ozellik"])
                if anahtar in gorulen:
                    continue
                gorulen.add(anahtar)
                ad = ayet_etiketi(k["v"]) + " · " + (k["ad_tr"] or "") if k["tur"] == "ayet" else (k["ad_tr"] or b["dugum"])
                satir.append(f'<li><span class="rozet">{e(TUR_ADI[k["tur"]])}</span> '
                             f'{kart_baglantisi(veri, b["dugum"], e(ad))}'
                             + (f' <span class="soluk">› {e(vech)}</span>' if vech else "")
                             + (f' <span class="rozet">{e(ROL_ADI.get(b["rol"], b["rol"]))}</span>' if b["rol"] else "")
                             + (f' <span class="soluk">— {e(b["ozellik"])}</span>' if b["ozellik"] else "")
                             + isimler(isim_kart[(b["dugum"], b["olgu"], b["vech"], b["metin_id"])], b["esma_notu"]) + "</li>")
            for b in (x for x in veri.cizge_olgu if x["olgu"] == d["id"]):   # çizgeler (K-072, K-073)
                satir.append(f'<li><span class="rozet">{e(TUR_ADI["risale"])}</span> '
                             f'<a href="{e(cizge_dugum_adresi(veri, b["cizge"], b["dugum"]))}">{e(cizge_ad[b["cizge"]])}</a>'
                             f' <span class="soluk">› {e(etiketler[(b["cizge"], b["dugum"])])}</span>'
                             + (f' <span class="soluk">— {e(b["ozellik"])}</span>' if b["ozellik"] else "")
                             + isimler([{"esma": x["esma"], "ifade": x["ad"]} for x in veri.cizge_esma
                                        if x["cizge"] == b["cizge"] and x["dugum"] == b["dugum"]], None) + "</li>")
            cevsen_satir = [
                f'<li><span class="rozet cevsen">Cevşen {c["bab"]}. bab</span> <span class="ar-kisa" lang="ar">{e(ifade)}</span>'
                ' <span class="isimler">· ' + ", ".join(f'<a href="esma.html#{e(i)}">{e(veri.ad(i))}</a>' for i in c["isimler"])
                + "</span></li>" for (_, ifade), c in cevsen[d["id"]].items()]
            alanlar = ", ".join(ETIKET.get(a, a) for a in d["v"].get("alan") or [])
            if not satir:   # sözlükte var, bir yerde anılmıyor (doğrulayıcı uyarır)
                continue
            ara = " ".join([d["ad_tr"] or "", d["oz_tr"] or "", alanlar]
                           + [b["ozellik"] or "" for b in kaynak[d["id"]]]
                           + [b["ozellik"] or "" for b in veri.cizge_olgu if b["olgu"] == d["id"]]).lower()
            kartlar.append(
                f'<article class="kart t-olgu" id="{e(d["id"])}" data-ara="{e(ara)}"><h3>{e(d["ad_tr"] or d["id"])}</h3>'
                f'<div class="kunye"><span class="rozet">{e(alanlar)}</span><span class="rozet">{e(DURUM_ADI.get(d["durum"], d["durum"] or ""))}</span>'
                f'<a href="{DOSYA_URL}{e(d["dosya"])}">sözlük dosyası</a></div>'
                f'<p class="oz">{e(d["oz_tr"] or "")}</p>'
                + (f'<p><b>Esmâ, Cevşen\'de:</b></p><ul class="kaynak">{"".join(cevsen_satir)}</ul>' if cevsen_satir else "")
                + f'<p><b>Manevi:</b> {len(satir)} yer</p><ul class="kaynak">{"".join(satir)}</ul>'
                '<p class="soluk"><b>Maddi:</b> bilimsel yasaya bağı Faz 2\'de kurulacak (K-040).</p></article>')
        if kartlar:
            bolumler.append(f'<section><h2>{e(alan)} ({len(kartlar)})</h2>{"".join(kartlar)}</section>')
    govde = f"""<h1>Olgular</h1>
<p class="alt">Kur'an, hadis ve Risale-i Nur'un vurguladığı maddi olgular. Her olgu bir köprüdür: bir yanında onu anan
ayet, hadis ve Risale-i Nur çizgeleri (dayandığı manevi hakikat), öbür yanında açıklayan bilimsel yasa (K-049).
Hadislerdeki hârika hâdiselerde olgu, hâdisenin aştığı olağan işleyiştir. Her yerin yanında metnin olguda vurguladığı
özellik ve olgunun dayandığı isim yazar (<a href="esma.html">Esmâ</a>, K-053); Cevşenü'l-Kebîr olguyu ya da olguda
görünen işi anıyorsa o ifade ve çağırdığı isim en üstte durur (K-054, K-055); yasa bu özelliği açıklar. <i>Dayanak</i>: hakikat olgunun işleyişine dayanıyor; <i>örnek</i>: olgu benzetme
olarak geçiyor (K-051).</p>
<div class="suzgec"><input id="ara" type="search" placeholder="Ara: olgu, tanım, alan, özellik…"></div>
{"".join(bolumler)}"""
    betik = """<script>
(function(){var ara=document.getElementById('ara');ara.addEventListener('input',function(){
var q=ara.value.toLowerCase().trim();document.querySelectorAll('article.kart').forEach(function(k){
k.style.display=(!q||k.dataset.ara.indexOf(q)>=0)?'':'none';});
document.querySelectorAll('main section').forEach(function(s){
s.style.display=s.querySelector('article.kart:not([style*="none"])')?'':'none';});});})();
</script>"""
    return sayfa(veri, "olgular.html", "Olgular", govde, son_ek=betik)


# --- Esmâ: temel katman (K-053) ------------------------------------------------------

def maksad_sayfasi(veri: Veri) -> str:
    """Manevi çekirdekler (K-067): her maksat, ona dayanan çizgeler (metnin andığı ifadeyle) ve onlardan
    olgulara ve isimlere giden yollar. Faz 2'de olgulardan yasalara uzanır."""
    bolumler = []
    sira = {"maksad.tevhid": 0, "maksad.nubuvvet": 1, "maksad.hasir": 2, "maksad.adalet-ibadet": 3}
    ustler = [d for d in veri.maksadlar() if not d["v"].get("ust")]
    sirali = []
    for d in sorted(ustler, key=lambda d: (sira.get(d["id"], 9), d["ad_tr"] or "")):
        sirali.append(d)   # ikinci kat, bağlı olduğu maksadın hemen ardından
        sirali += sorted((x for x in veri.maksadlar() if x["v"].get("ust") == d["id"].split(".", 1)[1]),
                         key=lambda x: x["ad_tr"] or "")
    for d in sirali:
        satir = []
        for c in veri.cizgeler:   # çizgeler (K-072, K-073)
            liste = [m for m in veri.cizge_maksad if m["cizge"] == c["id"] and m["maksad"] == d["id"]]
            if not liste:
                continue
            ifade = "; ".join(dict.fromkeys(f'“{m["ifade"]}”' for m in liste))
            olgular = ", ".join(f'<a href="olgular.html#{e(o)}">{e(veri.ad(o))}</a>' for o in sorted(
                {x["olgu"] for x in veri.cizge_olgu if x["cizge"] == c["id"]}, key=lambda o: veri.ad(o).casefold()))
            isimler = ", ".join(f'<a class="isim" href="esma.html#{e(i)}">{e(veri.ad(i))}</a>' for i in sorted(
                {x["esma"] for x in veri.cizge_esma if x["cizge"] == c["id"]}, key=lambda i: veri.ad(i).casefold()))
            dugum = liste[0]["dugum"]
            adres = cizge_dugum_adresi(veri, c["id"], dugum) if dugum else f"manevi/{cizge_dosyasi(c)}"
            satir.append(f'<li><a href="{e(adres)}">{e(c["ad_tr"])}</a> <span class="soluk">(çizge) {e(ifade)}</span>'
                         + (f'<br><span class="soluk">Olgular:</span> {olgular}' if olgular else "")
                         + (f'<br><span class="soluk">İsimler:</span> {isimler}' if isimler else "") + "</li>")
        altlar = [x for x in veri.maksadlar() if x["v"].get("ust") == d["id"].split(".", 1)[1]]
        alt_html = ("<p><b>İkinci kat:</b> " + ", ".join(f'<a href="#{e(x["id"])}">{e(x["ad_tr"])}</a>' for x in altlar) + "</p>") if altlar else ""
        ust = d["v"].get("ust")
        if ust:
            alt_html += f'<p><b>Bağlı olduğu maksat:</b> <a href="#maksad.{e(ust)}">{e(veri.ad("maksad." + ust))}</a> (ikinci kat)</p>'

        kaynak = d["v"].get("kaynak") or {}
        not_html = f'<p class="soluk">{e(d["v"]["not"])}</p>' if d["v"].get("not") else ""
        bolumler.append(
            f'<article class="kart t-maksad{" alt-kat" if d["v"].get("ust") else ""}" id="{e(d["id"])}"><h3>{e(d["ad_tr"])}</h3>'
            f'<div class="kunye"><span class="rozet">{e(d["ad_en"] or "")}</span>'
            f'<span class="rozet">{e(DURUM_ADI.get(d["durum"], d["durum"] or ""))}</span>'
            f'<a href="{DOSYA_URL}{e(d["dosya"])}">sözlük dosyası</a></div>'
            f'<p class="soluk">Anış sözleri: {e(", ".join(d["v"].get("anis") or []))}</p>' + not_html + alt_html
            + (f'<p><b>Bu maksada dayanan yerler:</b> {len(satir)}</p><ul class="kaynak">{"".join(satir)}</ul>'
               if satir else '<p class="soluk">Henüz bir yerde anılmadı.</p>') + "</article>")
    satirlar = [f'<li><a href="manevi/{e(cizge_dosyasi(c))}">{e(c["ad_tr"])}</a></li>'
                for c in veri.cizgeler if c["v"].get("maksad_notu")]
    notlu_html = ("<h2>Maksadı bağlamda anılmayan yerler</h2><ul>" + "".join(satirlar) + "</ul>") if satirlar else ""
    govde = f"""<p class="alt">Manevi çekirdekler: Kur'an'ın takip ettiği asıl maksatlar, Risale'nin kendi sayışıyla
(Tevhid, Nübüvvet, Haşir, Adâlet ile İbâdet; İşârâtü'l-İ'câz, Sûre-i Fâtiha; e-Risale). Kur'an eserlerden ve fiillerden
Esmâ'yı çıkarır ya da haşir ve tevhid gibi bir maksadı ispat eder (Sözler, Yirmibeşinci Söz). Her çizge, metnin
andığı maksada bağlanır (K-067); olgusu olan yer aynı zamanda bilime köprüdür.</p>
{"".join(bolumler)}{notlu_html}"""
    return sayfa(veri, "maksad.html", "Maksatlar", govde)


def esma_sayfasi(veri: Veri) -> str:
    atif, fen, cevsen_yeri, cevsen_olgu = defaultdict(list), defaultdict(list), {}, defaultdict(list)
    for a in veri.esma_atif:
        atif[a["esma"]].append(a)
    for c in veri.esma_cevsen:   # K-054
        if c["olgu"]:
            cevsen_olgu[c["esma"]].append(c)
        else:
            cevsen_yeri[c["esma"]] = c
    for f in veri.esma_fen:
        fen[f["esma"]].append(f)
    cizge_ad = {c["id"]: c["ad_tr"] for c in veri.cizgeler}
    etiketler = {(c["id"], n["id"]): n["etiket"] for c in veri.cizgeler for n in c["v"]["dugumler"]}
    cizgede_anilan = defaultdict(list)   # çizgeler (K-072, K-073): ismin anıldığı düğümler
    for x in veri.cizge_esma:
        cizgede_anilan[x["esma"]].append(x)
    kartlar = []
    def olgu_sayisi(i):
        return len({a["olgu"] for a in atif[i]} | {c["olgu"] for c in cevsen_olgu[i]})
    for d in sorted(veri.esmalar(), key=lambda d: (-olgu_sayisi(d["id"]), (d["ad_tr"] or "").casefold())):
        olgular = defaultdict(list)
        for a in atif[d["id"]]:
            olgular[a["olgu"]].append(a)
        satir = []
        for o, liste in sorted(olgular.items(), key=lambda t: veri.ad(t[0]).casefold()):
            yerler = []
            for a in liste:
                k = veri.dugum[a["dugum"]]
                ad = ayet_etiketi(k["v"]) + " · " + (k["ad_tr"] or "") if k["tur"] == "ayet" else (k["ad_tr"] or a["dugum"])
                yerler.append(f'{kart_baglantisi(veri, a["dugum"], e(ad))} <span class="soluk">“{e(a["ifade"])}”</span>')
            satir.append(f'<li><a href="olgular.html#{e(o)}">{e(veri.ad(o))}</a>: ' + "; ".join(dict.fromkeys(yerler)) + "</li>")
        fen_alanlari = defaultdict(list)
        for x in veri.fen_alan:
            fen_alanlari[x["fen"]].append(ETIKET.get(x["alan"], x["alan"]))
        fen_html = "".join(f'<li><b>{e(f["fen"])}</b> <span class="soluk">“{e(f["ifade"])}”</span>'
                           + (f' <span class="rozet">{e(", ".join(fen_alanlari[f["fen"]]))}</span>' if fen_alanlari[f["fen"]] else "")
                           + "</li>" for f in fen[d["id"]])
        cv_satir = [f'<li><a href="olgular.html#{e(c["olgu"])}">{e(veri.ad(c["olgu"]))}</a>: <span class="ar-kisa" lang="ar">{e(c["ifade"])}</span>'
                    f' <span class="soluk">({c["bab"]}. bab)</span></li>'
                    for c in sorted(cevsen_olgu[d["id"]], key=lambda c: veri.ad(c["olgu"]).casefold())]
        cy = cevsen_yeri.get(d["id"])
        cy_html = (f'<p class="cevsen"><b>Cevşen:</b> <span class="ar-kisa" lang="ar">{e(cy["ifade"])}</span> '
                   f'<span class="soluk">({cy["bab"]}. bab)</span></p>' if cy else "")
        not_html = f'<p class="soluk">{e(d["v"]["not"])}</p>' if d["v"].get("not") else ""
        cz_satir = []
        for cid in dict.fromkeys(x["cizge"] for x in cizgede_anilan[d["id"]]):
            yerler = [x for x in cizgede_anilan[d["id"]] if x["cizge"] == cid]
            cz_satir.append(f'<li><a href="manevi/{e(cizge_dosyasi(next(c for c in veri.cizgeler if c["id"] == cid)))}">{e(cizge_ad[cid])}</a>: '
                            + "; ".join(dict.fromkeys(
                                f'<a href="{e(cizge_dugum_adresi(veri, cid, x["dugum"]))}">{e(etiketler.get((cid, x["dugum"]), x["dugum"]))}</a>'
                                f' <span class="soluk">“{e(x["ad"])}”</span>' for x in yerler)) + "</li>")
        ara = " ".join([d["ad_tr"] or "", d["ad_en"] or ""] + [veri.ad(o) for o in olgular]
                       + [veri.ad(c["olgu"]) for c in cevsen_olgu[d["id"]]]).lower()
        kartlar.append(
            f'<article class="kart t-esma" id="{e(d["id"])}" data-ara="{e(ara)}"><h3>{e(d["ad_tr"] or d["id"])}</h3>'
            f'<div class="kunye"><span class="rozet">{e(d["ad_en"] or "")}</span>'
            f'<span class="rozet">{e(DURUM_ADI.get(d["durum"], d["durum"] or ""))}</span>'
            f'<a href="{DOSYA_URL}{e(d["dosya"])}">sözlük dosyası</a></div>'
            + cy_html + not_html
            + (f'<p><b>Risale\'de bu ismi anan fen:</b></p><ul class="kaynak">{fen_html}</ul>' if fen_html else "")
            + (f'<p><b>Cevşen\'de olguyla birlikte:</b> {len(cv_satir)}</p><ul class="kaynak">{"".join(cv_satir)}</ul>' if cv_satir else "")
            + (f'<p><b>Metinlerde bağlamda anıldığı olgular:</b> {len(olgular)}</p><ul class="kaynak">{"".join(satir)}</ul>' if satir else "")
            + (f'<p><b>Risale-i Nur çizgelerinde:</b> {len(cz_satir)}</p><ul class="kaynak">{"".join(cz_satir)}</ul>' if cz_satir else "")
            + ("" if satir or cv_satir or cz_satir else '<p class="soluk">Henüz bir yerde anılmadı.</p>') + "</article>")
    govde = f"""<p class="alt">“Herbir şeyin hakikati, bir isme veyâhut çok esmâya istinâd eder.” (Sözler, Otuzikinci Söz,
Üçüncü Mevkıf; e-Risale).</p>
<div class="suzgec"><input id="ara" type="search" placeholder="Ara: isim, olgu…"></div>
{"".join(kartlar)}"""
    betik = """<script>
(function(){var ara=document.getElementById('ara');ara.addEventListener('input',function(){
var q=ara.value.toLowerCase().trim();document.querySelectorAll('article.kart').forEach(function(k){
k.style.display=(!q||k.dataset.ara.indexOf(q)>=0)?'':'none';});});})();
</script>"""
    return sayfa(veri, "esma.html", "Esmâ", govde, son_ek=betik)


# --- Durum: ilerleme ve açık işler (K-037) ----------------------------------------

GEREKEN_HAKEM = {"bilim": "bilim", "ilahiyat": "ilahiyat ya da Risale", "capraz": "bilim + ilahiyat ya da Risale"}


def _gereken_hakem(veri: Veri, k: dict) -> str:
    yk, yh = veri.dugum[k["kaynak"]]["tur"] == "yasa", veri.dugum[k["hedef"]]["tur"] == "yasa"
    return GEREKEN_HAKEM["bilim" if yk and yh else "capraz" if yk != yh else "ilahiyat"]


def durum(veri: Veri) -> str:
    kartlar = sorted(veri.kartlar(), key=lambda d: (TUR_SIRASI.index(d["tur"]), (d["ad_tr"] or "").casefold()))
    notlar = {d["id"]: [" ".join(str(n).split()) for n in d["v"].get("dogrulama_notlari") or []] for d in kartlar}
    kavramli = {b["dugum"] for b in veri.kavram_bag if b["nereden"] == "kart"}
    gorselsiz = [d for d in kartlar if d["tur"] == "yasa" and not canli_var(d)]
    bekleyen_bag = [k for k in veri.kenar if not k["onayli"]]
    bekleyen_aday = sum(1 for a in veri.aday if a["durum"] == "bekliyor")
    acik = sum(len(v) for v in notlar.values())

    def bag(kid: str) -> str:
        return f'{kart_baglantisi(veri, kid, e(veri.ad(kid)))}'

    sayilar = [(len(kartlar), "kart"), (sum(d["durum"] == "incelemede" for d in kartlar), "incelemede"),
               (sum(d["durum"] == "onayli" for d in kartlar), "onaylı"), (acik, "açık doğrulama notu"),
               (len(veri.kenar), "bağlantı"), (len(bekleyen_bag), "hakem bekleyen bağlantı"),
               (bekleyen_aday, "karar bekleyen aday"), (len(gorselsiz), "görseli eksik yasa")]
    sayi_html = "".join(f'<div class="sayi"><b>{n:,}</b><span>{e(a)}</span></div>' for n, a in sayilar)

    def hucre(n: int) -> str:
        return f'<td class="n{" sifir" if not n else ""}">{n}</td>'
    satirlar = []
    for tur in TUR_SIRASI:
        g = [d for d in kartlar if d["tur"] == tur]
        satirlar.append(f"<tr><td>{e(TUR_ADI[tur])}</td>" + hucre(len(g))
                        + "".join(hucre(sum(d["durum"] == s for d in g)) for s in ("taslak", "incelemede", "onayli"))
                        + hucre(sum(len(notlar[d["id"]]) for d in g)) + hucre(sum(d["id"] in kavramli for d in g)) + "</tr>")
    tablo = ('<table class="durum-tablo"><tr><th>Tür</th><th>Kart</th><th>Taslak</th><th>İncelemede</th><th>Onaylı</th>'
             f'<th>Açık not</th><th>Kavramı dolu</th></tr>{"".join(satirlar)}</table>')

    # Aynı not üç ya da daha çok kartta geçiyorsa tek bir iştir
    sayac = Counter(n for v in notlar.values() for n in set(v))
    tekrar = [n for n, s in sayac.most_common() if s >= 3]
    is_html = "".join(
        f'<tr><td>{e(n)}</td><td class="n">{sayac[n]}</td><td><details class="liste"><summary>kartlar</summary><ul>'
        + "".join(f"<li>{bag(kid)}</li>" for kid, v in notlar.items() if n in v) + "</ul></details></td></tr>"
        for n in tekrar)
    kalan = {kid: [n for n in v if n not in tekrar] for kid, v in notlar.items()}
    kart_notlari = []
    for tur in TUR_SIRASI:
        g = [(d, kalan[d["id"]]) for d in kartlar if d["tur"] == tur and kalan[d["id"]]]
        if not g:
            continue
        ic = "".join(f'<li>{bag(d["id"])} <span class="soluk">({e(d["sorumlu"] or "-")})</span><ul>'
                     + "".join(f"<li>{e(n)}</li>" for n in v) + "</ul></li>" for d, v in g)
        kart_notlari.append(f'<details class="liste"><summary>{e(TUR_ADI[tur])}: {sum(len(v) for _, v in g)} not, '
                            f'{len(g)} kart</summary><ul>{ic}</ul></details>')

    bag_html = "".join(
        f'<tr><td>{bag(k["kaynak"])} → {bag(k["hedef"])}</td><td>{e(k["tur"])}</td>'
        f'<td>{e(KURAN_ADI.get(k["kuran"], k["kuran"]))}</td><td>{e(k["guven"] or "-")}</td>'
        f'<td>{e(_gereken_hakem(veri, k))}</td><td class="n">{k["onay_sayisi"]}</td></tr>' for k in bekleyen_bag)
    olgusuz = [d for d in kartlar if d["tur"] != "yasa" and d["id"] not in {b["dugum"] for b in veri.olgu_bag}]
    # Çizgeler (K-072, K-073): Sözler'in ilerlemesi, her çizgenin durumu ve doğrulama notları
    cz_satir = "".join(
        f'<tr><td><a href="manevi/{e(cizge_dosyasi(c))}">{e(c["ad_tr"])}</a></td>'
        f'<td>{e(DURUM_ADI.get(c["durum"], c["durum"]))}</td><td class="n">{len(c["v"]["dugumler"])}</td>'
        f'<td class="n">{sum(1 for x in veri.cizge_olgu if x["cizge"] == c["id"])}</td>'
        f'<td>{"; ".join(e(" ".join(str(n).split())) for n in c["v"].get("dogrulama_notlari") or []) or "-"}</td></tr>'
        for c in veri.cizgeler)
    sozler = len({c["bolum"] for c in veri.cizgeler if re.fullmatch(r"sozler/\d+", c["bolum"])})   # Söz başına bir (Zeyl ayrı çizge)
    cizge_bolumu = (f'<p class="soluk">Sözler: {sozler} / 33 Söz çizgede (K-073).</p>'
                    '<table class="durum-tablo"><tr><th>Çizge</th><th>Durum</th><th>Düğüm</th><th>Olgu</th>'
                    f'<th>Doğrulama notu</th></tr>{cz_satir}</table>')
    if veri.kenar:
        bag_bolumu = ('<p class="soluk">Yasa ile yasa dışı bir kart arasındaki bağlantı, biri bilimden biri ilahiyat ya da '
                      'Risale alanından iki hakem onayı olmadan onaylı sayılmaz (K-006).</p>'
                      '<table class="durum-tablo"><tr><th>Bağlantı</th><th>Tür</th><th>Kuran</th><th>Güven</th>'
                      f'<th>Gereken hakem</th><th>Onay</th></tr>{bag_html}</table>')
    else:
        bag_bolumu = ('<p class="soluk">Bağlantı aşaması henüz açılmadı (K-040): önce Maddi ve Manevi kartların inşası '
                      'tamamlanacak, sonra düğümler arasındaki bağlantılar kurulacak.</p>')
    kavramsiz = [d for d in kartlar if d["id"] not in kavramli]
    eksik = [f'<details class="liste"><summary>Canlı görseli olmayan yasa: {len(gorselsiz)}</summary><ul>'
             + "".join(f'<li>{bag(d["id"])}</li>' for d in gorselsiz) + "</ul></details>",
             f'<details class="liste"><summary><code>kavramlar</code> alanı boş kart: {len(kavramsiz)}</summary><ul>'
             + "".join(f'<li>{bag(d["id"])} <span class="soluk">({e(TUR_ADI[d["tur"]])})</span></li>' for d in kavramsiz)
             + "</ul></details>"]
    govde = f"""<h1>Durum</h1>
<p class="alt">Kartların, bağlantıların ve açık işlerin güncel durumu. Her birleştirmede kartlardan yeniden üretilir;
ayrıntı: <a href="{DOSYA_URL}notlar/sistem-incelemesi.md">sistem incelemesi</a>.</p>
<div class="sayilar">{sayi_html}</div>
<h2>Risale-i Nur çizgeleri</h2>{cizge_bolumu}
<h2>Kartlar</h2>{tablo}
<h2>Tekrar eden işler</h2>
<p class="soluk">Aynı doğrulama notu üç ya da daha çok kartta geçiyorsa tek bir iş olarak burada.</p>
<table class="durum-tablo"><tr><th>İş</th><th>Kart</th><th></th></tr>{is_html}</table>
<h2>Kart başına kalan notlar</h2>{"".join(kart_notlari) or '<p class="soluk">Yok.</p>'}
<h2>Hakem bekleyen bağlantılar</h2>
{bag_bolumu}
<h2>Eksikler</h2>{"".join(eksik)}
<h2>Olgular</h2>
<p class="soluk">Sözlükte {len(veri.olgular())} olgu; sitede görünen <a href="olgular.html">{len(gorunen_olgular(veri))} olgu</a>,
{len(veri.olgu_bag)} ayet ve hadis atfı, {len(veri.cizge_olgu)} çizge düğümü
(K-049, K-073). Bilim kanadı yasa sırasını Olgular sayfasından seçebilir.</p>
<details class="liste"><summary>Olgu atfı olmayan ayet ve hadis kartı: {len(olgusuz)}</summary><ul>
{"".join(f'<li>{bag(d["id"])} <span class="soluk">({e(TUR_ADI[d["tur"]])})</span></li>' for d in olgusuz)}</ul></details>
<p><a href="adaylar.html">Keşif adayları</a>: {bekleyen_aday} aday karar bekliyor.</p>"""
    return sayfa(veri, "durum.html", "Durum", govde)


# --- Maddi: her yasa için ayrı sayfa, solda ağaç (K-030, K-031) --------------------

def bilim_agaci(veri: Veri, aktif: str | None) -> str:
    """Sol ağaç: alan (kartın ilk 'alan' etiketi) → yasa. Arama kutusu ağacı süzer."""
    gruplar: dict[str, list[dict]] = defaultdict(list)
    for d in veri.kartlar("yasa"):
        alanlar = ((d["v"].get("etiketler") or {}).get("alan") or ["diger"])
        gruplar[ETIKET.get(alanlar[0], alanlar[0])].append(d)
    dallar = []
    for alan in sorted(gruplar, key=lambda a: a.casefold()):
        secili = ' class="aktif"'
        ogeler = "".join(
            f'<li><a href="{e(bilim_dosyasi(d))}"{secili if d["id"] == aktif else ""} '
            f'data-ara="{e((d["ad_tr"] or "").lower())}">{e(d["ad_tr"] or d["id"])}</a></li>'
            for d in sorted(gruplar[alan], key=lambda d: (d["ad_tr"] or "").casefold()))
        dallar.append(f'<details open><summary>{e(alan)} <span>{len(gruplar[alan])}</span></summary><ul>{ogeler}</ul></details>')
    return (f'<aside class="agac" id="agac">'
            f'<input type="search" id="agac-ara" placeholder="Yasa ara…" aria-label="Yasa ara">{"".join(dallar)}</aside>')


def bilim_cercevesi(agac: str, makale: str) -> str:
    """Sol ağaç ve sayfa; üstteki düğme ağacı gizler ya da gösterir, seçim tarayıcıda hatırlanır."""
    return ('<div class="agac-cubuk"><button type="button" class="agac-dugme" aria-controls="agac" aria-expanded="true">'
            '☰ Yasa menüsünü gizle</button></div>'
            f'<div class="bilim" id="bilim">{agac}{makale}</div>'
            '<script>try{if(localStorage.getItem("agac-kapali")==="1")document.getElementById("bilim").classList.add("kapali")}catch(e){}</script>')


AGAC_BETIK = """<script>
(function(){var g=document.getElementById('agac-ara');if(!g)return;
g.addEventListener('input',function(){var q=g.value.toLowerCase().trim();
document.querySelectorAll('.agac details').forEach(function(d){var var_=0;
d.querySelectorAll('li').forEach(function(li){var a=li.querySelector('a');var gor=!q||a.dataset.ara.indexOf(q)>=0;
li.style.display=gor?'':'none';if(gor)var_++;});d.style.display=var_?'':'none';if(q)d.open=true;});});})();
(function(){var b=document.querySelector('.agac-dugme'),k=document.getElementById('bilim');if(!b||!k)return;
function yaz(){var kap=k.classList.contains('kapali');b.setAttribute('aria-expanded',kap?'false':'true');
b.textContent=kap?'☰ Yasa menüsünü göster':'☰ Yasa menüsünü gizle';}
yaz();b.addEventListener('click',function(){k.classList.toggle('kapali');yaz();
try{localStorage.setItem('agac-kapali',k.classList.contains('kapali')?'1':'0');}catch(e){}});})();
</script>"""


def canli_var(d: dict) -> bool:
    return (ortak.CANLI_DIZINI / (Path(d["dosya"]).stem + ".js")).exists()


def bilim_sayfasi(veri: Veri, d: dict, onceki: dict | None, sonraki: dict | None) -> str:
    v, kid = d["v"], d["id"]
    kullanim_animasyonu = kid == "yasa.maxwell-denklemleri" and canli_var(d)
    et = v.get("etiketler") or {}
    rozet = [ETIKET.get(et.get("statu"), et.get("statu") or "")] + [ETIKET.get(a, a) for a in et.get("alan") or []] \
        + [ETIKET.get(o, o) for o in et.get("olcek") or []] + [DURUM_ADI.get(d["durum"], d["durum"] or "")]
    parca = [f'<h1>{e(d["ad_tr"] or kid)}</h1>', f'<p class="alt">{e(" ".join(v["oz"]["tr"].split()))}</p>',
             '<div class="kunye">' + "".join(f'<span class="rozet">{e(r)}</span>' for r in rozet if r) + "</div>"]
    son_ek = ""
    if canli_var(d):
        parca.append('<section class="canli-bolum"><div id="canli" class="canli"></div></section>')
        son_ek = (f'<script src="../canli/ortak.js"></script>\n'
                  f'<script src="../canli/{e(Path(d["dosya"]).stem)}.js"></script>\n')
    else:
        sim = v.get("simulasyon")
        parca.append('<section class="canli-bolum bos"><p>Bu yasa için canlı görsel henüz hazırlanmadı.'
                     + (f' Benzetim: <a href="{e(sim)}">{e(sim)}</a>' if sim and sim.startswith("http") else "")
                     + "</p></section>")
    den = v.get("denklem") or {}
    if den.get("latex"):
        parca.append(f'<h2>Denklem</h2><div class="denklem">\\[{e(den["latex"])}\\]</div>')
        if den.get("aciklama"):
            parca.append(f'<p class="soluk">{e(" ".join(den["aciklama"].split()))}</p>')
        if kid == "yasa.maxwell-denklemleri":
            parca.append(
                '<section class="maxwell-grid" aria-label="Maxwell denklemlerinin ayrı ayrı açıklaması">'
                '<article class="maxwell-yasa"><h3>1 · Elektrik için Gauss yasası</h3>'
                '<code class="maxwell-formul">∇ · E = ρ / ε₀</code>'
                '<p>Ortamda hiçbir hareket veya zamanla değişim olmasa bile duran bir elektrik yükü etrafında elektrik alan oluşturur.</p>'
                '<div id="maxwell-gauss-elektrik" class="canli"></div></article>'
                '<article class="maxwell-yasa"><h3>2 · Manyetik Gauss yasası</h3>'
                '<code class="maxwell-formul">∇ · B = 0</code>'
                '<p>Manyetik alanın noktasal bir kaynağı yoktur.Tek başına bir kuzey ya da güney manyetik kutup gözlenmez. Alan çizgileri mıknatıs dışında N’den S’ye, mıknatısın içinde S’den N’ye dönerek kapalı döngüler oluşturur.</p>'
                '<div id="maxwell-gauss-manyetik" class="canli"></div></article>'
                '<article class="maxwell-yasa"><h3>3 · Faraday indüksiyon yasası</h3>'
                '<code class="maxwell-formul">∇ × E = −∂B / ∂t</code>'
                '<p>Zamanla değişen manyetik alan, çevresinde dolaşan bir elektrik alan oluşturur. Alan değişiminin yönü tersine döndüğünde elektrik alanın dolaşım yönü de değişir.</p>'
                '<div id="maxwell-faraday" class="canli"></div></article>'
                '<article class="maxwell-yasa"><h3>4 · Ampère–Maxwell yasası</h3>'
                '<code class="maxwell-formul">∇ × B = μ₀J + μ₀ε₀ ∂E / ∂t</code>'
                '<p>Elektrik akımı ve zamanla değişen elektrik alan, çevrelerinde dolaşan manyetik alan oluşturur. İkinci terim, boşlukta da elektromanyetik dalganın yayılabilmesini sağlar.</p>'
                '<div id="maxwell-ampere" class="canli"></div></article>'
                '</section>'
                '<section class="maxwell-ekleme" aria-labelledby="maxwell-ekleme-baslik">'
                '<h4 id="maxwell-ekleme-baslik">Maxwell neyi ekledi?</h4>'
                '<div id="maxwell-kondansator"></div>'
                '<div class="maxwell-ekleme-aciklama">'
                '<h4>Sorun neydi?</h4>'
                '<p>Ampère yasasının ilk biçiminde manyetik alan, telden geçen iletim akımıyla ilişkilendirilirdi. Zamanla değişen akımla şarj olan ideal bir kondansatörde:</p>'
                '<ul><li>Teldeki iletim akımı kondansatöre kadar gelir.</li>'
                '<li>Plakalar arasında boşluk vardır; aradan iletim yükü geçmez.</li></ul>'
                '<p>Telin çevresindeki aynı halkayı iki farklı yüzeyle kapatabilirsiniz. Tele dokunan yüzey akımı keserken plakalar arasından geçen yüzey iletim akımını kesmez. Yalnız iletim akımına dayanan eski biçim, aynı halka için çelişkili sonuç verir.</p>'
                '<h4>Maxwell’in çözümü</h4>'
                '<p>Plakalar arasında iletim yükü geçmese de elektrik alan zamanla değişir. Maxwell bu değişimi denkleme ekleyerek manyetik alanın kaynağına iletim akımının yanında yer değiştirme akımını da kattı:</p>'
                '<code class="maxwell-ekleme-formul">∇ × B = μ₀J + μ₀ε₀ ∂E/∂t</code>'
                '<p>İdeal kondansatörde plakalar arasındaki yer değiştirme akımının büyüklüğü teldeki iletim akımının büyüklüğüne eşittir. Bu yüzden animasyonda terim açıkken tel ve plakalar arasındaki mavi halkalar aynı parlaklıkta gösterilir.</p>'
                '<h4>Neden önemli?</h4>'
                '<p>Bu terim, değişen elektrik alanın da manyetik alan oluşturmasını sağlar. Faraday yasasıyla birlikte elektromanyetik dalgaların boşlukta ilerleyebilmesini açıklar; radyo, Wi‑Fi ve ışık elektromanyetik dalgalardır.</p>'
                '</div></section>'
            )
            son_ek += '<script>window.MaxwellDenklemleri && window.MaxwellDenklemleri.baslat();</script>\n'
    if v.get("calisma_prensibi"):
        parca.append(f'<h2>Nasıl çalışır?</h2><p>{e(" ".join(v["calisma_prensibi"].split()))}</p>')
    if v.get("kullanim"):
        parca.append("<h2>Nerede kullanılır?</h2>")
        if kullanim_animasyonu:
            parca.append(
                '<section class="maxwell-uygulamalar" aria-label="Maxwell denklemlerinin kullanım alanları">'
                '<article class="maxwell-uygulama maxwell-optik-kart" style="--uygulama-renk:#6d28d9">'
                '<span class="uygulama-turu">Optik ve malzeme</span><h3>Işık ve dalga kılavuzları</h3>'
                '<p>Hava-cam sınırında ışığın yansımasını ve kırılmasını, ayrıca ortamdaki elektromanyetik alanların davranışını açıklar.</p>'
                '<div id="maxwell-optik" class="maxwell-optik canli"></div>'
                '<h4>Animasyon neyi gösteriyor?</h4>'
                '<p class="optik-aciklama">Işık iki ortamın sınırına geldiğinde bir kısmı yansır, bir kısmı ikinci ortama kırılarak geçer. Camda ışık yavaşlar ve dalga boyu kısalır; frekansı değişmez. “Yönü değiştir” ile camdan havaya geçişi de inceleyebilirsiniz.</p>'
                '<h4>Maxwell burada neyi açıklar?</h4>'
                '<p class="optik-aciklama">Işık elektromanyetik bir dalgadır. Elektrik alan (E) ve manyetik alan (B) birbirine ve ışığın gidiş yönüne diktir. Yansıma ve kırılma, bu alanların iki ortamın sınırında uyması gereken koşullardan çıkar.</p>'
                '<h4>Deneyin</h4>'
                '<p class="optik-deney">Havadan cama geçişte açıyı yaklaşık 56°’ye getirin: p-polarize ışıkta yansıma çok azalır (Brewster açısı). Bu durumda elektrik alan, gelme düzlemi içinde salınır.</p>'
                '<p class="optik-deney">“Yönü değiştir”e basıp ışığı camdan havaya gönderin. Açıyı yaklaşık 42°’nin üzerine çıkarınca kırılan ışık kaybolur: tam iç yansıma.</p>'
                '<p class="optik-not">Çizim şematiktir: hız, dalga boyu ve alan büyüklükleri gerçek ölçekte değildir. Yansıma zayıfken de görülebilsin diye yansıyan dalga büyütülmüştür.</p>'
                '</article>'
                '<article class="maxwell-uygulama maxwell-wireless">'
                '<div class="maxwell-wireless-baslik"><div><span class="uygulama-turu">Haberleşme · İnteraktif gösterim</span>'
                '<h3>Kablosuz iletişimde Maxwell</h3>'
                '<p>Modem antenindeki değişken akım dalgayı başlatır. Dalga yoluna çıkan yüzeyden yansıma olabilir; doğrudan ve yansıyan dalgalar telefona farklı zamanlarda ulaşır.</p></div></div>'
                '<div id="canli-kullanim" class="canli"></div></article>'
                '<div class="maxwell-uygulama-kartlari">'
                '<article class="maxwell-uygulama maxwell-radar-kart maxwell-radar" style="--uygulama-renk:#3566c9">'
                '<span class="uygulama-turu">Radar · Yankı ve mesafe ölçümü</span><h3>Radar dalgası cisme çarpınca</h3>'
                '<p>Radar kısa bir elektromanyetik dalga gönderir ve cisimden dönen yankıyı alır. Animasyonda mesafeyi değiştirerek dalganın gidiş-dönüş süresinin nasıl değiştiğini izleyin. </p>'
                '<div id="maxwell-radar" class="canli"></div>'
                '<h4>Maxwell burada neyi açıklar?</h4>'
                '<p class="radar-aciklama">Maxwell denklemleri, elektromanyetik dalganın nasıl oluşup yayıldığını açıklar; dalga bir maddeyle karşılaştığında ne olacağını da ortamın özellikleriyle birlikte belirler. İletkenlik, elektriksel geçirgenlik ve manyetik geçirgenlik, denklemlerin madde içindeki çözümünü etkiler.</p>'
                '<p class="radar-aciklama">İletkenliği sıfır olmayan bir maddede dalganın elektrik alanı yükleri hareket ettirip akım oluşturabilir. Bu akımın enerjisinin bir bölümü ısıya dönüşür; uygun özellikteki bir soğurucu malzemede dalga ilerledikçe zayıflar ve enerjisinin büyük bölümü ısı olarak soğurulur.</p>'
                '<p class="radar-aciklama">Bu soğurma Maxwell denklemlerine aykırı değildir; aynı denklemler, bu kez boşluk yerine madde ortamının özellikleri hesaba katılarak çözülür. Radar dalgasının gidiş-dönüş süresi de yankının uzaklığını belirlemeye yarar.</p>'
                '<p class="radar-aciklama">Çizim şematiktir: uzaklık ve süre gerçek ölçekte değildir; radar ekranındaki iz, yankının gelişini temsil eder.</p>'
                '</article></div></section>'
            )
        else:
            parca.append("<ul>" + "".join(f"<li>{e(str(x))}</li>" for x in v["kullanim"]) + "</ul>")
    if v.get("gecerlilik"):
        parca.append(f'<h2>Sınırları</h2><p>{e(" ".join(v["gecerlilik"].split()))}</p>')
    k = v.get("kesif") or {}
    if k:
        parca.append(f'<h2>Keşif</h2><p><b>{e(", ".join(k.get("kim") or []))}</b> ({e(str(k.get("yil", "")))})'
                     + (f'. {e(" ".join(str(k.get("nasil", "")).split()))}' if k.get("nasil") else "") + "</p>")
    baglar = kart_bagları(veri, kid).replace('href="maddi/', 'href="').replace('href="manevi.html', 'href="../manevi.html')
    if baglar:
        parca.append(f"<h2>Bağlantılar</h2>{baglar}")
    kavramlar = sorted({b["kavram"] for b in veri.kavram_bag if b["dugum"] == kid})
    if kavramlar:
        parca.append('<div class="etiketler">' + "".join(f"<span>{e(veri.ad(x))}</span>" for x in kavramlar) + "</div>")
    tn = v.get("tefekkur_notu") or {}
    if tn.get("metin"):
        parca.append(f'<aside class="mana"><b>Mana katmanı</b> <span class="soluk">(ekip notu, {e(DURUM_ADI.get(tn.get("durum"), tn.get("durum") or ""))})</span>'
                     f'<p>{e(" ".join(tn["metin"].split()))}</p></aside>')
    notlar = v.get("dogrulama_notlari") or []
    parca.append(f'<p class="soluk">Kaynaklar: {e(", ".join(v.get("kaynaklar") or []))} · '
                 f'<a href="{DOSYA_URL}{e(d["dosya"])}">kart dosyası</a>'
                 + (f' · açık doğrulama notu: {len(notlar)}' if notlar else "") + "</p>")
    gez = '<nav class="sayfa-gez">' + (f'<a href="{e(bilim_dosyasi(onceki))}">← {e(onceki["ad_tr"])}</a>' if onceki else "<span></span>") \
        + (f'<a href="{e(bilim_dosyasi(sonraki))}">{e(sonraki["ad_tr"])} →</a>' if sonraki else "") + "</nav>"
    govde = bilim_cercevesi(bilim_agaci(veri, kid), f'<article class="yasa">{"".join(parca)}{gez}</article>')
    mathjax = '\n<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-chtml.js"></script>'
    return sayfa(veri, f"maddi/{bilim_dosyasi(d)}", d["ad_tr"] or kid, govde, bas_ek=mathjax,
                 son_ek=son_ek + AGAC_BETIK, kok="../")


def bilim_dizini(veri: Veri) -> str:
    kartlar = sorted(veri.kartlar("yasa"), key=lambda d: (d["ad_tr"] or "").casefold())
    kutular = "".join(
        f'<a class="kutu" href="{e(bilim_dosyasi(d))}"><h3>{e(d["ad_tr"] or d["id"])}</h3>'
        f'<p>{e(" ".join(d["v"]["oz"]["tr"].split()))}</p>'
        f'<p class="soluk">{e(", ".join(ETIKET.get(a, a) for a in (d["v"].get("etiketler") or {}).get("alan") or []))}'
        f'{" · ▶ canlı görsel" if canli_var(d) else ""}</p></a>' for d in kartlar)
    # Bilim alanı → Risale'nin adını andığı fen → isimler (K-061)
    fen_isim = defaultdict(list)
    for x in veri.esma_fen:
        if x["esma"] not in fen_isim[x["fen"]]:
            fen_isim[x["fen"]].append(x["esma"])
    alan_fen = defaultdict(list)
    for x in veri.fen_alan:
        alan_fen[x["alan"]].append(x["fen"])
    olgu_alanlari = sorted({a for d in veri.olgular() for a in d["v"].get("alan") or []}, key=lambda a: ETIKET.get(a, a).casefold())
    satirlar = "".join(
        f'<li><b>{e(ETIKET.get(a, a))}</b>: ' + ("; ".join(
            f'{e(fen)} (' + ", ".join(f'<a class="isim" href="../esma.html#{e(i)}">{e(veri.ad(i))}</a>' for i in fen_isim[fen]) + ")"
            for fen in alan_fen[a]) if alan_fen[a] else '<span class="soluk">Risale\'de adı anılan bir fen yok</span>') + "</li>"
        for a in olgu_alanlari)
    fenler = f'<section class="fen-alan"><h2>Bilim alanları ve Risale\'nin fenleri</h2><ul class="kaynak">{satirlar}</ul></section>'
    govde = bilim_cercevesi(bilim_agaci(veri, None), f'<article class="yasa">\n{fenler}<div class="kutular">{kutular}</div></article>')
    return sayfa(veri, "maddi/index.html", "Maddi", govde, son_ek=AGAC_BETIK, kok="../")


# --- Çizgeler (K-072, K-073): Risale bölümünün mana, temsil ve olguları ---------------

def _cz_isimler(esma) -> str:
    return "".join(f'<span class="isim">{e(x)}</span>' for x in esma or [])


def _cz_maksadlar(veri: Veri, c: dict, did: str, kok: str) -> str:
    return "".join(f'<a class="maksad" href="{kok}maksad.html#maksad.{e(m["maksad"])}" title="{e(m["ifade"])}">'
                   f'Maksat: {e(veri.ad("maksad." + m["maksad"]))}</a>'
                   for m in c.get("maksad") or [] if m.get("dugum") == did)


def _cz_baslik(d: dict) -> str | None:
    return d.get("baslik") or ortak.CIZGE_TURLERI.get(d["tur"])


def _cz_icerik(veri: Veri, c: dict, d: dict, kok: str) -> str:
    """Kutunun içi: etiket (başlık ya da küçük başlıkla), alt satır, ayet, isimler ve maksat."""
    kb = _cz_baslik(d)
    if d.get("alt"):
        bas = (f'<div class="kb">{e(kb)}</div>' if kb and d["tur"] not in ("hakikat", "vazife") else "") + \
              f'<div class="b">{e(d["etiket"])}</div><div class="s">{e(d["alt"])}</div>'
    elif kb:
        bas = f'<div class="kb">{e(kb)}</div><div>{e(d["etiket"])}</div>'
    else:
        bas = f'<div class="b">{e(d["etiket"])}</div>'
    if d.get("ayet"):
        bas += f'<div class="cz-meta">{e(d["ayet"])}</div>'
    ek = _cz_isimler(d.get("esma")) + _cz_maksadlar(veri, c, d["id"], kok)
    return bas + (f"<div>{ek}</div>" if ek else "")


def _cz_olgu_satiri(d: dict) -> str:
    meta = [x for x in [d.get("ozellik"), ", ".join(d.get("esma") or []), d.get("ayet")] if x]
    return f'<li>{e(d["etiket"])}' + (
        f'<div class="cz-meta">{e(" · ".join(meta))}</div>' if meta else "") + "</li>"


def _cz_sira(veri: Veri, c: dict, cocuklar: dict, kids: list[dict], kok: str) -> list[str]:
    """Kardeş düğümleri kutulara çevirir; ardışık olgular (ve grubu yazılı düğümler) tek olgu kutusunda toplanır."""
    parcalar: list[str] = []
    i = 0
    while i < len(kids):
        d = kids[i]
        # Altında düğüm olan olgu listeye toplanmaz; kendi kutusu ve dalıyla çizilir (ör. Altıncı Söz: dünya → cevap)
        listelenir = lambda x: (x["tur"] == "olgu" or x.get("grup")) and not cocuklar.get(x["id"])  # noqa: E731
        if listelenir(d):
            anahtar = d.get("grup") or ""
            uyeler = []
            while i < len(kids) and listelenir(kids[i]) and (kids[i].get("grup") or "") == anahtar:
                uyeler.append(kids[i])
                i += 1
            olgular = [x for x in uyeler if x["tur"] == "olgu"]
            digerleri = [x for x in uyeler if x["tur"] != "olgu"]
            ad = (c.get("gruplar") or {}).get(anahtar)
            bas = f'<div class="b">{e(ad)}</div>' if ad else '<div class="kb">Olgu</div>'
            alt = "".join(f'<div class="s">{e(x["etiket"])}</div>' for x in digerleri)
            parcalar.append(f'<div class="cz-k t-olgu">{bas}<ul class="cz-liste">'
                            + "".join(_cz_olgu_satiri(x) for x in olgular) + f"</ul>{alt}</div>")
            continue
        parcalar.append(_cz_dal(veri, c, cocuklar, d, kok))
        i += 1
    return parcalar


def _cz_dal(veri: Veri, c: dict, cocuklar: dict, d: dict, kok: str, sinif: str = "") -> str:
    """Bir düğüm ve altındakiler, düğümün 'duzen'ine göre."""
    kids = cocuklar.get(d["id"], [])
    duzen = d.get("duzen")
    if duzen == "ic":
        satirlar = []
        for k in kids:
            torun = cocuklar.get(k["id"], [])
            ok = "".join(f' → {e(t["etiket"])} {_cz_isimler(t.get("esma"))}' for t in torun)
            satirlar.append(f'<li>{e(k["etiket"])}{ok} {_cz_isimler(k.get("esma"))}'
                            f'{_cz_maksadlar(veri, c, k["id"], kok)}</li>')
        ic = f'<ul class="cz-ic">{"".join(satirlar)}</ul>' if satirlar else ""
        if d.get("_panel"):   # seçmeli panelde başlık h3'te; kutuda yalnız liste (ve varsa maksat)
            ek = _cz_maksadlar(veri, c, d["id"], kok)
            return f'<div class="cz-k t-{d["tur"]} {sinif}">{ic}{("<div>" + ek + "</div>") if ek else ""}</div>'
        return f'<div class="cz-k t-{d["tur"]} {sinif}">{_cz_icerik(veri, c, d, kok)}{ic}</div>'
    kutu = f'<div class="cz-k t-{d["tur"]} {sinif}">{_cz_icerik(veri, c, d, kok)}</div>'
    if not kids:
        return kutu
    ok = '<div class="cz-ok" aria-hidden="true">↓</div>'
    bas = "" if d.get("_panel") else kutu   # seçmeli panelde kapının kutusu başlıkta; tekrar çizilmez
    if duzen == "sutunlar":
        sutunlar = "".join(f"<div>{_cz_dal(veri, c, cocuklar, k, kok)}</div>" for k in kids)
        return f'{bas}<div class="cz-sutunlar">{sutunlar}</div>'
    if duzen == "akis":
        ana = _cz_sira(veri, c, cocuklar, [k for k in kids if k.get("konum") != "alt"], kok)
        alt = "".join(f'<div class="cz-alt">{_cz_dal(veri, c, cocuklar, k, kok)}</div>' for k in kids if k.get("konum") == "alt")
        return (bas + ok if bas else "") + '<div class="cz-akis">' + '<span class="ok" aria-hidden="true">→</span>'.join(ana) + f"</div>{alt}"
    if duzen == "secmeli":
        dugmeler, paneller = [], []
        for k in kids:
            pid = f'{c["id"].replace(".", "-")}-{k["id"]}'
            dugmeler.append(f'<button type="button" aria-controls="{pid}">{e(k.get("kisa") or k["etiket"])}'
                            f'<small>{e(", ".join(k.get("esma") or []))}</small></button>')
            rozet = f'<span class="rozet">{e(k["karsilik"]["ad"])}</span>' if k.get("karsilik") else ""
            ayet = f'<span class="soluk">{e(k["ayet"])}</span>' if k.get("ayet") else ""
            paneller.append(f'<section class="cz-panel" id="{pid}"><h3>{e(k["etiket"])} '
                            f'{_cz_isimler(k.get("esma"))}{rozet}{ayet}</h3>{_cz_dal(veri, c, cocuklar, k | {"_panel": 1}, kok)}</section>')
        return (f'{kutu}<div class="cz-secmeli"><div class="cz-dugmeler">{"".join(dugmeler)}</div>'
                + "".join(paneller) + "</div>")
    if duzen == "karsilastirma":
        nz = c.get("nazarlar") or []
        orta_ad = d.get("kisa") or "Olgu"   # satır başlıklarının sütun adı (ör. Vakit, Hâl)
        if len(nz) > 2:
            # Çok nazarlı tablo (ör. Dokuzuncu Söz: her vakit yılda, ömürde, dünyanın ömründe): ilk sütun satırın
            # kendisi, sonra her nazar; dar ekranda her satır alt alta kutular olur.
            def hucre_cok(n, okunus):
                if not okunus:
                    return '<div class="cz-k bos" aria-hidden="true">–</div>'
                return (f'<div class="cz-k" data-ad="{e(n["ad"])}">{e(okunus["etiket"])}'
                        f'{("<div>" + _cz_isimler(okunus.get("esma")) + "</div>") if okunus.get("esma") else ""}</div>')
            satirlar = ['<div class="sat bas-sat"><div class="bs">' + e(orta_ad) + "</div>"
                        + "".join(f'<div class="bs">{e(n["ad"])}<div>{_cz_isimler(n.get("esma"))}</div></div>' for n in nz) + "</div>"]
            for k in kids:
                if k.get("okunuslar"):
                    oku = {o["nazar"]: o for o in k["okunuslar"]}
                    satirlar.append(f'<div class="sat"><div class="cz-k t-{k["tur"]} bas">{e(k["etiket"])}</div>'
                                    + "".join(hucre_cok(n, oku.get(n["id"])) for n in nz) + "</div>")
            diger = [k for k in kids if not k.get("okunuslar")]
            son = (ok + ok.join(_cz_sira(veri, c, cocuklar, diger, kok))) if diger else ""
            return (f'{bas}<div class="cz-karsi cok" style="--n:{len(nz)}">{"".join(satirlar)}</div>{son}')
        sol, sag = (nz + [{}, {}])[:2]
        def hucre(n, okunus):
            if not okunus:
                return f'<div class="cz-k bos" data-ad="{e(n.get("ad", ""))}">Metinde karşılığı yok</div>'
            return (f'<div class="cz-k" data-ad="{e(n.get("ad", ""))}">{e(okunus["etiket"])}'
                    f'{("<div>" + _cz_isimler(okunus.get("esma")) + "</div>") if okunus.get("esma") else ""}</div>')
        # Her satır bir .sat: geniş ekranda ızgaranın hücreleri (display:contents), dar ekranda alt alta kutular
        satirlar = [f'<div class="sat bas-sat"><div class="bs">{e(sol.get("ad", ""))}<div>{_cz_isimler(sol.get("esma"))}</div></div>'
                    f'<div class="bs">{e(orta_ad)}</div>'
                    f'<div class="bs">{e(sag.get("ad", ""))}<div>{_cz_isimler(sag.get("esma"))}</div></div></div>']
        for k in kids:
            if k.get("okunuslar"):
                oku = {o["nazar"]: o for o in k["okunuslar"]}
                satirlar.append('<div class="sat">' + hucre(sol, oku.get(sol.get("id")))
                                + f'<div class="cz-k t-{k["tur"]} orta">{e(k["etiket"])}</div>'
                                + hucre(sag, oku.get(sag.get("id"))) + "</div>")
        yan = {k["nazar"]: k for k in kids if k.get("nazar") and not k.get("okunuslar")}
        if yan:
            def yan_hucre(n):
                k = yan.get(n.get("id"))
                return (f'<div class="cz-k t-{k["tur"]}" data-ad="{e(n.get("ad", ""))}">{e(k["etiket"])}</div>'
                        if k else "<div></div>")
            satirlar.append('<div class="sat">' + yan_hucre(sol) + "<div></div>" + yan_hucre(sag) + "</div>")
        return f'{bas}<div class="cz-karsi iki">{"".join(satirlar)}</div>'
    # Varsayılan: alt alta
    return (bas + ok if bas else "") + ok.join(_cz_sira(veri, c, cocuklar, kids, kok))


CZ_JS = """<script>
document.querySelectorAll('.cz-secmeli').forEach(function (s) {
  var b = [].slice.call(s.querySelectorAll(':scope > .cz-dugmeler button')),
      p = [].slice.call(s.querySelectorAll(':scope > .cz-panel'));
  function goster(i) {
    p.forEach(function (x, j) { x.hidden = j !== i; });
    b.forEach(function (x, j) { x.classList.toggle('secili', j === i); x.setAttribute('aria-pressed', j === i ? 'true' : 'false'); });
  }
  b.forEach(function (x, i) { x.addEventListener('click', function () { goster(i); history.replaceState(null, '', '#' + p[i].id); }); });
  var h = location.hash.slice(1), i = p.findIndex(function (x) { return x.id === h; });
  goster(i < 0 ? 0 : i);
});
</script>"""


def cizge_dosyasi(c: dict) -> str:
    return c["id"].split(".", 1)[1].replace(".", "-") + ".html"


def cizge_sayfasi(veri: Veri, c: dict) -> str:
    v = c["v"]
    kok = "../"
    cocuklar: dict[str, list] = {}
    for d in v["dugumler"]:
        cocuklar.setdefault(d.get("ust"), []).append(d)
    ust_duzey = cocuklar.get(None, [])
    govde_parca = []
    for d in ust_duzey:
        sinif = "kok" if cocuklar.get(d["id"]) else ""
        govde_parca.append(_cz_dal(veri, v, cocuklar, d, kok, sinif))
    # Maksat başlıkta parantez içinde (danışman, 2026-12-20); maksadı anılmayan bölümde yazılmaz
    maksad = ", ".join(f'<a href="{kok}maksad.html#maksad.{e(m["maksad"])}" title="{e(m["ifade"])}">'
                       f'{e(veri.ad("maksad." + m["maksad"]))}</a>' for m in v.get("maksad") or [])
    maksad = f' <span class="cz-maksad">({maksad})</span>' if maksad else ""
    kapsam = f'<p class="soluk">{e(v["kapsam"])}</p>' if v.get("kapsam") else ""
    lejant = ('<p class="lejant"><span><i style="background:#fbf8f1;border:1px solid var(--cizgi)"></i>Hakikat</span>'
              '<span><i style="background:#f5f0fd;border:1px solid #ddd0f6"></i>Temsil</span>'
              '<span><i style="background:#fff5e3;border:1px solid #f0d6a4"></i>Olgu</span>'
              '<span><i style="background:#f7e8ee"></i>Esmâ</span></p>')
    govde = f"""<h1>{e(v["ad"]["tr"])}{maksad}</h1>
{kapsam}{lejant}
<div class="cz">{'<div class="cz-ok" aria-hidden="true">↓</div>'.join(govde_parca)}</div>"""
    return sayfa(veri, "manevi/" + cizge_dosyasi(c), v["ad"]["tr"], govde, son_ek=CZ_JS, kok=kok, menu="manevi.html",
                 kaynak_satiri=False)


def cizge_listesi(veri: Veri) -> str:
    """Manevi'nin Risale-i Nur bölümü (K-073): eser başlıkları altında, Külliyat sırasıyla çizgeler; her biri
    çizge sayfasına gider. Kart süzgeci ve araması için 'article.kart' biçiminde."""
    eserler: dict[str, list] = {}
    for c in veri.cizgeler:
        eserler.setdefault(c["bolum"].split("/")[0], []).append(c)
    parca = []
    for eser, liste in eserler.items():
        kutular = []
        for c in liste:
            v = c["v"]
            kok = next((d for d in v["dugumler"] if not d.get("ust") and d["tur"] != "not"), None)
            say = Counter(d["tur"] for d in v["dugumler"])
            maksad = "".join(f'<span class="rozet">{e(veri.ad("maksad." + m["maksad"]))}</span>' for m in v.get("maksad") or [])
            ara = " ".join([v["ad"]["tr"], kok["etiket"] if kok else ""] + [d["etiket"] for d in v["dugumler"]]).lower()
            kutular.append(
                f'<article class="kart t-risale" id="{e(c["id"])}" data-tur="risale" data-ara="{e(ara)}">'
                f'<h3><a href="manevi/{e(cizge_dosyasi(c))}">{e(v["ad"]["tr"])}</a></h3>'
                f'<div class="kunye"><span class="rozet">çizge</span><span class="rozet">{e(DURUM_ADI.get(v["durum"], v["durum"]))}</span>{maksad}</div>'
                + (f'<p class="oz">{e(kok["etiket"])}</p>' if kok else "")
                + f'<p class="soluk">{say["temsil"]} temsil · {say["olgu"]} olgu · {len(v["dugumler"])} düğüm · '
                f'<a href="manevi/{e(cizge_dosyasi(c))}">çizgeyi aç</a></p></article>')
        parca.append(f'<h3 class="grup">{e(ortak.ESER_ADI.get(eser, eser))} ({len(liste)})</h3>' + "".join(kutular))
    return "".join(parca)


def main() -> int:
    ortak.utf8_cikti()
    ap = argparse.ArgumentParser(description="Web sitesini üretir (ciktilar/*.html).")
    ap.add_argument("--vt", type=Path, default=ortak.KOK / "ciktilar" / "nizam.db")
    ap.add_argument("--cikti", type=Path, default=None, help="Varsayılan: veritabanının klasörü")
    args = ap.parse_args()
    if not args.vt.exists():
        print(f"✗ {args.vt} yok; önce: python araclar/vt_derle.py")
        return 1
    dizin = args.cikti or args.vt.parent
    dizin.mkdir(parents=True, exist_ok=True)
    veri = Veri(args.vt)
    (dizin / "site.css").write_text(CSS.strip() + "\n", encoding="utf-8")
    for ad, uret in (("index.html", ana_sayfa), ("esma.html", esma_sayfasi), ("maksad.html", maksad_sayfasi), ("manevi.html", katalog),
                     ("olgular.html", olgular_sayfasi), ("harita.html", harita),
                     ("veritabani.html", veritabani), ("durum.html", durum)):
        (dizin / ad).write_text(uret(veri), encoding="utf-8")
    (dizin / "adaylar.html").write_text(adaylar(veri, dizin), encoding="utf-8")
    # Çizgeler (K-072, K-073): her çizge için bir sayfa; Manevi'deki Risale-i Nur bölümünden açılır
    (dizin / "manevi").mkdir(exist_ok=True)
    for c in veri.cizgeler:
        (dizin / "manevi" / cizge_dosyasi(c)).write_text(cizge_sayfasi(veri, c), encoding="utf-8")
    # Maddi: dizin + her yasa için sayfa; canlı görseller
    (dizin / "maddi").mkdir(exist_ok=True)
    (dizin / "maddi" / "index.html").write_text(bilim_dizini(veri), encoding="utf-8")
    yasalar = sorted(veri.kartlar("yasa"), key=lambda d: (d["ad_tr"] or "").casefold())
    for i, d in enumerate(yasalar):
        (dizin / "maddi" / bilim_dosyasi(d)).write_text(
            bilim_sayfasi(veri, d, yasalar[i - 1] if i else None, yasalar[i + 1] if i + 1 < len(yasalar) else None),
            encoding="utf-8")
    (dizin / "canli").mkdir(exist_ok=True)
    for js in ortak.CANLI_DIZINI.glob("*.js"):
        (dizin / "canli" / js.name).write_bytes(js.read_bytes())
    canli = sum(1 for d in yasalar if canli_var(d))
    print(f"✓ Site → {dizin}: index, esma, maksad, manevi (+ manevi/: {len(veri.cizgeler)} çizge), olgular, maddi/ ({len(yasalar)} yasa, {canli} canlı görsel), harita, adaylar, durum, veritabani")
    return 0


if __name__ == "__main__":
    sys.exit(main())
