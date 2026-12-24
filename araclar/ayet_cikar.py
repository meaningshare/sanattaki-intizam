#!/usr/bin/env python3
"""Bir ayeti derlemeden çıkarır: onu kapsayan ayet kartının dosyasını siler.

Kullanım:
    python araclar/ayet_cikar.py 2:44                 # Bakara 44'ü kapsayan kart
    python araclar/ayet_cikar.py bakara.44 91:1-10    # dosya adıyla veya aralıkla, birden çok

Ayet çok ayetlik bir pasajın içindeyse pasajın kartı bütünüyle çıkar (silinen kart ekrana yazılır).
Kartı bir bağlantı kullanıyorsa kart silinmez; önce baglantilar/ altındaki o bağlantı silinmelidir.
Çıkarılan ayetler için ayrı bir liste tutulmaz. Silmeden sonra slayt dosyası kendiliğinden üretilir
(slayt_uret.py --mana); HTML derlemesi bütün silmeler bitince elle yapılır:
    quarto render ciktilar/slaytlar.qmd --to revealjs
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys

import ortak

_ARALIK = re.compile(r"^(\d+):(\d+)(?:-(\d+))?$")


def _aralik(k: ortak.Kart) -> tuple[int, int, int]:
    # Derleme kartının (K-047) kendi aralığı yok; ayeti veçhesinden elle çıkarılır
    a = k.veri.get("ayetler") or {}
    return (k.veri.get("sure") or {}).get("numara"), a.get("baslangic", 0), a.get("bitis", -1)


def bul(ifade: str, kartlar: list[ortak.Kart]) -> list[ortak.Kart]:
    m = _ARALIK.match(ifade.strip())
    if m:
        s, bas = int(m[1]), int(m[2])
        son = int(m[3] or bas)
        return [k for k in kartlar if _aralik(k)[0] == s and _aralik(k)[1] <= son and bas <= _aralik(k)[2]]
    ad = ifade.strip().lower().removeprefix("ayet.").replace(" ", ".")
    return [k for k in kartlar if k.yol.stem == ad]


def main() -> int:
    ortak.utf8_cikti()
    ap = argparse.ArgumentParser(description="Ayeti kapsayan ayet kartını siler.")
    ap.add_argument("ayetler", nargs="+", help="sure:ayet (ör. 2:44, 91:1-10) veya dosya adı (ör. bakara.44)")
    args = ap.parse_args()

    kartlar = [k for k in ortak.kartlari_yukle()[0] if k.tur == "ayet"]
    dosyalar, _ = ortak.baglantilari_yukle()
    kullanan: dict[str, list[str]] = {}
    for yol, liste in dosyalar:
        for i, b in enumerate(liste if isinstance(liste, list) else []):
            if isinstance(b, dict):
                for uc in (b.get("kaynak"), b.get("hedef")):
                    kullanan.setdefault(uc, []).append(f"{ortak.goreli(yol)} #{i + 1}")

    silinecek: list[ortak.Kart] = []
    sorun = False
    for ifade in args.ayetler:
        bulunan = bul(ifade, kartlar)
        if not bulunan:
            print(f"✗ {ifade}: bu ayeti kapsayan kart yok")
            sorun = True
        for k in bulunan:
            if k in silinecek:
                continue
            s, bas, son = _aralik(k)
            etiket = f"{s}:{bas}" + (f"-{son}" if son != bas else "")
            if k.id in kullanan:
                print(f"✗ {etiket} ({ortak.goreli(k.yol)}) silinmedi; bağlantıda kullanılıyor: "
                      f"{', '.join(kullanan[k.id])}. Önce bağlantıyı silin.")
                sorun = True
                continue
            print(f"• {etiket}  {k.ad}  ({ortak.goreli(k.yol)})")
            silinecek.append(k)

    if not silinecek:
        return 1
    for k in silinecek:
        k.yol.unlink()
    print(f"✓ {len(silinecek)} kart silindi.", flush=True)
    if subprocess.run([sys.executable, str(ortak.KOK / "araclar" / "slayt_uret.py"), "--mana"],
                      cwd=ortak.KOK).returncode != 0:
        print("✗ Slayt üretilemedi.")
        return 1
    print("Bütün silmeler bitince HTML'i derleyin: quarto render ciktilar/slaytlar.qmd --to revealjs")
    return 1 if sorun else 0


if __name__ == "__main__":
    sys.exit(main())
