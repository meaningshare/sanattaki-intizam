#!/usr/bin/env python3
"""Veritabanını derler: ciktilar/nizam.db (K-021).

Kullanım:
    python araclar/vt_derle.py            # ciktilar/nizam.db (site: python araclar/site_uret.py)
    python araclar/vt_derle.py --cikti baska.db

Doğruluğun kaynağı git'teki YAML dosyalarıdır; veritabanı her seferinde baştan kurulur ve elle değiştirilmez.
Önce dogrula.py çalışır; hata varsa veritabanı kurulmaz.

Derlenenler (şema: araclar/vt_sema.sql):
  * Çizgeler: her Risale bölümü, düğümleri ve düğümlerin andığı ayet, isim, maksat ve olgular (K-072, K-076).
  * Yasa kartları, kavramlar, olgular, isimler ve maksatlar (düğüm); bağlantılar (kenar).
  * Keşif katmanı: yöntemlerin önerdiği bağlantı adayları ve inceleme durumları.
"""
from __future__ import annotations

import argparse
import datetime as dt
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
import ortak

CIKTI = ortak.KOK / "ciktilar"
SEMA_SQL = Path(__file__).with_name("vt_sema.sql")
SEMA_SURUMU = "2"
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
    sozlukler = [("olgu", rapor.olgular, rapor.olgu_dosyasi), ("maksad", rapor.maksadlar, rapor.maksad_dosyasi),
                 ("esma", {k: x | {"ad": {"tr": x["ad"]}} for k, x in rapor.esmalar.items()}, rapor.esma_dosyasi)]
    for tur, sozluk, dosya in sozlukler:
        for kid, x in sozluk.items():
            db.execute("INSERT INTO dugum VALUES (?,?,?,?,?,?,?,?,?,?)", (
                f"{tur}.{kid}", tur, x["ad"]["tr"], x["ad"].get("en"), x.get("tanim"), None,
                x.get("durum"), None, ortak.goreli(dosya[kid]), _json(x)))
            db.execute("INSERT INTO dugum_ara VALUES (?,?,?)",
                       (f"{tur}.{kid}", tur, " ".join(filter(None, [x["ad"]["tr"], x.get("tanim")]))))
    db.executemany("INSERT INTO maksad_ust VALUES (?,?)",
                   [(f"maksad.{mid}", f"maksad.{x['ust']}") for mid, x in rapor.maksadlar.items() if x.get("ust")])
    for kid, kv in c.kavramlar.items():
        db.executemany("INSERT INTO kavram_ust VALUES (?,?)",
                       [(f"kavram.{kid}", f"kavram.{u}") for u in kv.get("ust") or []])
    for kid, bag in c.kart_kavram.items():
        db.executemany("INSERT INTO dugum_kavram VALUES (?,?,?)",
                       [(kid, f"kavram.{k}", n) for k, kaynaklar in bag.items() for n in sorted(kaynaklar)])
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
    """Çizgeler (K-072, K-073, K-076): çizge başına bir satır, düğüm başına bir satır; andığı ayet, isim, olgu ve
    maksatlar ayrı."""
    n, isimler = 0, ortak.isim_tablosu(rapor.esmalar)
    for yol, c in rapor.cizgeler:
        db.execute("INSERT INTO cizge VALUES (?,?,?,?,?,?,?)", (
            c["id"], c["bolum"], c["ad"]["tr"], c["durum"], c.get("sorumlu"), ortak.goreli(yol), _json(c)))
        for i, d in enumerate(c["dugumler"]):
            db.execute("INSERT INTO cizge_dugum VALUES (?,?,?,?,?,?,?,?)", (
                c["id"], d["id"], d.get("ust"), i + 1, d["tur"], d["etiket"], d.get("ozellik"),
                _json(ortak.metin_idleri(d.get("metin_id")))))
            db.executemany("INSERT INTO cizge_olgu VALUES (?,?,?,?)",
                           [(c["id"], d["id"], f"olgu.{o}", d.get("ozellik")) for o in ortak.metin_idleri(d.get("olgu"))])
            db.executemany("INSERT INTO cizge_ayet VALUES (?,?,?,?,?,?)",
                           [(c["id"], d["id"], *ortak.ayet_coz(a), a) for a in d.get("ayet") or []])
            n += 1
        db.executemany("INSERT INTO cizge_esma VALUES (?,?,?,?)",
                       [(c["id"], dugum, f"esma.{kid}", ad) for dugum, ad in ortak.cizge_isim_yazimlari(c)
                        for kid in ortak.isimleri_coz(ad, isimler)])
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

    print("Bilgi çizgesi")
    c = cizge_mod.cizge_kur(rapor)
    cizgeyi_yukle(db, rapor, c)
    print(f"  ✓ {len(c.kartlar)} kart, {len(c.kavramlar)} kavram, {len(c.baglantilar)} bağlantı, "
          f"{sum(len(v) for v in c.kart_kavram.values())} kavram bağı, {len(rapor.olgular)} olgu, "
          f"{len(rapor.esmalar)} isim")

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

    gecici.replace(args.cikti)
    print(f"✓ {ortak.goreli(args.cikti) if args.cikti.is_relative_to(ortak.KOK) else args.cikti} "
          f"({args.cikti.stat().st_size / 1e6:.1f} MB). Site için: python araclar/site_uret.py")
    if CI and os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(f"## Veritabanı\n\n{len(rapor.cizgeler)} çizge · {len(c.kartlar)} kart · {len(rapor.olgular)} olgu · "
                    f"{len(c.baglantilar)} bağlantı · {len(adaylar)} aday (bekleyen {sayim.get('bekliyor', 0)})\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
