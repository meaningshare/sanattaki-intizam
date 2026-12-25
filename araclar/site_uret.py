#!/usr/bin/env python3
"""Web sitesini üretir (K-028): ciktilar/ altında

    index.html        ana sayfa: Kur'an ve Esmâ → Risale-i Nur → Bilim
    manevi.html       Sözler'in çizgeleri; solda çizgelerin bağlandığı ayetler, isimler ve maksatlar (K-076)
    manevi/           her çizge için bir sayfa: solda ayet ve isimleri, ortada çizge (K-072, K-073, K-076)
    olgular.html      çizgelerin vurguladığı maddi olgular: bilime açılan taraf (K-049)
    maddi/            her bilimsel yasa için ayrı sayfa (canlı görsel, denklem, çalışma prensibi...) ve
                      solda alanlara göre ağaç; görseller gorseller/canli/<kart>.js → canli/ (K-030)
    harita.html       ilişki haritası: ayet ve isim → Söz → olgu → yasa, sütunlar hâlinde
    adaylar.html      yasalar arası keşif adayları (+ adaylar.csv)
    durum.html        ilerleme ve açık işler (K-037)
    veritabani.html   veritabanı: indirme, tablolar, örnek sorgular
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
SAYFALAR = [("index.html", "Ana sayfa"), ("manevi.html", "Manevi"), ("olgular.html", "Olgular"), ("maddi/index.html", "Maddi"),
            ("harita.html", "İlişki haritası"), ("durum.html", "Durum"), ("veritabani.html", "Veritabanı")]
DURUM_ADI = {"taslak": "taslak", "incelemede": "incelemede", "onayli": "onaylı"}
ADAY_DURUM = {"bekliyor": "İnceleme bekliyor", "kabul": "Kabul edildi (bağlantı oldu)",
              "bagli": "Kartlar zaten bağlı", "reddedildi": "Reddedildi", "ertelendi": "Ertelendi"}
KURAN_ADI = {"kaynak_metin": "kaynak metin", "ekip_yorumu": "ekip yorumu"}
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
        # Çizgeler (K-072, K-073): Risale-i Nur'un bölümleri; kimlik sırası Külliyat sırasıdır (01, 01-makam-02, 02 …)
        self.cizgeler = [dict(r) | {"v": json.loads(r["veri"])} for r in q("SELECT * FROM cizge ORDER BY id")]
        self.isim_tablosu = ortak.isim_tablosu({d["id"].split(".", 1)[1]: d["v"] | {"ad": d["ad_tr"]} for d in self.esmalar()})
        self.cizge_ayet = [dict(r) for r in q("SELECT * FROM cizge_ayet ORDER BY rowid")]   # sol taraf (K-076)
        self.cizge_olgu = [dict(r) for r in q("SELECT * FROM cizge_olgu ORDER BY rowid")]
        self.cizge_esma = [dict(r) for r in q("SELECT * FROM cizge_esma ORDER BY rowid")]
        self.cizge_maksad = [dict(r) for r in q("SELECT * FROM cizge_maksad ORDER BY rowid")]
        self.aday = [dict(r) | {"kanit_v": json.loads(r["kanit"] or "{}"), "turler_v": json.loads(r["olasi_turler"] or "[]")}
                     for r in q("SELECT * FROM aday ORDER BY durum != 'bekliyor', skor DESC, kimlik")]
        self.basari = [dict(r) for r in q("SELECT * FROM yontem_basarisi ORDER BY yontem")]
        self.tablolar = [(r["name"], db.execute(f'SELECT COUNT(*) FROM "{r["name"]}"').fetchone()[0])
                         for r in q("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE '%_ara%' "
                                    "AND name NOT LIKE 'sqlite_%' ORDER BY name")]
        self.gorunumler = [r["name"] for r in q("SELECT name FROM sqlite_master WHERE type = 'view' ORDER BY name")]
        self.boyut = yol.stat().st_size
        db.close()

    def kartlar(self, tur: str | None = None) -> list[dict]:
        return [d for d in self.dugum.values() if d["tur"] == "yasa" and tur in (None, "yasa")]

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
    """Yasa kartının sitedeki sayfası: maddi/<ad>.html."""
    return f"{kok}maddi/{bilim_dosyasi(veri.dugum[kid])}"


def cizge_dugum_adresi(veri: "Veri", cizge_id: str, dugum_id: str, kok: str = "") -> str:
    """Çizge sayfası; düğüm seçmeli bir kapının içindeyse o kapının paneline (ör. Onuncu Söz'ün kapıları)."""
    c = next(x for x in veri.cizgeler if x["id"] == cizge_id)
    dugumler = {d["id"]: d for d in c["v"]["dugumler"]}
    x = dugumler.get(dugum_id)
    while x:
        ust = dugumler.get(x.get("ust"))
        if ust and ust.get("duzen") == "secmeli":
            return f'{kok}manevi/{cizge_dosyasi(c)}#{cizge_id.replace(".", "-")}-{x["id"]}'
        x = ust
    return f"{kok}manevi/{cizge_dosyasi(c)}"


# --- Ayet ve isimler: çizgenin sol tarafı (K-076) ------------------------------------------
# Her bağın kısa bir anahtarı vardır: ayet 'a2-255-255', isim 'e-kadir', maksat 'm-tevhid'. Çizgede ismin ve ayetin
# yazıldığı yer bu anahtarı 'data-b' ile taşır; soldaki düğme aynı anahtarla o yerleri gösterir. Adres: #b=<anahtar>.

def ayet_anahtari(sure: int, ilk: int, son: int) -> str:
    return f"a{sure}-{ilk}-{son}"


def ayet_adresi(sure: int, ilk: int, son: int) -> str:
    """Ayetin metni ve meali sitede tutulmaz; quran.com'da açılır."""
    return f"https://quran.com/tr/{sure}/{ilk}" + (f"-{son}" if son != ilk else "")


def olgu_isimleri(veri: "Veri") -> dict[tuple[str, str], list[str]]:
    """Olgu taşıyan her çizge düğümünün isimleri: düğümde yazılı olanlar; yoksa bağlı olduğu en yakın üst düğümünkiler
    (ör. Onuncu Söz'de isim kapıda, olgular kapının altındadır). Çizgenin kökü bütün bölüme ait olduğu için sayılmaz."""
    kendi = defaultdict(list)
    for x in veri.cizge_esma:
        if x["esma"] not in kendi[(x["cizge"], x["dugum"])]:
            kendi[(x["cizge"], x["dugum"])].append(x["esma"])
    ust = {(c["id"], d["id"]): d.get("ust") for c in veri.cizgeler for d in c["v"]["dugumler"]}
    sonuc = {}
    for cizge, dugum in {(x["cizge"], x["dugum"]) for x in veri.cizge_olgu}:
        d = dugum
        while d and not (kendi.get((cizge, d)) and (d == dugum or ust[(cizge, d)])):
            d = ust[(cizge, d)]
        sonuc[(cizge, dugum)] = kendi[(cizge, d)] if d else []
    return sonuc


def ayet_dugmesi(ad: str, yer: tuple[int, int, int], metin: str | None = None) -> str:
    return (f'<button type="button" class="ayet" data-b="{ayet_anahtari(*yer)}" data-ad="{e(ad)}" '
            f'data-oku="{ayet_adresi(*yer)}">{e(metin or ad)}</button>')


def isim_dugmesi(ad: str, kid: str, sayi: int) -> str:
    return (f'<button type="button" class="isim" data-b="e-{kid}" data-ad="{e(ad)}">{e(ad)}'
            + (f" <small>{sayi}</small>" if sayi > 1 else "") + "</button>")


def kart_baglantisi(veri: "Veri", kid: str, metin: str, kok: str = "") -> str:
    """Kartın bağlantısı (metin hazır HTML)."""
    return f'<a href="{e(kart_adresi(veri, kid, kok))}">{metin}</a>'


def bilim_dosyasi(d: dict) -> str:
    return Path(d["dosya"]).stem + ".html"


KAYNAK_SATIRI = """<footer>Risale-i Nur: e-Risale · Ayetler: quran.com ·
<b>Çizgeler ve kartlar taslaktır; hakem incelemesinden geçmemiştir.</b></footer>"""


def sayfa(veri: Veri, dosya: str, baslik: str, govde: str, bas_ek: str = "", son_ek: str = "", kok: str = "",
          menu: str | None = None, kaynak_satiri: bool = True, genis: bool = False) -> str:
    """'menu': menüde seçili görünecek sayfa (ör. çizge sayfaları için manevi.html); yazılmazsa 'dosya'.
    'kaynak_satiri': alttaki kaynak satırı; çizge sayfalarında yok (danışman, 2026-12-20). 'genis': sol sütunlu
    sayfalarda gövde ekranın daha çoğunu kullanır."""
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
<main{' class="genis"' if genis else ""}>{govde}</main>
{KAYNAK_SATIRI if kaynak_satiri else ""}
{son_ek}</body></html>
"""


CSS = """
:root { --zemin:#fbf8f1; --kagit:#fffdf8; --cizgi:#e5dcc8; --metin:#25221c; --soluk:#6b7280; --vurgu:#6b5d3f;
  --ayet:#24804f; --risale:#6d28d9; --yasa:#2563c9; --kavram:#8a8a8a; --olgu:#c27803; --esma:#9b1c47; --maksad:#1e3a5f; }
* { box-sizing: border-box; }
body { margin:0; background:var(--zemin); color:var(--metin); font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif; }
a { color:#1f5fbf; } a:hover { text-decoration:underline; }
header.ust { position:sticky; top:0; z-index:10; display:flex; flex-wrap:wrap; gap:.4rem 1.2rem; align-items:center;
  padding:.6rem 1.4rem; background:#f4eddc; border-bottom:1px solid var(--cizgi); }
header.ust nav { display:flex; flex-wrap:wrap; gap:.2rem .9rem; }
header.ust nav a { color:#3b3428; text-decoration:none; padding:.15rem 0; border-bottom:2px solid transparent; }
header.ust nav a.aktif { border-color:var(--vurgu); font-weight:600; }
header.ust nav a.dis { color:var(--soluk); }
main { max-width:1180px; margin:0 auto; padding:1.4rem 1.2rem 3rem; } main.genis { max-width:1480px; }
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
.kopru { display:grid; grid-template-columns:minmax(0,1fr) auto minmax(0,1.1fr) auto minmax(0,.75fr); gap:.5rem;
  align-items:stretch; margin:1.2rem 0 1.4rem; }
.kanat { border:1px solid var(--cizgi); border-top:4px solid; border-radius:10px; padding:.7rem .9rem .5rem; background:#fffdf8; }
.kanat h2 { margin:0 0 .2rem; font-size:1rem; letter-spacing:.04em; }
.kanat p { margin:.2rem 0 0; color:#4a4438; font-size:.9rem; }
.kanat .sayilar { margin:.5rem 0; grid-template-columns:repeat(auto-fill,minmax(110px,1fr)); }
.k-kuran { border-top-color:var(--ayet); } .k-kuran h2 { color:var(--ayet); }
.k-risale { border-top-color:var(--risale); background:#faf7ff; } .k-risale h2 { color:var(--risale); }
.k-maddi { border-top-color:var(--yasa); } .k-maddi h2 { color:var(--yasa); }
.kopru .ok { align-self:center; font-size:1.8rem; color:var(--soluk); }
@media (max-width: 820px) { .kopru { grid-template-columns:minmax(0,1fr); } .kopru .ok { justify-self:center; transform:rotate(90deg); line-height:1; } }
/* Sol taraf (K-076): çizgenin bağlandığı ayetler ve isimler; ortada çizge ya da çizge listesi */
.sollu { display:grid; grid-template-columns:240px minmax(0,1fr); gap:1.6rem; align-items:start; }
.sol { position:sticky; top:60px; max-height:calc(100vh - 76px); display:flex; flex-direction:column; border-right:1px solid var(--cizgi); font-size:.9rem; }
.sol > div { overflow:auto; flex:0 1 auto; padding-right:.4rem; } .sol > div:not(.az) { min-height:5rem; } .sol > div.az { flex-shrink:0; }
.sol h2 { margin:.8rem 0 .3rem; font-size:.95rem; color:var(--ayet); } .sol h2:first-child { margin-top:0; }
.sol h2.es { color:var(--esma); } .sol h2.mk { color:var(--maksad); }
.sol h2 span { color:var(--soluk); font-weight:400; font-size:.82rem; }
.sol p { margin:.2rem 0; color:var(--soluk); }
.sol button { font:inherit; cursor:pointer; border:1px solid transparent; border-radius:6px; background:none; color:#2b261d; padding:.08rem .35rem; }
.sol button:hover { background:#f4eddc; } .sol button small { color:var(--soluk); }
.sol button:focus-visible, .cz-satir a:focus-visible, .hr-o:focus-visible { outline:2px solid var(--vurgu); outline-offset:1px; }
.sol .ayet { margin-right:.2rem; } .sol .sure { margin:.1rem 0; line-height:1.6; } .sol .sure b { font-weight:600; color:#3b3428; }
.sol .sure .ayet { margin:0; padding:.02rem .28rem; color:var(--ayet); }
.sol .isim { margin:.1rem .15rem .1rem 0; padding:.05rem .5rem; border-radius:999px; background:#f7e8ee; color:var(--esma); }
.sol .isim:hover { background:#efd5df; } .sol .isim small { color:var(--esma); opacity:.7; }
.sol .maksad { margin:.1rem .15rem .1rem 0; }
.sol button.secili, .sol .sure button.secili, .sol button.secili small { background:var(--ayet); color:#fff; opacity:1; }
.sol button.isim.secili, .sol button.isim.secili small { background:var(--esma); } .sol button.maksad.secili { background:var(--maksad); color:#fff; }
button.maksad, a.maksad { display:inline-block; color:var(--maksad); border:1px solid #b8c6d8; background:#f4f7fb; border-radius:999px;
  padding:0 .55rem; margin:0 .25rem .2rem 0; font-size:.85rem; text-decoration:none; }
.secim { display:flex; flex-wrap:wrap; gap:.6rem; align-items:center; margin:0 0 .8rem; padding:.45rem .8rem; background:#fff; border:1px solid var(--cizgi); border-radius:8px; font-size:.92rem; }
.secim[hidden], .secim a[hidden] { display:none; } .secim button { font:inherit; font-size:.86rem; cursor:pointer; border:1px solid var(--cizgi); border-radius:999px; background:#fff; padding:.1rem .7rem; }
.cz-satir { border-bottom:1px solid var(--cizgi); padding:.6rem .1rem; } .cz-satir[hidden] { display:none; }
.cz-satir h3 { margin:0; font-size:1.05rem; } .cz-satir h3 a { color:#2b261d; text-decoration:none; } .cz-satir h3 a:hover { text-decoration:underline; }
.cz-satir h3 span { font-weight:400; color:var(--soluk); font-size:.85rem; } .cz-satir p { margin:.1rem 0 0; color:#4a4438; font-size:.93rem; display:-webkit-box; -webkit-box-orient:vertical; -webkit-line-clamp:2; overflow:hidden; }
@media (max-width: 900px) { .sollu { grid-template-columns:minmax(0,1fr); gap:1rem; }
  .sol { position:static; max-height:46vh; border-right:none; border:1px solid var(--cizgi); border-radius:8px; padding:.6rem .8rem; background:var(--kagit); } }
/* İlişki haritası: sütunlar; seçilenin bağları çizgiyle */
.hr-kap { overflow-x:auto; } .hr { position:relative; min-width:980px; background:var(--kagit); border:1px solid var(--cizgi); border-radius:10px; }
.hr svg { position:absolute; inset:0; width:100%; height:100%; pointer-events:none; }
.hr-bas { position:absolute; top:.6rem; font-weight:600; font-size:.9rem; color:var(--soluk); }
.hr-o { position:absolute; transform:translateY(-50%); max-width:21%; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; font:inherit; font-size:.78rem; line-height:1.15;
  border:none; background:none; padding:0 .25rem; cursor:pointer; color:#2b261d; border-radius:4px; }
.hr-o.a { color:var(--ayet); } .hr-o.e { color:var(--esma); } .hr-o.c { font-weight:600; } .hr-o.o { color:#8a5a00; } .hr-o.y { color:var(--yasa); }
.hr-o:hover { background:#f4eddc; } .hr.odak .hr-o { font-size:.9rem; } .hr-o.secili { background:var(--vurgu); color:#fff; }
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
.isimler a { color:var(--esma); }
.kart h3 { margin:0 0 .2rem; font-size:1.15rem; } .kart .kunye { color:var(--soluk); font-size:.85rem; margin-bottom:.5rem; }
.rozet { display:inline-block; font-size:.75rem; padding:.05rem .5rem; border-radius:999px; background:#efe7d4; color:#5b4f36; margin-right:.3rem; }
.oz { color:#3d382e; } .soluk { color:var(--soluk); font-size:.88rem; }
.etiketler span { display:inline-block; font-size:.78rem; padding:.05rem .45rem; margin:.15rem .2rem 0 0; border:1px solid var(--cizgi); border-radius:4px; color:#5b5345; }
table { border-collapse:collapse; width:100%; margin:.6rem 0 1.4rem; font-size:.9rem; background:var(--kagit); }
th,td { border-bottom:1px solid var(--cizgi); padding:.4rem .55rem; text-align:left; vertical-align:top; }
th { background:#f4eddc; } code { font-size:.82rem; word-break:break-all; }
pre { background:#2b2a27; color:#f1ede4; padding:.8rem 1rem; border-radius:6px; overflow:auto; font-size:.85rem; }
.uyari { background:#fff7e0; border-left:4px solid #d9a400; padding:.6rem 1rem; border-radius:4px; }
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
.cz [data-b].bagli { background:var(--esma); color:#fff; } .cz .cz-ay.bagli { background:var(--ayet); border-radius:4px; padding:0 .3rem; }
.cz .halka { box-shadow:0 0 0 3px #d9b35c; } .cz-dugmeler button.bagli { box-shadow:0 0 0 2px #d9b35c; }
.cz-ay { color:var(--ayet); font-size:.82rem; }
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


# --- Yasa kartlarının bağlantıları ---------------------------------------------------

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


# --- Manevi: solda ayetler, isimler ve maksatlar; ortada Sözler'in çizgeleri (K-073, K-076) -------

BAG_JS = """<script>
/* Soldaki düğmeler (K-076): seçilen bağın (data-b) yerlerini gösterir; adres #b=<anahtar>, ikinci tıklama kaldırır. */
(function () {
  var sol = document.querySelector('.sol'), secim = document.querySelector('.secim'), secili = null;
  if (!sol) return;
  function sec(k, ilk) {
    secili = k;
    sol.querySelectorAll('button').forEach(function (b) {
      var bu = b.dataset.b === k; b.classList.toggle('secili', bu); b.setAttribute('aria-pressed', bu ? 'true' : 'false');
      if (bu && ilk && b.scrollIntoView) b.scrollIntoView({ block: 'nearest' }); });
    var n = window.bagGoster(k);
    var d = k && sol.querySelector('button.secili');
    secim.hidden = !d; if (!d) return;
    secim.querySelector('span').textContent = d.dataset.ad + ': ' + window.bagYazi(n);
    var oku = secim.querySelector('a'); oku.hidden = !d.dataset.oku; if (d.dataset.oku) oku.href = d.dataset.oku;
  }
  function tikla(k) { k = secili === k ? null : k;
    history.replaceState(null, '', k ? '#b=' + k : location.pathname + location.search); sec(k); }
  sol.addEventListener('click', function (o) { var b = o.target.closest('button'); if (b) tikla(b.dataset.b); });
  secim.querySelector('button').addEventListener('click', function () { tikla(secili); });
  function adres() { var m = /^#b=(.+)$/.exec(location.hash); if (m && m[1] !== secili) sec(m[1], true); }
  window.addEventListener('hashchange', adres); adres();
})();
</script>"""


def ayet_adi(ad: str) -> str:
    """'Rûm 17-18' → '17-18'."""
    return ad.rsplit(" ", 1)[1]


def manevi_sayfasi(veri: Veri) -> str:
    """Sözler'in çizgeleri listesi; soldaki ayet, isim ya da maksat seçilince ona bağlı çizgeler kalır."""
    ayet_cizge, isim_cizge, maksad_cizge, baglar = defaultdict(set), defaultdict(set), defaultdict(set), defaultdict(set)
    for x in veri.cizge_ayet:
        ayet_cizge[(x["sure"], x["ilk"], x["son"], x["ad"])].add(x["cizge"])
        baglar[x["cizge"]].add(ayet_anahtari(x["sure"], x["ilk"], x["son"]))
    for x in veri.cizge_esma:
        isim_cizge[x["esma"]].add(x["cizge"])
        baglar[x["cizge"]].add("e-" + x["esma"].split(".", 1)[1])
    for x in veri.cizge_maksad:
        maksad_cizge[x["maksad"]].add(x["cizge"])
        baglar[x["cizge"]].add("m-" + x["maksad"].split(".", 1)[1])
    sureler: dict[int, list] = defaultdict(list)
    for sure, ilk, son, ad in sorted(ayet_cizge):
        sureler[sure].append(ayet_dugmesi(ad, (sure, ilk, son), ayet_adi(ad)))
    ayet_html = "".join(f'<div class="sure"><b>{e(ortak.SURELER[s - 1])}</b> {" ".join(liste)}</div>' for s, liste in sureler.items())
    isim_html = "".join(isim_dugmesi(veri.ad(i), i.split(".", 1)[1], len(nerede)) for i, nerede in sorted(
        isim_cizge.items(), key=lambda t: (-len(t[1]), veri.ad(t[0]).casefold())))
    maksad_html = "".join(
        f'<button type="button" class="maksad" data-b="m-{e(m["id"].split(".", 1)[1])}" data-ad="{e(m["ad_tr"])}">{e(m["ad_tr"])} '
        f'<small>{len(maksad_cizge[m["id"]])}</small></button>' for m in veri.maksadlar() if maksad_cizge[m["id"]])
    satirlar = []
    for c in veri.cizgeler:
        v = c["v"]
        kok = next((d for d in v["dugumler"] if not d.get("ust") and d["tur"] != "not"), None)
        maksad = ", ".join(e(veri.ad("maksad." + m)) for m in dict.fromkeys(m["maksad"] for m in v.get("maksad") or []))
        ara = " ".join([v["ad"]["tr"]] + [d["etiket"] for d in v["dugumler"]]).lower()
        satirlar.append(
            f'<article class="cz-satir" id="{e(c["id"])}" data-b="{e(" ".join(sorted(baglar[c["id"]])))}" data-ara="{e(ara)}">'
            f'<h3><a href="manevi/{e(cizge_dosyasi(c))}">{e(v["ad"]["tr"])}</a>' + (f" <span>({maksad})</span>" if maksad else "")
            + "</h3>" + (f'<p>{e(kok["etiket"])}</p>' if kok else "") + "</article>")
    govde = f"""<div class="sollu">
<aside class="sol" aria-label="Çizgelerin bağlandığı ayetler ve isimler">
<h2>Ayetler <span>{len(ayet_cizge)}</span></h2><div>{ayet_html}</div>
<h2 class="es">Esmâ <span>{len(isim_cizge)}</span></h2><div>{isim_html}</div>
<h2 class="mk">Maksatlar</h2><div class="az">{maksad_html}</div></aside>
<div><div class="suzgec"><input id="ara" type="search" placeholder="Sözler'de ara…" aria-label="Sözler'de ara"></div>
<div class="secim" hidden><span></span><a target="_blank" rel="noopener">Ayeti oku ↗</a><button type="button">Seçimi kaldır</button></div>
<section><h2>Risale-i Nur: Sözler ({len(veri.cizgeler)})</h2>{"".join(satirlar)}</section></div></div>"""
    betik = """<script>
(function () {
  var satirlar = [].slice.call(document.querySelectorAll('.cz-satir')), ara = document.getElementById('ara'), bag = null;
  function suz() {
    var q = ara.value.toLowerCase().trim(), n = 0;
    satirlar.forEach(function (s) {
      var g = (!bag || s.dataset.b.split(' ').indexOf(bag) >= 0) && (!q || s.dataset.ara.indexOf(q) >= 0);
      s.hidden = !g; if (g) n++;
      var a = s.querySelector('a'); a.href = a.getAttribute('href').split('#')[0] + (bag ? '#b=' + bag : ''); });
    return n;
  }
  window.bagGoster = function (k) { bag = k; return suz(); };
  window.bagYazi = function (n) { return n + ' çizgede. Açılan çizgede geçtiği yerler işaretli gelir.'; };
  ara.addEventListener('input', suz);
})();
</script>"""
    return sayfa(veri, "manevi.html", "Manevi", govde, son_ek=betik + BAG_JS, genis=True)


# --- İlişki haritası: ayet ve isim → Söz → olgu → yasa ---------------------------------------

HARITA_JS = """<script>
/* Sütunlu harita. V: ogeler (tür, ad, adres) ve yerler ([çizge, ayetler, isimler, olgular]: bir çizge düğümünün andıkları).
   Seçim yokken bütün bağlar silik çizilir (ayetler sure sure toplanır); bir öğe seçilince yalnız onun geçtiği
   düğümlerin öğeleri kalır. */
(function () {
  var V = JSON.parse(document.getElementById('hr-veri').textContent), kap = document.querySelector('.hr'),
      svg = kap.querySelector('svg'), bilgi = document.getElementById('hr-bilgi'), secili = null, NS = 'http://www.w3.org/2000/svg';
  var X = { s: 1, a: 1, e: 1, c: 30, o: 53, y: 78 }, RENK = { a: '#24804f', s: '#24804f', e: '#9b1c47', o: '#c27803', y: '#2563c9' };
  function uygun(y) {
    if (!secili) return true;
    var t = secili[0], n = +secili.slice(1);
    return t === 'c' ? y[0] === n : t === 's' ? y[1].some(function (a) { return V.a[a][2] === n; }) :
      y[t === 'a' ? 1 : t === 'e' ? 2 : 3].indexOf(n) >= 0;
  }
  function ciz() {
    var bag = {}, gor = {}, odak = !!secili;
    function ekle(x, y) { bag[x + ' ' + y] = [x, y]; gor[x] = gor[y] = 1; }
    if (secili) gor[secili] = 1;
    V.yer.forEach(function (y) {
      if (!uygun(y)) return;
      var c = 'c' + y[0]; gor[c] = 1;
      y[1].forEach(function (a) { ekle(odak ? 'a' + a : 's' + V.a[a][2], c); });
      y[2].forEach(function (i) { ekle('e' + i, c); });
      y[3].forEach(function (o) { ekle(c, 'o' + o); });
    });
    V.yy.forEach(function (k) { if (!secili || secili === 'o' + k[0] || secili === 'y' + k[1] || gor['o' + k[0]]) ekle('o' + k[0], 'y' + k[1]); });
    if (!odak) V.y.forEach(function (_, i) { gor['y' + i] = 1; });
    var sutun = { sol: [], c: [], o: [], y: [] };
    ['s', 'a', 'e', 'c', 'o', 'y'].forEach(function (t) {
      V[t].forEach(function (_, i) { if (gor[t + i]) (sutun[t] || sutun.sol).push(t + i); }); });
    var satir = odak ? 21 : 15, en = Math.max.apply(0, Object.keys(sutun).map(function (k) { return sutun[k].length; }));
    var boy = Math.max(en * satir, odak ? 220 : 400), yer = {};
    kap.style.height = boy + 70 + 'px'; kap.classList.toggle('odak', odak);
    kap.querySelectorAll('.hr-o').forEach(function (x) { x.remove(); });
    Object.keys(sutun).forEach(function (k) {
      var l = sutun[k], ara = odak ? Math.min(boy / l.length, 34) : boy / l.length, bas = odak ? (boy - ara * l.length) / 2 : 0;
      l.forEach(function (id, i) {
        var t = id[0], v = V[t][+id.slice(1)], b = document.createElement('button');
        b.type = 'button'; b.className = 'hr-o ' + (t === 's' ? 'a' : t) + (id === secili ? ' secili' : ''); b.textContent = v[0]; b.title = v[0];
        b.style.left = X[t] + '%'; b.style.top = 45 + bas + ara * (i + .5) + 'px'; b.dataset.id = id; kap.appendChild(b); yer[id] = b; });
    });
    while (svg.firstChild) svg.removeChild(svg.firstChild);
    var parca = document.createDocumentFragment(), k0 = kap.getBoundingClientRect();
    Object.keys(bag).forEach(function (k) {
      var p = yer[bag[k][0]], q = yer[bag[k][1]]; if (!p || !q) return;
      var r = p.getBoundingClientRect(), s = q.getBoundingClientRect(), x1 = r.right - k0.left, x2 = s.left - k0.left,
          y1 = r.top - k0.top + r.height / 2, y2 = s.top - k0.top + s.height / 2, m = (x1 + x2) / 2, l = document.createElementNS(NS, 'path');
      var t = bag[k][0][0] === 'c' ? 'o' : bag[k][0][0] === 'o' ? 'y' : bag[k][0][0];
      l.setAttribute('d', 'M' + x1 + ' ' + y1 + 'C' + m + ' ' + y1 + ' ' + m + ' ' + y2 + ' ' + x2 + ' ' + y2);
      l.setAttribute('fill', 'none'); l.setAttribute('stroke', RENK[t]); l.setAttribute('stroke-width', odak ? 1.3 : .7);
      l.setAttribute('stroke-opacity', odak ? .55 : .13); parca.appendChild(l); });
    svg.appendChild(parca);
    if (!secili) { bilgi.textContent = 'Bir Söz, isim, sure ya da olgu seçin: yalnız ona bağlı olanlar kalır.'; return; }
    var v = V[secili[0]][+secili.slice(1)]; bilgi.textContent = '';
    var kalin = document.createElement('b'); kalin.textContent = v[0]; bilgi.appendChild(kalin);
    if (v[1]) { var a = document.createElement('a'); a.href = v[1]; a.textContent = 'sayfasını aç'; bilgi.append(' · ', a); }
    var t = document.createElement('button'); t.type = 'button'; t.textContent = 'Bütün harita'; t.addEventListener('click', function () { sec(null); }); bilgi.append(' ', t);
  }
  function sec(k) { secili = k; ciz(); kap.parentElement.scrollIntoView({ block: 'nearest' }); }
  kap.addEventListener('click', function (o) { var b = o.target.closest('.hr-o'); if (b) sec(b.dataset.id === secili ? null : b.dataset.id); });
  var g = window.innerWidth; window.addEventListener('resize', function () { if (window.innerWidth !== g) { g = window.innerWidth; ciz(); } });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(ciz); else ciz();
})();
</script>"""


def harita(veri: Veri) -> str:
    """Sütunlar: ayetler (sureyle) ve isimler, Sözler'in çizgeleri, olgular, yasalar. Bağın birimi çizgenin
    düğümüdür: aynı düğümün andığı ayet, isim ve olgu birlikte seçilir."""
    ayetler = sorted({(x["sure"], x["ilk"], x["son"], x["ad"]) for x in veri.cizge_ayet})
    ayet_no = {a[3]: i for i, a in enumerate(ayetler)}
    sureler = sorted({a[0] for a in ayetler})
    isimler = sorted({x["esma"] for x in veri.cizge_esma}, key=lambda i: (-len({x["cizge"] for x in veri.cizge_esma if x["esma"] == i}),
                                                                         veri.ad(i).casefold()))
    isim_no = {x: i for i, x in enumerate(isimler)}
    olgular = [d["id"] for d in veri.olgular() if any(x["olgu"] == d["id"] for x in veri.cizge_olgu)]
    olgu_no = {x: i for i, x in enumerate(olgular)}
    yasalar = sorted(veri.kartlar(), key=lambda d: (d["ad_tr"] or "").casefold())
    yasa_no = {d["id"]: i for i, d in enumerate(yasalar)}
    cizge_no = {c["id"]: i for i, c in enumerate(veri.cizgeler)}
    yer: dict[tuple, list] = {}
    for tablo, sira, no in ((veri.cizge_ayet, 1, lambda x: ayet_no[x["ad"]]), (veri.cizge_esma, 2, lambda x: isim_no[x["esma"]]),
                            (veri.cizge_olgu, 3, lambda x: olgu_no[x["olgu"]])):
        for x in tablo:
            y = yer.setdefault((x["cizge"], x["dugum"]), [cizge_no[x["cizge"]], [], [], []])
            if no(x) not in y[sira]:
                y[sira].append(no(x))
    for anahtar, liste in olgu_isimleri(veri).items():   # ismi üst düğümde yazılı olgular
        y = yer[anahtar]
        y[2] += [isim_no[i] for i in liste if isim_no[i] not in y[2]]
    bagli = [(k["kaynak"], k["hedef"]) for k in veri.kenar]
    v = {"s": [[ortak.SURELER[s - 1], ""] for s in sureler],
         "a": [[a[3], f"manevi.html#b={ayet_anahtari(*a[:3])}", sureler.index(a[0])] for a in ayetler],
         "e": [[veri.ad(i), "manevi.html#b=e-" + i.split(".", 1)[1]] for i in isimler],
         "c": [[c["ad_tr"], "manevi/" + cizge_dosyasi(c)] for c in veri.cizgeler],
         "o": [[veri.ad(o), "olgular.html#" + o] for o in olgular],
         "y": [[d["ad_tr"], kart_adresi(veri, d["id"])] for d in yasalar],
         "yer": list(yer.values()),
         "yy": [[olgu_no[o], yasa_no[y]] for k, h in bagli for o, y in ((k, h), (h, k)) if o in olgu_no and y in yasa_no]}
    basliklar = "".join(f'<span class="hr-bas" style="left:{x}%">{e(ad)}</span>'
                        for x, ad in ((1, "Ayetler ve Esmâ"), (30, "Sözler"), (53, "Olgular"), (78, "Yasalar")))
    not_ = "" if v["yy"] else " Olgudan yasaya bağlar Faz 2'de kurulacak; yasalar şimdilik bağsız durur."
    govde = f"""<h1>İlişki haritası</h1>
<p class="alt">Solda Kur'an ve Esmâ, ortada Risale-i Nur, sağda olgular ve bilim: Risale, ayet ve isimle maddi olguyu aynı
yerde buluşturur.{not_}</p>
<div class="secim" id="hr-bilgi"></div>
<div class="hr-kap"><div class="hr"><svg aria-hidden="true"></svg>{basliklar}</div></div>"""
    veri_json = json.dumps(v, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return sayfa(veri, "harita.html", "İlişki haritası", govde, genis=True,
                 son_ek=f'<script type="application/json" id="hr-veri">{veri_json}</script>\n{HARITA_JS}')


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
    tablolar = "".join(f"<tr><td><code>{e(t)}</code></td><td>{n:,}</td></tr>" for t, n in veri.tablolar)
    govde = f"""<h1>Veritabanı</h1>
<p class="alt">Çizgeler, yasa kartları, sözlükler, bağlantılar ve keşif adayları tek bir SQLite dosyasında.
Her birleştirmede git'teki YAML dosyalarından baştan derlenir (K-021); elle değiştirilmez.</p>
<div class="kutular">
<a class="kutu" href="nizam.db" download><h3>⬇ nizam.db</h3><p>{veri.boyut / 1e6:.1f} MB · SQLite</p></a>
<a class="kutu" href="https://sqlitebrowser.org/"><h3>DB Browser for SQLite</h3><p>Windows'ta açmak ve sorgulamak için ücretsiz program.</p></a>
<a class="kutu" href="{DEPO}/blob/main/notlar/mimari.md"><h3>Mimari notu</h3><p>Katmanlar, kimlikler, tablolar ve keşif döngüsü.</p></a>
</div>
<h2>Tablolar</h2>
<table><tr><th>Tablo</th><th>Satır</th></tr>{tablolar}</table>
<p class="soluk">Görünümler: {", ".join(f"<code>{e(g)}</code>" for g in veri.gorunumler)}</p>
<h2>Örnek sorgular</h2>
<pre>-- Bir ismin Sözler'de anıldığı yerler
SELECT cizge, dugum, ad FROM cizge_esma WHERE esma = 'esma.kadir';

-- Bir ayetin anıldığı düğümler ve o düğümlerin olguları
SELECT a.cizge, a.dugum, o.olgu, o.ozellik FROM cizge_ayet a
LEFT JOIN cizge_olgu o ON o.cizge = a.cizge AND o.dugum = a.dugum WHERE a.sure = 30 AND a.ilk = 50;

-- Bir ismin, Risale'nin aynı düğümünde buluştuğu olgular
SELECT o.olgu, COUNT(*) AS yer FROM cizge_esma e JOIN cizge_olgu o ON o.cizge = e.cizge AND o.dugum = e.dugum
WHERE e.esma = 'esma.kadir' GROUP BY o.olgu ORDER BY yer DESC;

-- Keşif yöntemlerinin isabeti
SELECT * FROM yontem_basarisi;</pre>"""
    return sayfa(veri, "veritabani.html", "Veritabanı", govde)


# --- Ana sayfa -------------------------------------------------------------------------

def ana_sayfa(veri: Veri) -> str:
    say = Counter(d["tur"] for d in veri.dugum.values())
    # Her sayı, gösterdiği şeyin sayfasına gider
    def kutular(liste):
        return "".join(f'<a class="sayi" href="{e(h)}"><b>{n:,}</b><span>{e(a)}</span></a>' for n, a, h in liste)
    # Yapı (K-076): Kur'an ve Esmâ → Risale-i Nur (köprü) → Bilim. Risale'nin çizgesi bir yanıyla ayet ve isme, öbür
    # yanıyla maddi olguya bağlıdır; olgudan yasaya bağ Faz 2'de kurulur.
    kuran = kutular([(len({x["ad"] for x in veri.cizge_ayet}), "Ayet", "manevi.html"), (say["esma"], "İsim", "manevi.html")])
    risale = kutular([(len(veri.cizgeler), "Çizge", "manevi.html"), (say["olgu"], "Olgu", "olgular.html")])
    maddi = kutular([(say["yasa"], "Yasa", "maddi/index.html")])
    govde = f"""<p class="cerceve-giris">Kâinat ve Kur'an, aynı Zât'ın birbirini tefsir eden iki eseri. Biri kudretin eseri,
diğeri kelâmın.</p>
<div class="kopru">
<section class="kanat k-kuran"><h2>Kur'an ve Esmâ</h2><div class="sayilar">{kuran}</div></section>
<div class="ok" aria-hidden="true">⟷</div>
<section class="kanat k-risale"><h2>Risale-i Nur</h2><div class="sayilar">{risale}</div>
<p>Sözler'in çizgeleri, ayet ve ismi maddi olguyla aynı yerde buluşturan köprü.</p></section>
<div class="ok" aria-hidden="true">⟷</div>
<section class="kanat k-maddi"><h2>Bilim</h2><div class="sayilar">{maddi}</div></section>
</div>"""
    return sayfa(veri, "index.html", "Ana sayfa", govde)


# --- Olgular: çizge ile bilimsel yasa arasındaki köprü (K-049) -------------------------------

def olgular_sayfasi(veri: Veri) -> str:
    cizge_ad = {c["id"]: c["ad_tr"] for c in veri.cizgeler}
    etiketler = {(c["id"], n["id"]): n["etiket"] for c in veri.cizgeler for n in c["v"]["dugumler"]}
    isimler, yerler = olgu_isimleri(veri), defaultdict(list)
    for b in veri.cizge_olgu:
        yerler[b["olgu"]].append(b)
    yasa_bagi = defaultdict(list)
    for k in veri.kenar:   # Faz 2: olgu ile yasa arasındaki bağ
        for o, y in ((k["kaynak"], k["hedef"]), (k["hedef"], k["kaynak"])):
            if o.startswith("olgu."):
                yasa_bagi[o].append(kart_baglantisi(veri, y, e(veri.ad(y))))
    gruplar: dict[str, list[dict]] = defaultdict(list)
    for d in veri.olgular():
        alan = (d["v"].get("alan") or ["diger"])[0]
        gruplar[ETIKET.get(alan, alan)].append(d)
    bolumler = []
    for alan in sorted(gruplar, key=lambda a: a.casefold()):
        kartlar = []
        for d in sorted(gruplar[alan], key=lambda d: (d["ad_tr"] or "").casefold()):
            satir = "".join(
                f'<li><a href="{e(cizge_dugum_adresi(veri, b["cizge"], b["dugum"]))}">{e(cizge_ad[b["cizge"]])}</a>'
                f' <span class="soluk">› {e(etiketler[(b["cizge"], b["dugum"])])}'
                + (f' — {e(b["ozellik"])}' if b["ozellik"] else "") + "</span>"
                + (' <span class="isimler">· ' + ", ".join(
                    f'<a href="manevi.html#b=e-{e(i.split(".", 1)[1])}">{e(veri.ad(i))}</a>' for i in isimler[(b["cizge"], b["dugum"])])
                   + "</span>" if isimler[(b["cizge"], b["dugum"])] else "") + "</li>" for b in yerler[d["id"]])
            alanlar = ", ".join(ETIKET.get(a, a) for a in d["v"].get("alan") or [])
            ara = " ".join([d["ad_tr"] or "", d["oz_tr"] or "", alanlar] + [b["ozellik"] or "" for b in yerler[d["id"]]]).lower()
            kartlar.append(
                f'<article class="kart t-olgu" id="{e(d["id"])}" data-ara="{e(ara)}"><h3>{e(d["ad_tr"] or d["id"])}</h3>'
                f'<div class="kunye"><span class="rozet">{e(alanlar)}</span></div>'
                f'<p class="oz">{e(d["oz_tr"] or "")}</p>'
                f'<details class="liste"><summary>Sözler\'de {len(yerler[d["id"]])} yer</summary><ul class="kaynak">{satir}</ul></details>'
                + (f'<p><b>Yasa:</b> {", ".join(yasa_bagi[d["id"]])}</p>' if d["id"] in yasa_bagi else "") + "</article>")
        bolumler.append(f'<section><h2>{e(alan)} ({len(kartlar)})</h2>{"".join(kartlar)}</section>')
    not_ = "" if yasa_bagi else " Yasalara bağlar Faz 2'de kurulacak."
    govde = f"""<h1>Olgular</h1>
<p class="alt">Risale-i Nur'un vurguladığı maddi olgular: çizgelerin bilime açılan tarafı. Her yerde metnin olguda
vurguladığı özellik ve andığı isimler yazar; yasa bu özelliği açıklayacak.{not_}</p>
<div class="suzgec"><input id="ara" type="search" placeholder="Ara: olgu, tanım, alan, özellik…" aria-label="Olgu ara"></div>
{"".join(bolumler)}"""
    betik = """<script>
(function(){var ara=document.getElementById('ara');ara.addEventListener('input',function(){
var q=ara.value.toLowerCase().trim();document.querySelectorAll('article.kart').forEach(function(k){
k.style.display=(!q||k.dataset.ara.indexOf(q)>=0)?'':'none';});
document.querySelectorAll('main section').forEach(function(s){
s.style.display=s.querySelector('article.kart:not([style*="none"])')?'':'none';});});
function ac(){var k=document.getElementById(decodeURIComponent(location.hash.slice(1)));
if(k&&k.querySelector('details')){k.querySelector('details').open=true;k.scrollIntoView();}}
window.addEventListener('hashchange',ac);ac();})();
</script>"""
    return sayfa(veri, "olgular.html", "Olgular", govde, son_ek=betik)


# --- Durum: ilerleme ve açık işler (K-037) ----------------------------------------

def durum(veri: Veri) -> str:
    kartlar = sorted(veri.kartlar(), key=lambda d: (d["ad_tr"] or "").casefold())
    notlar = {d["id"]: [" ".join(str(n).split()) for n in d["v"].get("dogrulama_notlari") or []] for d in kartlar}
    kavramli = {b["dugum"] for b in veri.kavram_bag if b["nereden"] == "kart"}
    gorselsiz = [d for d in kartlar if not canli_var(d)]
    bekleyen_bag = [k for k in veri.kenar if not k["onayli"]]
    bekleyen_aday = sum(1 for a in veri.aday if a["durum"] == "bekliyor")
    acik = sum(len(v) for v in notlar.values())

    def bag(kid: str) -> str:
        return f'{kart_baglantisi(veri, kid, e(veri.ad(kid)))}'

    bagsiz = [(c, d) for c in veri.cizgeler for d in c["v"]["dugumler"] if d["tur"] == "olgu" and not d.get("olgu")]
    sayilar = [(len(veri.cizgeler), "çizge"), (sum(c["durum"] == "onayli" for c in veri.cizgeler), "onaylı çizge"),
               (len(bagsiz), "sözlüğe bağlanmamış olgu düğümü"), (len(kartlar), "yasa kartı"),
               (sum(d["durum"] == "onayli" for d in kartlar), "onaylı yasa kartı"), (acik, "yasa kartlarında açık not"),
               (len(veri.kenar), "bağlantı"), (len(bekleyen_bag), "hakem bekleyen bağlantı"),
               (bekleyen_aday, "karar bekleyen aday"), (len(gorselsiz), "görseli eksik yasa")]
    sayi_html = "".join(f'<div class="sayi"><b>{n:,}</b><span>{e(a)}</span></div>' for n, a in sayilar)

    say = Counter(d["durum"] for d in kartlar)
    tablo = (f'<p>{len(kartlar)} yasa kartı: ' + ", ".join(f"{say[s]} {DURUM_ADI[s]}" for s in ("taslak", "incelemede", "onayli"))
             + f'; {sum(d["id"] in kavramli for d in kartlar)} kartın <code>kavramlar</code> alanı dolu.</p>')

    # Aynı not üç ya da daha çok kartta geçiyorsa tek bir iştir
    sayac = Counter(n for v in notlar.values() for n in set(v))
    tekrar = [n for n, s in sayac.most_common() if s >= 3]
    is_html = "".join(
        f'<tr><td>{e(n)}</td><td class="n">{sayac[n]}</td><td><details class="liste"><summary>kartlar</summary><ul>'
        + "".join(f"<li>{bag(kid)}</li>" for kid, v in notlar.items() if n in v) + "</ul></details></td></tr>"
        for n in tekrar)
    tekrar_html = ('<h3>Tekrar eden işler</h3><p class="soluk">Aynı doğrulama notu üç ya da daha çok kartta geçiyorsa tek bir '
                   f'iş olarak burada.</p><table class="durum-tablo"><tr><th>İş</th><th>Kart</th><th></th></tr>{is_html}</table>') if tekrar else ""
    kalan = {kid: [n for n in v if n not in tekrar] for kid, v in notlar.items()}
    kart_notlari = "".join(
        f'<li>{bag(d["id"])} <span class="soluk">({e(d["sorumlu"] or "-")})</span><ul>'
        + "".join(f"<li>{e(n)}</li>" for n in kalan[d["id"]]) + "</ul></li>" for d in kartlar if kalan[d["id"]])

    bag_html = "".join(
        f'<tr><td>{bag(k["kaynak"])} → {bag(k["hedef"])}</td><td>{e(k["tur"])}</td>'
        f'<td>{e(KURAN_ADI.get(k["kuran"], k["kuran"]))}</td><td>{e(k["guven"] or "-")}</td>'
        f'<td class="n">{k["onay_sayisi"]}</td></tr>' for k in bekleyen_bag)
    # Çizgeler (K-072, K-073): Sözler'in ilerlemesi, her çizgenin durumu ve doğrulama notları
    cz_satir = "".join(
        f'<tr><td><a href="manevi/{e(cizge_dosyasi(c))}">{e(c["ad_tr"])}</a></td>'
        f'<td>{e(DURUM_ADI.get(c["durum"], c["durum"]))}</td><td class="n">{len(c["v"]["dugumler"])}</td>'
        f'<td class="n">{len({x["ad"] for x in veri.cizge_ayet if x["cizge"] == c["id"]})}</td>'
        f'<td class="n">{len({x["esma"] for x in veri.cizge_esma if x["cizge"] == c["id"]})}</td>'
        f'<td class="n">{len({x["olgu"] for x in veri.cizge_olgu if x["cizge"] == c["id"]})}</td>'
        f'<td>{"; ".join(e(" ".join(str(n).split())) for n in c["v"].get("dogrulama_notlari") or []) or "-"}</td></tr>'
        for c in veri.cizgeler)
    sozler = len({c["bolum"] for c in veri.cizgeler if re.fullmatch(r"sozler/\d+", c["bolum"])})   # Söz başına bir (Zeyl ayrı çizge)
    cizge_bolumu = (f'<p class="soluk">Sözler: {sozler} / 33 Söz çizgede (K-073).</p>'
                    '<table class="durum-tablo"><tr><th>Çizge</th><th>Durum</th><th>Düğüm</th><th>Ayet</th><th>İsim</th><th>Olgu</th>'
                    f'<th>Doğrulama notu</th></tr>{cz_satir}</table>')
    if veri.kenar:
        bag_bolumu = ('<table class="durum-tablo"><tr><th>Bağlantı</th><th>Tür</th><th>Kuran</th><th>Güven</th>'
                      f'<th>Onay</th></tr>{bag_html}</table>')
    else:
        bag_bolumu = ('<p class="soluk">Bağlantı aşaması henüz açılmadı (K-040): önce Manevi ve Maddi kanatların inşası '
                      'tamamlanacak, sonra olgular yasalara bağlanacak.</p>')
    kavramsiz = [d for d in kartlar if d["id"] not in kavramli]
    eksik = [f'<details class="liste"><summary>Canlı görseli olmayan yasa: {len(gorselsiz)}</summary><ul>'
             + "".join(f'<li>{bag(d["id"])}</li>' for d in gorselsiz) + "</ul></details>",
             f'<details class="liste"><summary><code>kavramlar</code> alanı boş kart: {len(kavramsiz)}</summary><ul>'
             + "".join(f'<li>{bag(d["id"])}</li>' for d in kavramsiz) + "</ul></details>"]
    bagsiz_html = "".join(f'<li><a href="{e(cizge_dugum_adresi(veri, c["id"], d["id"]))}">{e(c["ad_tr"])}</a> › {e(d["etiket"])}</li>'
                          for c, d in bagsiz)
    govde = f"""<h1>Durum</h1>
<p class="alt">Çizgelerin, yasa kartlarının ve açık işlerin güncel durumu. Her birleştirmede dosyalardan yeniden üretilir;
ayrıntı: <a href="{DOSYA_URL}notlar/faz-2-hazirlik.md">Faz 2 hazırlık denetimi</a>.</p>
<div class="sayilar">{sayi_html}</div>
<h2>Risale-i Nur çizgeleri</h2>{cizge_bolumu}
<details class="liste"><summary>Sözlükteki bir olguya bağlanmamış olgu düğümü: {len(bagsiz)}</summary><ul>{bagsiz_html}</ul></details>
<h2>Bilim</h2>{tablo}
{tekrar_html}
<h3>Kart başına notlar</h3><ul>{kart_notlari or "<li>Yok.</li>"}</ul>
<h2>Hakem bekleyen bağlantılar</h2>
{bag_bolumu}
<h2>Eksikler</h2>{"".join(eksik)}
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
    baglar = kart_bagları(veri, kid).replace('href="maddi/', 'href="')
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
    govde = bilim_cercevesi(bilim_agaci(veri, None), f'<article class="yasa"><div class="kutular">{kutular}</div></article>')
    return sayfa(veri, "maddi/index.html", "Maddi", govde, son_ek=AGAC_BETIK, kok="../")


# --- Çizgeler (K-072, K-073): Risale bölümünün mana, temsil ve olguları ---------------

def _cz_isimler(veri: Veri, esma) -> str:
    """Metnin andığı isimler, metindeki yazımıyla; 'data-b' soldaki isimlere bağlar (K-076)."""
    return "".join(f'<span class="isim" data-b="{" ".join("e-" + k for k in ortak.isimleri_coz(x, veri.isim_tablosu))}">{e(x)}</span>'
                   for x in esma or [])


def _cz_ayetler(ayetler) -> str:
    return ", ".join(f'<span class="cz-ay" data-b="{ayet_anahtari(*ortak.ayet_coz(a))}">{e(a)}</span>' for a in ayetler or [])


def _cz_maksadlar(veri: Veri, c: dict, did: str, kok: str) -> str:
    return "".join(f'<a class="maksad" href="{kok}manevi.html#b=m-{e(m["maksad"])}" title="{e(m["ifade"])}">'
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
        bas += f'<div class="cz-meta">{_cz_ayetler(d["ayet"])}</div>'
    ek = _cz_isimler(veri, d.get("esma")) + _cz_maksadlar(veri, c, d["id"], kok)
    return bas + (f"<div>{ek}</div>" if ek else "")


def _cz_olgu_satiri(veri: Veri, d: dict) -> str:
    meta = [e(d["ozellik"])] if d.get("ozellik") else []
    if d.get("ayet"):
        meta.append(_cz_ayetler(d["ayet"]))
    return (f'<li>{e(d["etiket"])}' + (f'<div class="cz-meta">{" · ".join(meta)}</div>' if meta else "")
            + (f'<div>{_cz_isimler(veri, d["esma"])}</div>' if d.get("esma") else "") + "</li>")


def _cz_ek(veri: Veri, d: dict) -> str:
    """Yalnız etiketi yazılan küçük yerlerde (liste satırı, tablo hücresi) düğümün ayet ve isimleri."""
    ayet = f' <span class="cz-meta">{_cz_ayetler(d["ayet"])}</span>' if d.get("ayet") else ""
    return ayet + (f' {_cz_isimler(veri, d["esma"])}' if d.get("esma") else "")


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
            alt = "".join(f'<div class="s">{e(x["etiket"])}{_cz_ek(veri, x)}</div>' for x in digerleri)
            parcalar.append(f'<div class="cz-k t-olgu">{bas}<ul class="cz-liste">'
                            + "".join(_cz_olgu_satiri(veri, x) for x in olgular) + f"</ul>{alt}</div>")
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
            ok = "".join(f' → {e(t["etiket"])}{_cz_ek(veri, t)}' for t in torun)
            satirlar.append(f'<li>{e(k["etiket"])}{ok}{_cz_ek(veri, k)} '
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
            ayet = f'<span class="cz-meta">{_cz_ayetler(k["ayet"])}</span>' if k.get("ayet") else ""
            paneller.append(f'<section class="cz-panel" id="{pid}"><h3>{e(k["etiket"])} '
                            f'{_cz_isimler(veri, k.get("esma"))}{rozet}{ayet}</h3>{_cz_dal(veri, c, cocuklar, k | {"_panel": 1}, kok)}</section>')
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
                        f'{("<div>" + _cz_isimler(veri, okunus.get("esma")) + "</div>") if okunus.get("esma") else ""}</div>')
            satirlar = ['<div class="sat bas-sat"><div class="bs">' + e(orta_ad) + "</div>"
                        + "".join(f'<div class="bs">{e(n["ad"])}<div>{_cz_isimler(veri, n.get("esma"))}</div></div>' for n in nz) + "</div>"]
            for k in kids:
                if k.get("okunuslar"):
                    oku = {o["nazar"]: o for o in k["okunuslar"]}
                    satirlar.append(f'<div class="sat"><div class="cz-k t-{k["tur"]} bas"><div>{e(k["etiket"])}{_cz_ek(veri, k)}</div></div>'
                                    + "".join(hucre_cok(n, oku.get(n["id"])) for n in nz) + "</div>")
            diger = [k for k in kids if not k.get("okunuslar")]
            son = (ok + ok.join(_cz_sira(veri, c, cocuklar, diger, kok))) if diger else ""
            return (f'{bas}<div class="cz-karsi cok" style="--n:{len(nz)}">{"".join(satirlar)}</div>{son}')
        sol, sag = (nz + [{}, {}])[:2]
        def hucre(n, okunus):
            if not okunus:
                return f'<div class="cz-k bos" data-ad="{e(n.get("ad", ""))}">Metinde karşılığı yok</div>'
            return (f'<div class="cz-k" data-ad="{e(n.get("ad", ""))}">{e(okunus["etiket"])}'
                    f'{("<div>" + _cz_isimler(veri, okunus.get("esma")) + "</div>") if okunus.get("esma") else ""}</div>')
        # Her satır bir .sat: geniş ekranda ızgaranın hücreleri (display:contents), dar ekranda alt alta kutular
        satirlar = [f'<div class="sat bas-sat"><div class="bs">{e(sol.get("ad", ""))}<div>{_cz_isimler(veri, sol.get("esma"))}</div></div>'
                    f'<div class="bs">{e(orta_ad)}</div>'
                    f'<div class="bs">{e(sag.get("ad", ""))}<div>{_cz_isimler(veri, sag.get("esma"))}</div></div></div>']
        for k in kids:
            if k.get("okunuslar"):
                oku = {o["nazar"]: o for o in k["okunuslar"]}
                satirlar.append('<div class="sat">' + hucre(sol, oku.get(sol.get("id")))
                                + f'<div class="cz-k t-{k["tur"]} orta"><div>{e(k["etiket"])}{_cz_ek(veri, k)}</div></div>'
                                + hucre(sag, oku.get(sag.get("id"))) + "</div>")
        yan = {k["nazar"]: k for k in kids if k.get("nazar") and not k.get("okunuslar")}
        if yan:
            def yan_hucre(n):
                k = yan.get(n.get("id"))
                return (f'<div class="cz-k t-{k["tur"]}" data-ad="{e(n.get("ad", ""))}">{e(k["etiket"])}{_cz_ek(veri, k)}</div>'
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
  p.forEach(function (x, i) { x._ac = function () { goster(i); }; x._dugme = b[i]; });
  b.forEach(function (x, i) { x.addEventListener('click', function () { goster(i);
    if (!/^#b=/.test(location.hash)) history.replaceState(null, '', '#' + p[i].id); }); });
  var h = location.hash.slice(1), i = p.findIndex(function (x) { return x.id === h; });
  goster(i < 0 ? 0 : i);
});
/* Soldan seçilen ayet ya da isim (K-076): geçtiği yerler boyanır, kutusu halkalanır; kapalı kapıdakinin düğmesi işaretlenir */
window.bagGoster = function (k) {
  document.querySelectorAll('.bagli, .halka').forEach(function (x) { x.classList.remove('bagli', 'halka'); });
  if (!k) return 0;
  var y = [].slice.call(document.querySelectorAll('.cz [data-b~="' + k + '"]')), acik = null;
  y.forEach(function (x) {
    x.classList.add('bagli');
    var kutu = x.closest('.cz-k'); if (kutu) kutu.classList.add('halka');
    for (var p = x.closest('.cz-panel'), gor = true; p; p = p.parentElement.closest('.cz-panel')) { p._dugme.classList.add('bagli'); if (p.hidden) gor = false; }
    if (gor && !acik) acik = x;
  });
  if (!acik && y.length) { acik = y[0]; for (var p = acik.closest('.cz-panel'); p; p = p.parentElement.closest('.cz-panel')) p._ac(); }
  if (acik) acik.scrollIntoView({ block: 'center' });
  return y.length;
};
window.bagYazi = function (n) { return n + ' yerde'; };
</script>"""


def cizge_dosyasi(c: dict) -> str:
    return c["id"].split(".", 1)[1].replace(".", "-") + ".html"


def cizge_solu(veri: Veri, c: dict) -> str:
    """Çizgenin sol tarafı (K-076): bağlandığı ayetler (metindeki sırayla) ve isimler (çok anılandan aza)."""
    ayetler = dict.fromkeys((x["sure"], x["ilk"], x["son"], x["ad"]) for x in veri.cizge_ayet if x["cizge"] == c["id"])
    isimler = Counter(x["esma"] for x in veri.cizge_esma if x["cizge"] == c["id"])
    ayet = "".join(ayet_dugmesi(a[3], a[:3]) for a in ayetler)
    isim = "".join(isim_dugmesi(veri.ad(i), i.split(".", 1)[1], n) for i, n in isimler.most_common())
    return (f'<aside class="sol" aria-label="Çizgenin bağlandığı ayetler ve isimler"><h2>Ayetler <span>{len(ayetler)}</span></h2>'
            f'<div{" class=az" if len(ayetler) < 9 else ""}>{ayet or "<p>Bu çizgede ayet anılmıyor.</p>"}</div>'
            f'<h2 class="es">Esmâ <span>{len(isimler)}</span></h2><div{' class=az' if len(isimler) < 9 else ''}>{isim}</div></aside>')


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
    maksad = ", ".join(f'<a href="{kok}manevi.html#b=m-{e(m["maksad"])}" title="{e(m["ifade"])}">'
                       f'{e(veri.ad("maksad." + m["maksad"]))}</a>' for m in v.get("maksad") or [])
    maksad = f' <span class="cz-maksad">({maksad})</span>' if maksad else ""
    kapsam = f'<p class="soluk">{e(v["kapsam"])}</p>' if v.get("kapsam") else ""
    lejant = ('<p class="lejant"><span><i style="background:#fbf8f1;border:1px solid var(--cizgi)"></i>Hakikat</span>'
              '<span><i style="background:#f5f0fd;border:1px solid #ddd0f6"></i>Temsil</span>'
              '<span><i style="background:#fff5e3;border:1px solid #f0d6a4"></i>Olgu</span>'
              '<span><i style="background:#f7e8ee"></i>Esmâ</span></p>')
    govde = f"""<h1>{e(v["ad"]["tr"])}{maksad}</h1>
{kapsam}{lejant}
<div class="sollu">{cizge_solu(veri, c)}
<div><div class="secim" hidden><span></span><a target="_blank" rel="noopener">Ayeti oku ↗</a><button type="button">Seçimi kaldır</button></div>
<div class="cz">{'<div class="cz-ok" aria-hidden="true">↓</div>'.join(govde_parca)}</div></div></div>"""
    return sayfa(veri, "manevi/" + cizge_dosyasi(c), v["ad"]["tr"], govde, son_ek=CZ_JS + BAG_JS, kok=kok, menu="manevi.html",
                 kaynak_satiri=False, genis=True)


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
    for ad, uret in (("index.html", ana_sayfa), ("manevi.html", manevi_sayfasi), ("olgular.html", olgular_sayfasi), ("harita.html", harita),
                     ("veritabani.html", veritabani), ("durum.html", durum)):
        (dizin / ad).write_text(uret(veri), encoding="utf-8")
    (dizin / "adaylar.html").write_text(adaylar(veri, dizin), encoding="utf-8")
    # Çizgeler (K-072, K-073): her çizge için bir sayfa; Manevi'den açılır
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
    print(f"✓ Site → {dizin}: index, manevi (+ manevi/: {len(veri.cizgeler)} çizge), olgular, maddi/ ({len(yasalar)} yasa, {canli} canlı görsel), harita, adaylar, durum, veritabani")
    return 0


if __name__ == "__main__":
    sys.exit(main())
