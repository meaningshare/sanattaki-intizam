#!/usr/bin/env python3
"""Veritabanını derler: ciktilar/nizam.db (K-021).

Kullanım:
    python araclar/vt_derle.py            # ciktilar/nizam.db (site: python araclar/site_uret.py)
    python araclar/vt_derle.py --tam      # 'otomatik' bir korpus eksikse dur (GitHub böyle çalışır)
    python araclar/vt_derle.py --yayin    # yalnız yayınlanabilir korpuslar ('yayin: evet')
    python araclar/vt_derle.py --cikti baska.db

Doğruluğun kaynağı git'teki YAML dosyaları ve korpus kaydıdır; veritabanı her seferinde baştan
kurulur ve elle değiştirilmez. Önce dogrula.py çalışır; hata varsa veritabanı kurulmaz.

Derlenenler (şema: araclar/vt_sema.sql):
  * Kaynak katmanı: korpuslar (sürüm, lisans, sha256), Kur'an metni (her korpus ayrı), harf
    iskeleti üzerinde tam metin arama, varsa kelime/kök tablosu (Quranic Arabic Corpus).
  * Çapraz denetim: quran.ai önbelleğindeki her ayet, Tanzil metniyle harf iskeletinde
    karşılaştırılır (iki bağımsız kaynak).
  * Bilgi çizgesi: kartlar, kavramlar ve olgular (düğüm), bağlantılar (kenar), kavram, olgu ve ayet bağları.
  * Keşif katmanı: yöntemlerin önerdiği bağlantı adayları ve inceleme durumları.
"""
from __future__ import annotations

import argparse
import datetime as dt
import difflib
import json
import os
import sqlite3
import subprocess
import sys
from collections import Counter
from pathlib import Path

import cizge as cizge_mod
import dogrula
import kesif
import korpus
import ortak

CIKTI = ortak.KOK / "ciktilar"
SEMA_SQL = Path(__file__).with_name("vt_sema.sql")
SEMA_SURUMU = "1"
CI = os.environ.get("GITHUB_ACTIONS") == "true"


def _json(v) -> str:
    return json.dumps(v, ensure_ascii=False, sort_keys=True)


def _git_surumu() -> str | None:
    if os.environ.get("GITHUB_SHA"):
        return os.environ["GITHUB_SHA"]
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ortak.KOK, capture_output=True,
                              text=True, check=True).stdout.strip()
    except Exception:
        return None


# --- Kaynak katmanı ---------------------------------------------------------

def _oku(ad: str, tanim: dict, yol: Path, rapor) -> dict:
    """Bir korpusu okur. Dönüş: {'surum', 'ozet', 'lisans_notu', 'ayetler' | 'mealler' |
    'hadisler' | 'parcalar', 'ofset'}. Metinlere dokunulmaz."""
    bicim, tur = tanim.get("bicim"), tanim.get("tur")
    sonuc = {"surum": None, "ozet": korpus.sha256(yol) if yol.is_file() else None, "lisans_notu": None}
    if bicim == "kuran_metni_yaml":
        sonuc.update(ayetler=rapor.kuran, ofset={}, surum="ar-uthmani-hafs")
    elif bicim == "meal_yaml":
        sonuc.update(mealler=rapor.meal, surum="tr-diyanet")
    elif bicim == "hadis_yaml":
        sonuc.update(hadisler=list((rapor.hadis or {}).values()))
    elif bicim == "sunnah_jsonl":
        sonuc.update(hadisler=list(korpus.sunnah_dizini_oku(yol)))
    elif bicim == "tanzil_txt2":
        km = korpus.tanzil_oku(yol, bos_izinli=tur == "meal")
        sonuc.update(surum=km.surum, lisans_notu="\n".join(km.ust_bilgi) or None)
        if tur == "meal":
            sonuc["mealler"] = km.ayetler
        else:
            sonuc.update(ayetler=km.ayetler, ofset=korpus.besmele_ofsetleri(km.ayetler))
    elif bicim == "qac_04":
        sonuc.update(surum=korpus.qac_surum(yol), parcalar=list(korpus.qac_oku(yol)))
    else:
        raise ValueError(f"bilinmeyen biçim '{bicim}'")
    return sonuc


def korpuslari_yukle(db: sqlite3.Connection, rapor, args) -> tuple[list[str], dict]:
    """Korpusları yükler. Dönüş: (sorunlar, {korpus adı: {(sure, ayet): metin}}) — ikincisi
    çapraz denetim için. --yayin ile yayımlanamayan korpus okunur ve karşılaştırmaya girer ama
    veritabanına yazılmaz."""
    sorunlar: list[str] = []
    metinler: dict[str, dict] = {}
    db.executemany("INSERT INTO sure VALUES (?, ?)",
                   [(i + 1, n) for i, n in enumerate(ortak.AYET_SAYILARI)])
    for ad, tanim in korpus.kayit_oku().items():
        yol = korpus.dosya_yolu(ad, tanim)
        yazilir = not (args.yayin and tanim.get("yayin") != "evet")
        if tanim.get("edinim") == "depoda" and getattr(rapor, {"kuran_metni_yaml": "kuran", "meal_yaml": "meal",
                                                                "hadis_yaml": "hadis"}.get(tanim.get("bicim"), ""), True) is None:
            sorunlar.append(f"{ad}: önbellek okunamadı ({ortak.goreli(yol)})")
            continue
        if not yol.exists() or (yol.is_dir() and not any(yol.iterdir())):
            mesaj = f"{ad}: dosya yok"
            if tanim.get("edinim") == "otomatik":
                mesaj += " (önce: python araclar/korpus_indir.py)"
                if args.tam and yazilir:
                    sorunlar.append(mesaj)
            print(f"  – {mesaj}")
            continue
        if not yazilir and tanim.get("bicim") in ("qac_04", "sunnah_jsonl"):
            print(f"  – {ad}: yayınlanmaz, atlandı")
            continue
        try:
            k = _oku(ad, tanim, yol, rapor)
        except ValueError as h:
            sorunlar.append(f"{ad}: {h}")
            continue
        if tanim.get("sha256") and k["ozet"] and k["ozet"] != tanim["sha256"]:
            sorunlar.append(f"{ad}: sha256 kayıttakiyle tutmuyor (korpus_indir.py ile inceleyin)")
            continue
        if "ayetler" in k:
            ofset = k["ofset"]
            metinler[ad] = {(s, a): m[ofset.get((s, a), 0):] for (s, a), m in k["ayetler"].items()}
        if "mealler" in k:
            metinler[ad] = {key: m for key, m in k["mealler"].items() if m and m.strip()}
        if not yazilir:
            print(f"  – {ad}: yayınlanmaz; yalnız karşılaştırmada kullanıldı")
            continue

        db.execute("INSERT INTO korpus VALUES (?,?,?,?,?,?,?,?,?,?,?)", (
            ad, tanim.get("baslik"), tanim.get("tur"), k["surum"], k["ozet"], tanim.get("lisans"),
            tanim.get("lisans_url"), tanim.get("atif"), tanim.get("yayin"), 0, k["lisans_notu"]))
        satir = 0
        if "ayetler" in k:
            ofset = k["ofset"]
            kayitlar = [(s, a, ad, m, ofset.get((s, a), 0), korpus.iskelet(m[ofset.get((s, a), 0):]))
                        for (s, a), m in sorted(k["ayetler"].items())]
            db.executemany("INSERT INTO ayet VALUES (?,?,?,?,?,?)", kayitlar)
            db.executemany("INSERT INTO ayet_ara (iskelet, sure, ayet, korpus) VALUES (?,?,?,?)",
                           [(x[5], x[0], x[1], ad) for x in kayitlar])
            satir = len(kayitlar)
        if "mealler" in k:
            kayitlar = [(s, a, ad, m) for (s, a), m in sorted(k["mealler"].items())]
            db.executemany("INSERT INTO meal VALUES (?,?,?,?)", kayitlar)
            db.executemany("INSERT INTO meal_ara (metin, sure, ayet, korpus) VALUES (?,?,?,?)",
                           [(x[3], x[0], x[1], ad) for x in kayitlar])
            satir = len(kayitlar)
        if "hadisler" in k:
            for h in k["hadisler"]:
                imlec = db.execute(
                    "INSERT OR IGNORE INTO hadis (koleksiyon, numara, korpus, kitap_no, bab_no, bab_ar, bab_en,"
                    " arapca, ingilizce, dereceler, url) VALUES (?,?,?,?,?,?,?,?,?,?,?)", (
                        h["koleksiyon"], str(h["numara"]), ad, h.get("kitap_no"), h.get("bab_no"),
                        h.get("bab_ar"), h.get("bab_en"), h.get("arapca"), h.get("ingilizce"),
                        _json(h.get("dereceler") or []), h.get("url")))
                if imlec.rowcount:
                    db.execute("INSERT INTO hadis_ara (metin, koleksiyon, numara, korpus) VALUES (?,?,?,?)", (
                        " ".join(filter(None, [h.get("ingilizce"), h.get("arapca")])),
                        h["koleksiyon"], str(h["numara"]), ad))
                    satir += 1
        if "parcalar" in k:
            kayitlar = [(p.sure, p.ayet, p.kelime, p.parca, p.bicim, p.etiket, p.tip, p.pos,
                         p.lemma, p.kok, korpus.bw_harfler(p.kok), p.ozellikler) for p in k["parcalar"]]
            db.executemany("INSERT INTO kelime_parcasi VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", kayitlar)
            satir = len(kayitlar)
        db.execute("UPDATE korpus SET satir_sayisi = ? WHERE ad = ?", (satir, ad))
        print(f"  ✓ {ad}: {satir:,} kayıt" + (f" (sürüm: {k['surum']})" if k["surum"] else ""))
    return sorunlar, metinler


def _sade(metin: str) -> str:
    return " ".join(metin.replace("’", "'").casefold().split())


CIFTLER = (  # (a, b, tür): a'daki her ayet b'dekiyle karşılaştırılır
    ("quran-ai-onbellek", "tanzil-uthmani", "kuran_metni"),
    ("quran-ai-diyanet", "tanzil-tr-diyanet", "meal"),
)


def capraz_denetle(db: sqlite3.Connection, metinler: dict) -> tuple[dict[str, list[str]], list[str]]:
    """İki bağımsız kaynağın aynı ayeti karşılaştırması. Kur'an metni: harf iskeleti (fark uyarıdır).
    Meal: sadeleştirilmiş metin ve benzerlik oranı (bilgi; iki kaynak aynı baskı mı?)."""
    farklar: dict[str, list[str]] = {}
    satirlar: list[str] = []
    for a, b, tur in CIFTLER:
        if a not in metinler or b not in metinler:
            continue
        farkli, oranlar = [], []
        for (s, ay), m in sorted(metinler[a].items()):
            diger = metinler[b].get((s, ay), "")
            if tur == "kuran_metni":
                esit, oran = korpus.iskelet_esit(m, diger), None
            else:
                esit = _sade(m) == _sade(diger)
                oran = round(difflib.SequenceMatcher(None, _sade(m), _sade(diger)).ratio(), 3)
                oranlar.append(oran)
            db.execute("INSERT INTO capraz_denetim VALUES (?,?,?,?,?,?,?)", (s, ay, a, b, tur, int(esit), oran))
            if not esit:
                farkli.append(f"{s}:{ay}")
        n = len(metinler[a])
        ek = f", ortalama benzerlik {sum(oranlar) / len(oranlar):.2f}" if oranlar else ""
        satir = f"çapraz denetim ({tur}, {a} ↔ {b}): {n - len(farkli)}/{n} ayet aynı{ek}"
        print(f"  ✓ {satir}")
        if CI:
            print(f"::notice title=Çapraz denetim::{satir}")
        satirlar.append(satir)
        farklar[tur] = farkli
    return farklar, satirlar


# --- Bilgi çizgesi ve keşif ---------------------------------------------------

def cizgeyi_yukle(db: sqlite3.Connection, rapor, c: cizge_mod.Cizge) -> None:
    for kid, k in c.kartlar.items():
        v = k.veri
        db.execute("INSERT INTO dugum VALUES (?,?,?,?,?,?,?,?,?,?)", (
            kid, k.tur, (v.get("ad") or {}).get("tr"), (v.get("ad") or {}).get("en"),
            (v.get("oz") or {}).get("tr"), (v.get("oz") or {}).get("en"), v.get("durum"),
            v.get("sorumlu"), ortak.goreli(k.yol), _json(v)))
        db.execute("INSERT INTO dugum_ara VALUES (?,?,?)", (kid, k.tur, cizge_mod.kart_metni(k)))
    for kid, kv in c.kavramlar.items():
        db.execute("INSERT INTO dugum VALUES (?,?,?,?,?,?,?,?,?,?)", (
            f"kavram.{kid}", "kavram", kv["ad"].get("tr"), kv["ad"].get("en"), kv.get("tanim"), None,
            kv.get("durum"), None, ortak.goreli(rapor.kavram_dosyasi[kid]), _json(kv)))
        db.execute("INSERT INTO dugum_ara VALUES (?,?,?)",
                   (f"kavram.{kid}", "kavram", " ".join(filter(None, [kv["ad"].get("tr"), kv.get("tanim")]))))
    for oid, o in c.olgular.items():
        db.execute("INSERT INTO dugum VALUES (?,?,?,?,?,?,?,?,?,?)", (
            f"olgu.{oid}", "olgu", o["ad"].get("tr"), o["ad"].get("en"), o.get("tanim"), None,
            o.get("durum"), None, ortak.goreli(rapor.olgu_dosyasi[oid]), _json(o)))
        db.execute("INSERT INTO dugum_ara VALUES (?,?,?)",
                   (f"olgu.{oid}", "olgu", " ".join(filter(None, [o["ad"].get("tr"), o.get("tanim")]))))
    for eid, x in c.esmalar.items():   # Esmâ: temel katman (K-053)
        db.execute("INSERT INTO dugum VALUES (?,?,?,?,?,?,?,?,?,?)", (
            f"esma.{eid}", "esma", x["ad"].get("tr"), x["ad"].get("en"), None, None,
            x.get("durum"), None, ortak.goreli(rapor.esma_dosyasi[eid]), _json(x)))
        db.execute("INSERT INTO dugum_ara VALUES (?,?,?)",
                   (f"esma.{eid}", "esma", " ".join(filter(None, [x["ad"].get("tr"), x["ad"].get("en")]))))
        if x.get("cevsen"):   # Cevşen'deki yeri (K-054)
            y = x["cevsen"]
            db.execute("INSERT INTO esma_cevsen VALUES (?,?,?,?,?)", (f"esma.{eid}", None, y["bab"], y["metin_id"], y["ifade"]))
    for mid, x in c.maksadlar.items():   # manevi çekirdekler (K-067)
        db.execute("INSERT INTO dugum VALUES (?,?,?,?,?,?,?,?,?,?)", (
            f"maksad.{mid}", "maksad", x["ad"].get("tr"), x["ad"].get("en"), x.get("not"), None,
            x.get("durum"), None, ortak.goreli(rapor.maksad_dosyasi[mid]), _json(x)))
        db.execute("INSERT INTO dugum_ara VALUES (?,?,?)",
                   (f"maksad.{mid}", "maksad", " ".join(filter(None, [x["ad"].get("tr"), x["ad"].get("en")]))))
    db.executemany("INSERT INTO maksad_ust VALUES (?,?)",
                   [(f"maksad.{mid}", f"maksad.{x['ust']}") for mid, x in c.maksadlar.items() if x.get("ust")])
    for f in c.fenler.values():   # Risale'nin fenleri ve isimleri (K-061)
        db.executemany("INSERT INTO esma_fen VALUES (?,?,?,?)",
                       [(f"esma.{i}", f["ad"]["tr"], y["ifade"], y["metin_id"]) for y in f["yerler"] for i in y["isimler"]])
        db.executemany("INSERT INTO fen_alan VALUES (?,?)", [(f["ad"]["tr"], a) for a in f["alanlar"]])

    def esma_yaz(olgu: str, kart: str | None, vech: str | None, yer: str | None, atif: dict) -> None:
        for e in atif.get("esma") or []:
            kaynak = e.get("metin_id") or ", ".join(e.get("arapca") or [])
            db.executemany("INSERT INTO esma_atif VALUES (?,?,?,?,?,?,?)",
                           [(f"esma.{i}", f"olgu.{olgu}", kart, vech, yer, e.get("ifade") or e.get("meal"), kaynak)
                            for i in e["isimler"] if i in c.esmalar])

    for kid, liste in c.kart_olgu.items():
        db.executemany("INSERT INTO dugum_olgu VALUES (?,?,?,?,?,?,?)",
                       [(kid, f"olgu.{o}", vc, x.get("metin_id"), x.get("ozellik"), x.get("rol"), x.get("esma_notu"))
                        for o, vc, x in liste])
        for o, vc, x in liste:
            esma_yaz(o, kid, vc, x.get("metin_id"), x)
    for oid, o in c.olgular.items():
        db.executemany("INSERT INTO esma_cevsen VALUES (?,?,?,?,?)",   # Cevşen'in olguyu andığı ifade (K-054)
                       [(f"esma.{i}", f"olgu.{oid}", cv["bab"], cv["metin_id"], cv["ifade"])
                        for cv in o.get("cevsen") or [] for i in cv["isimler"] if i in c.esmalar])
    for kid, kv in c.kavramlar.items():
        db.executemany("INSERT INTO kavram_ust VALUES (?,?)",
                       [(f"kavram.{kid}", f"kavram.{u}") for u in kv.get("ust") or []])
    for kid, bag in c.kart_kavram.items():
        db.executemany("INSERT INTO dugum_kavram VALUES (?,?,?)",
                       [(kid, f"kavram.{k}", n) for k, kaynaklar in bag.items() for n in sorted(kaynaklar)])
    for kid, liste in c.kart_ayet.items():
        db.executemany("INSERT OR IGNORE INTO dugum_ayet VALUES (?,?,?,?)", [(kid, *x) for x in liste])
    for kid, refs in c.kart_hadis.items():
        db.executemany("INSERT OR IGNORE INTO dugum_hadis VALUES (?,?,?,?)",
                       [(kid, *r.split(":", 1), "kart") for r in refs])
    for ad, t in c.turler.items():
        db.execute("INSERT INTO baglanti_turu VALUES (?,?,?,?,?,?)", (
            ad, " ".join(str(t.get("aciklama", "")).split()), _json(t.get("kaynak_turleri", [])),
            _json(t.get("hedef_turleri", [])), int(t.get("yonlu", True)), t.get("kuran_zorunlu")))
    for b in c.baglantilar:
        v = b.veri
        db.execute(
            "INSERT INTO kenar (kaynak, hedef, tur, kuran, dayanak, guven, metin_id, onay_sayisi, onayli,"
            " aday, aciklama, dosya, sira) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)", (
                v["kaynak"], v["hedef"], v["tur"], v["kuran"], v.get("dayanak"), v.get("guven"),
                v.get("metin_id"), len(v.get("onaylar") or []), int(rapor.baglanti_onay.get(b.konum, False)),
                (v.get("aday") or {}).get("kimlik"), v.get("not"), ortak.goreli(b.yol), b.sira + 1))


def cizgeleri_yukle(db: sqlite3.Connection, rapor) -> int:
    """Çizgeler (K-072, K-073): çizge başına bir satır, düğüm başına bir satır; olgu, isim ve maksat atıfları ayrı."""
    n = 0
    for yol, c in rapor.cizgeler:
        db.execute("INSERT INTO cizge VALUES (?,?,?,?,?,?,?)", (
            c["id"], c["bolum"], c["ad"]["tr"], c["durum"], c.get("sorumlu"), ortak.goreli(yol), _json(c)))
        for i, d in enumerate(c["dugumler"]):
            db.execute("INSERT INTO cizge_dugum VALUES (?,?,?,?,?,?,?,?)", (
                c["id"], d["id"], d.get("ust"), i + 1, d["tur"], d["etiket"], d.get("ozellik"),
                _json(ortak.metin_idleri(d.get("metin_id")))))
            db.executemany("INSERT INTO cizge_olgu VALUES (?,?,?,?)",
                           [(c["id"], d["id"], f"olgu.{o}", d.get("ozellik")) for o in ortak.metin_idleri(d.get("olgu"))])
            n += 1
        db.executemany("INSERT INTO cizge_esma VALUES (?,?,?,?)",
                       [(c["id"], d["id"], f"esma.{kid}", ad) for d, kid, ad in ortak.cizge_esma_atiflari(c, rapor.esmalar)])
        db.executemany("INSERT INTO cizge_maksad VALUES (?,?,?,?,?)",
                       [(c["id"], f"maksad.{m['maksad']}", m["ifade"], m["metin_id"], m.get("dugum"))
                        for m in c.get("maksad") or []])
    return n


def adaylari_yukle(db: sqlite3.Connection, adaylar: list[kesif.Aday]) -> None:
    for a in adaylar:
        k = a.karar or {}
        db.execute("INSERT INTO aday VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", (
            a.kimlik, a.yontem, a.a, a.b, a.skor, a.tur_onerisi, _json(a.olasi_turler), _json(a.kanit),
            a.durum, k.get("gerekce"), k.get("karar_veren"), k.get("tarih")))


# --- Ana akış ---------------------------------------------------------------

def main() -> int:
    ortak.utf8_cikti()
    ap = argparse.ArgumentParser(description="Veritabanını derler (ciktilar/nizam.db).")
    ap.add_argument("--cikti", type=Path, default=CIKTI / "nizam.db")
    ap.add_argument("--tam", action="store_true", help="'otomatik' korpus eksikse dur")
    ap.add_argument("--yayin", action="store_true", help="Yalnız yayınlanabilir korpusları al")
    args = ap.parse_args()

    rapor = dogrula.dogrula()
    if rapor.hatalar:
        dogrula.raporu_yazdir(rapor)
        print("✗ Doğrulama hataları var; veritabanı derlenmedi.")
        return 1

    args.cikti.parent.mkdir(parents=True, exist_ok=True)
    gecici = args.cikti.with_suffix(".db.yeni")
    gecici.unlink(missing_ok=True)
    db = sqlite3.connect(gecici)
    try:
        return _derle(db, gecici, rapor, args)
    finally:
        db.close()
        gecici.unlink(missing_ok=True)


def _derle(db: sqlite3.Connection, gecici: Path, rapor, args) -> int:
    db.executescript(SEMA_SQL.read_text(encoding="utf-8"))
    derleme = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    db.executemany("INSERT INTO meta VALUES (?, ?)", [
        ("derleme", derleme), ("git", _git_surumu()), ("sema_surumu", SEMA_SURUMU),
        ("not", "Derlenmiş veritabanı; doğruluğun kaynağı git'teki YAML dosyalarıdır. Elle değiştirmeyin."),
    ])

    print("Kaynak katmanı")
    sorunlar, metinler = korpuslari_yukle(db, rapor, args)
    farklar, denetim_satirlari = capraz_denetle(db, metinler)
    farkli = farklar.get("kuran_metni", [])
    for f in farkli:
        mesaj = (f"{f}: quran.ai önbelleği ile Tanzil metni harf iskeletinde farklı; "
                 f"önbellekteki ayet fetch_quran ile yeniden alınıp karşılaştırılmalı")
        print(f"  ! {mesaj}")
        if CI:
            print(f"::warning title=Çapraz denetim::{mesaj}")

    print("Bilgi çizgesi")
    c = cizge_mod.cizge_kur(rapor)
    cizgeyi_yukle(db, rapor, c)
    print(f"  ✓ {len(c.kartlar)} kart, {len(c.kavramlar)} kavram, {len(c.baglantilar)} bağlantı, "
          f"{sum(len(v) for v in c.kart_kavram.values())} kavram bağı, {len(c.olgular)} olgu, "
          f"{sum(len(v) for v in c.kart_olgu.values())} olgu atfı, "
          f"{len(c.esmalar)} isim")

    n = cizgeleri_yukle(db, rapor)
    print(f"  ✓ {len(rapor.cizgeler)} çizge, {n} düğüm")

    print("Keşif katmanı")
    adaylar = kesif.adaylari_uret(c)
    adaylari_yukle(db, adaylar)
    sayim = Counter(a.durum for a in adaylar)
    print(f"  ✓ {len(adaylar)} aday: " + ", ".join(f"{d} {n}" for d, n in sayim.most_common()))
    db.commit()
    db.execute("VACUUM")
    db.close()

    if sorunlar:
        for s in sorunlar:
            print(f"  ✗ {s}")
        print("✗ Veritabanı derlenmedi.")
        return 1
    gecici.replace(args.cikti)
    print(f"✓ {ortak.goreli(args.cikti) if args.cikti.is_relative_to(ortak.KOK) else args.cikti} "
          f"({args.cikti.stat().st_size / 1e6:.1f} MB). Site için: python araclar/site_uret.py")
    if CI and os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(f"## Veritabanı\n\n{len(c.kartlar)} kart · {len(c.kavramlar)} kavram · "
                    f"{len(c.baglantilar)} bağlantı · {len(adaylar)} aday (bekleyen {sayim.get('bekliyor', 0)})\n\n"
                    + "".join(f"- {s}\n" for s in denetim_satirlari)
                    + (f"\nKur'an metninde farklı ayetler: {', '.join(farkli)}\n" if farkli else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
