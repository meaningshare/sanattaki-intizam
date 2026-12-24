#!/usr/bin/env python3
"""Kartların andığı hadisleri sunnah.com API'sinden alır: kaynaklar/hadis-metni.yaml (K-024).

Kullanım (API anahtarı gerekir; anahtar depoya yazılmaz):
    SUNNAH_API_KEY=... python araclar/hadis_al.py              # kartlarda olup önbellekte olmayanlar
    SUNNAH_API_KEY=... python araclar/hadis_al.py --hepsi      # kartların andığı hepsini yeniden al
    SUNNAH_API_KEY=... python araclar/hadis_al.py bukhari:1    # belirli hadisler
    python araclar/hadis_al.py --liste                         # yalnız eksikleri listele (anahtar gerekmez)

Windows PowerShell'de: $env:SUNNAH_API_KEY = "..." ; python araclar\\hadis_al.py

Kartlar hadislere hadis kartının 'sunnah' alanıyla bağlanır (ör. sunnah: bukhari:3583). Metin, bab ve dereceler API'den olduğu gibi yazılır; elle düzeltilmez.
sunnah.com toplu kopyalamayı yasakladığı için depoya yalnız kartların andığı hadisler girer.
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import sys

import yaml

import korpus
import ortak

BASLIK = """# Kartların andığı hadisler (K-024)
#
# Metin sunnah.com API'sinden araclar/hadis_al.py ile OLDUĞU GİBİ aktarılır; elle yazılmaz ve
# düzeltilmez. Yalnız kartların andığı hadisler (seçki); koleksiyonların tamamı depoya konmaz.
# Kimlik sunnah.com'un 'koleksiyon:numara' biçimidir (ör. bukhari:3583); bağlantısı
# https://sunnah.com/<kimlik>. Dereceler derecelendirenin adıyla birlikte tutulur.
#
# Almak için (API anahtarı gerekir; anahtar depoya yazılmaz):
#   SUNNAH_API_KEY=... python araclar/hadis_al.py

"""


def kart_atiflari() -> dict[str, list[str]]:
    """Kartların andığı hadisler: {'bukhari:1': [kart id, ...]}."""
    kartlar, _ = ortak.kartlari_yukle()
    atif: dict[str, list[str]] = {}
    for k in kartlar:
        for ref in ortak.hadis_atiflari(k):
            atif.setdefault(ref, []).append(k.id)
    return atif


def _sira(ref: str):
    koleksiyon, numara = ref.split(":", 1)
    basamak = "".join(c for c in numara if c.isdigit())
    return (koleksiyon, int(basamak) if basamak else 0, numara)


def onbellegi_yaz(hadisler: dict[str, dict], ust: dict) -> None:
    govde = {**ust, "hadisler": {r: hadisler[r] for r in sorted(hadisler, key=_sira)}}
    metin = yaml.safe_dump(govde, allow_unicode=True, sort_keys=False, width=1_000_000)
    ortak.HADIS_METNI.write_text(BASLIK + metin, encoding="utf-8")


def main() -> int:
    ortak.utf8_cikti()
    ap = argparse.ArgumentParser(description="Kartların andığı hadisleri sunnah.com'dan alır.")
    ap.add_argument("refs", nargs="*", help="Belirli hadisler (koleksiyon:numara)")
    ap.add_argument("--hepsi", action="store_true", help="Önbellekte olanları da yeniden al")
    ap.add_argument("--liste", action="store_true", help="Yalnız eksikleri listele")
    args = ap.parse_args()

    hadisler, ust = ortak.hadis_metni_yukle()
    hadisler = dict(hadisler or {})
    ust = ust or {"kaynak": "sunnah.com", "api": korpus.SUNNAH_API}
    atif = kart_atiflari()
    istenen = list(args.refs) or sorted(atif, key=_sira)
    bozuk = [r for r in istenen if not ortak.SUNNAH_REF.match(r)]
    if bozuk:
        print(f"✗ Geçersiz kimlik: {', '.join(bozuk)} (beklenen koleksiyon:numara, ör. bukhari:1)")
        return 1
    alinacak = istenen if args.hepsi or args.refs else [r for r in istenen if r not in hadisler]
    print(f"Kartların andığı hadis: {len(atif)} · önbellekte: {len(hadisler)} · alınacak: {len(alinacak)}")
    if args.liste or not alinacak:
        for r in alinacak:
            print(f"  {r}  ({', '.join(atif.get(r, ['elle istendi']))})")
        return 0

    anahtar = os.environ.get("SUNNAH_API_KEY")
    if not anahtar:
        print("✗ SUNNAH_API_KEY tanımlı değil. Anahtar github.com/sunnah-com/api üzerinden istenir.")
        return 1
    bulunamayan: list[str] = []
    tarih = dt.date.today().isoformat()
    for i in range(0, len(alinacak), 100):        # API en çok 100 kimlik kabul eder
        parca = alinacak[i:i + 100]
        yanit = korpus.sunnah_api("hadiths/refs", {"refs": ",".join(parca)}, anahtar)
        bulunamayan += yanit.get("missing") or []
        for h in yanit.get("data") or []:
            kayit = korpus.sunnah_kaydi(h)
            kayit["alinma_tarihi"] = tarih
            hadisler[f"{kayit['koleksiyon']}:{kayit['numara']}"] = kayit
    ust["alinma_tarihi"] = tarih
    onbellegi_yaz(hadisler, ust)
    print(f"✓ {len(alinacak) - len(bulunamayan)} hadis yazıldı: {ortak.goreli(ortak.HADIS_METNI)}")
    if bulunamayan:
        print(f"! sunnah.com'da bulunamadı: {', '.join(bulunamayan)} (kimliği kontrol edin)")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
