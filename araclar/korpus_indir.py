#!/usr/bin/env python3
"""Korpus kaydındaki kaynakları indirir ve doğrular (K-022).

Kullanım:
    python araclar/korpus_indir.py               # eksikleri indir, hepsini doğrula
    python araclar/korpus_indir.py --kontrol     # indirme yok; var olanları doğrula
    python araclar/korpus_indir.py --yeniden     # var olanları da yeniden indir
    python araclar/korpus_indir.py --guncelle    # özet farklıysa kayda yaz (kaynak bilerek değişti)
    python araclar/korpus_indir.py --yalniz tanzil-uthmani

Kayıt: kaynaklar/korpuslar.yaml. Dosyalar veri/korpus/<ad>/ altına iner (NIZAM_VERI varsa onun
altına). Her indirilen dosya biçim ayrıştırıcısından geçirilir (ör. Tanzil: 6236 ayet) ve sha256
özeti kayıttakiyle karşılaştırılır. Özet tutmazsa betik durur: kaynak değişmiştir, değişiklik
elle incelenmeden veritabanına girmez.

Çıkış kodu: 1 → indirilemeyen 'otomatik' korpus, bozuk dosya veya tutmayan özet.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

import korpus
import ortak

AJAN = "sanattaki-intizam/1.0 (+https://github.com/meaningshare/sanattaki-intizam)"
CI = os.environ.get("GITHUB_ACTIONS") == "true"


def _ci(tur: str, mesaj: str) -> None:
    """GitHub Actions'ta açıklama (notice/warning/error) olarak da yaz."""
    if CI:
        print(f"::{tur} title=Korpus::{mesaj}")


def bicimi_denetle(tanim: dict, yol: Path) -> str | None:
    """Dosyayı biçim ayrıştırıcısından geçirir; sürüm bilgisini döndürür."""
    bicim = tanim.get("bicim")
    if bicim == "tanzil_txt2":
        return korpus.tanzil_oku(yol, bos_izinli=tanim.get("tur") == "meal").surum
    if bicim == "qac_04":
        sayi = sum(1 for _ in korpus.qac_oku(yol))
        if sayi < 100_000:
            raise ValueError(f"{yol.name}: yalnız {sayi} parça var (beklenen ~128 bin)")
        return korpus.qac_surum(yol)
    if bicim == "kuran_metni_yaml":
        _, ust = ortak.kuran_metni_yukle(yol)
        return ust.get("baski")
    if bicim == "meal_yaml":
        _, ust = ortak.meal_yukle(yol)
        return ust.get("baski")
    if bicim == "hadis_yaml":
        hadisler, ust = ortak.hadis_metni_yukle(yol)
        return f"{len(hadisler or {})} hadis"
    if bicim == "sunnah_jsonl":
        sayi = sum(1 for _ in korpus.sunnah_dizini_oku(yol))
        return f"{sayi:,} hadis"
    return None


def sunnah_indir(ad: str, tanim: dict, args) -> bool:
    """sunnah.com koleksiyonlarını API'den sayfa sayfa indirir: <dizin>/<koleksiyon>.jsonl
    (her satır API'nin hadis nesnesi, olduğu gibi). Anahtar yoksa atlar (isteğe bağlı korpus)."""
    degisken = tanim.get("anahtar_degiskeni", "SUNNAH_API_KEY")
    anahtar = os.environ.get(degisken)
    dizin = korpus.dosya_yolu(ad, tanim)
    if not anahtar:
        print(f"    atlandı: {degisken} tanımlı değil (anahtar github.com/sunnah-com/api üzerinden istenir)")
        return True
    if args.kontrol:
        return True
    dizin.mkdir(parents=True, exist_ok=True)
    ozet = {}
    for koleksiyon in tanim.get("koleksiyonlar") or []:
        hedef = dizin / f"{koleksiyon}.jsonl"
        if hedef.exists() and not args.yeniden:
            print(f"    var: {koleksiyon}")
            continue
        kayitlar, sayfa, toplam = [], 1, None
        try:
            while sayfa:
                yanit = korpus.sunnah_api("hadiths", {"collection": koleksiyon, "limit": 100, "page": sayfa}, anahtar)
                kayitlar.extend(yanit.get("data") or [])
                toplam = yanit.get("total", toplam)
                sayfa = yanit.get("next")
                time.sleep(args.bekleme)
        except Exception as h:
            print(f"    ✗ {koleksiyon}: {h}")
            _ci("error", f"{ad}/{koleksiyon}: {h}")
            return False
        if toplam is not None and len(kayitlar) != toplam:
            print(f"    ✗ {koleksiyon}: {len(kayitlar)} hadis geldi, API {toplam} diyor")
            return False
        gecici = hedef.with_suffix(".jsonl.yeni")
        with open(gecici, "w", encoding="utf-8") as f:
            for h in kayitlar:
                f.write(json.dumps(h, ensure_ascii=False) + "\n")
        gecici.replace(hedef)
        ozet[koleksiyon] = {"hadis": len(kayitlar), "sha256": korpus.sha256(hedef)}
        print(f"    indirildi: {koleksiyon} ({len(kayitlar):,} hadis)")
    if ozet:
        manifest = dizin.parent / "edinim.json"
        eski = json.loads(manifest.read_text(encoding="utf-8")) if manifest.exists() else {}
        eski.setdefault("koleksiyonlar", {}).update(ozet)
        eski.update({"korpus": ad, "api": tanim.get("url"),
                     "indirme": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")})
        manifest.write_text(json.dumps(eski, ensure_ascii=False, indent=2), encoding="utf-8")
    return True


def indir(url: str, hedef: Path, deneme: int = 3) -> None:
    son_hata: Exception | None = None
    for i in range(deneme):
        try:
            istek = urllib.request.Request(url, headers={"User-Agent": AJAN})
            with urllib.request.urlopen(istek, timeout=90) as yanit:
                veri = yanit.read()
            if not veri:
                raise OSError("boş yanıt")
            hedef.write_bytes(veri)
            return
        except Exception as h:  # ağ, TLS, HTTP
            son_hata = h
            time.sleep(2 * (i + 1))
    raise OSError(f"{url}: {son_hata}")


def kayda_ozet_yaz(ad: str, ozet: str) -> None:
    """kaynaklar/korpuslar.yaml içinde yalnız bu korpusun 'sha256:' satırını değiştirir
    (yorumlar ve düzen korunur)."""
    satirlar = korpus.KORPUS_KAYDI.read_text(encoding="utf-8").splitlines(keepends=True)
    icinde = False
    for i, s in enumerate(satirlar):
        if re.match(rf"^  {re.escape(ad)}:\s*$", s):
            icinde = True
            continue
        if icinde and re.match(r"^  \S", s):
            break
        if icinde and re.match(r"^    sha256:", s):
            satirlar[i] = f"    sha256: {ozet}\n"
            korpus.KORPUS_KAYDI.write_text("".join(satirlar), encoding="utf-8")
            return
    raise ValueError(f"{ad}: kayıtta 'sha256:' satırı bulunamadı")


def isle(ad: str, tanim: dict, args) -> bool:
    edinim = tanim.get("edinim")
    yol = korpus.dosya_yolu(ad, tanim)
    yer = ortak.goreli(yol) if yol.is_relative_to(ortak.KOK) else str(yol)
    print(f"• {ad} ({edinim})")

    if edinim == "api":
        if not sunnah_indir(ad, tanim, args):
            return False
        if not yol.exists() or not any(yol.glob("*.jsonl")):
            return True
        try:
            print(f"    tamam: {yer} ({bicimi_denetle(tanim, yol)})")
            return True
        except ValueError as h:
            print(f"    ✗ biçim hatası: {h}")
            return False

    if edinim == "otomatik" and (args.yeniden or not yol.exists()):
        if args.kontrol:
            print(f"    yok: {yer} (indirmek için --kontrol olmadan çalıştırın)")
            return False
        yol.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=yol.parent) as gecici:
            gecici_yol = Path(gecici) / yol.name
            hatalar = []
            for url in [tanim.get("url"), tanim.get("yedek_url")]:
                if not url:
                    continue
                try:
                    indir(url, gecici_yol)
                    bicimi_denetle(tanim, gecici_yol)
                    print(f"    indirildi: {url}")
                    break
                except Exception as h:
                    hatalar.append(str(h))
            else:
                print(f"    ✗ indirilemedi: {' | '.join(hatalar)}")
                _ci("error", f"{ad} indirilemedi: {hatalar[-1] if hatalar else '?'}")
                return False
            gecici_yol.replace(yol)
        (yol.parent / "edinim.json").write_text(json.dumps({
            "korpus": ad, "url": url, "indirme": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            "sha256": korpus.sha256(yol), "bayt": yol.stat().st_size,
        }, ensure_ascii=False, indent=2), encoding="utf-8")

    if not yol.exists():
        if edinim == "elle":
            print(f"    yok (isteğe bağlı): bir kez {tanim.get('url')} adresinden indirilip {yer} olarak konur")
            return True
        print(f"    ✗ dosya yok: {yer}")
        return False

    try:
        surum = bicimi_denetle(tanim, yol)
    except ValueError as h:
        print(f"    ✗ biçim hatası: {h}")
        _ci("error", f"{ad}: {h}")
        return False

    if edinim == "depoda":
        print(f"    tamam: {yer}" + (f" (sürüm: {surum})" if surum else ""))
        return True

    ozet, beklenen = korpus.sha256(yol), tanim.get("sha256")
    bilgi = f"{yer}, {yol.stat().st_size:,} bayt" + (f", sürüm: {surum}" if surum else "")
    if beklenen and ozet == beklenen:
        print(f"    tamam: {bilgi}; sha256 sabitlenen özetle aynı")
        return True
    if beklenen and not args.guncelle:
        print(f"    ✗ sha256 tutmuyor: kayıtta {beklenen}, dosyada {ozet}. Kaynak değişmiş olabilir; "
              f"farkı inceleyin, bilerek kabul ediyorsanız --guncelle ile kayda yazın.")
        _ci("error", f"{ad}: sha256 kayıttakiyle tutmuyor ({ozet})")
        return False
    if args.guncelle:
        kayda_ozet_yaz(ad, ozet)
        print(f"    tamam: {bilgi}; sha256 kayda yazıldı: {ozet}")
        return True
    print(f"    tamam: {bilgi}; sha256 henüz sabitlenmedi: {ozet} "
          f"(kaynaklar/korpuslar.yaml'a yazmak için --guncelle)")
    _ci("notice", f"{ad} sha256 sabitlenmedi: {ozet}")
    return True


def main() -> int:
    ortak.utf8_cikti()
    ap = argparse.ArgumentParser(description="Korpusları indirir ve doğrular.")
    ap.add_argument("--kontrol", action="store_true", help="İndirme yapma; yalnız doğrula")
    ap.add_argument("--yeniden", action="store_true", help="Var olan dosyaları da yeniden indir")
    ap.add_argument("--guncelle", action="store_true", help="Tutmayan veya boş özeti kayda yaz")
    ap.add_argument("--yalniz", help="Virgülle ayrılmış korpus adları")
    ap.add_argument("--bekleme", type=float, default=0.5, help="API istekleri arası bekleme (sn)")
    ap.add_argument("--yayin", action="store_true",
                    help="Yayımlanmayan korpuslardaki sorunlar uyarı sayılır (GitHub derlemesi)")
    args = ap.parse_args()

    kayit = korpus.kayit_oku()
    secilen = args.yalniz.split(",") if args.yalniz else list(kayit)
    bilinmeyen = [a for a in secilen if a not in kayit]
    if bilinmeyen:
        print(f"Kayıtta olmayan korpus: {', '.join(bilinmeyen)}")
        return 1
    print(f"Korpus dizini: {korpus.veri_koku() / 'korpus'}")
    sonuc = []
    for ad in secilen:
        tamam = isle(ad, kayit[ad], args)
        if not tamam and args.yayin and kayit[ad].get("yayin") != "evet":
            print("    (yayımlanmayan korpus; derleme durmaz)")
            _ci("warning", f"{ad} hazırlanamadı (yayımlanmayan korpus)")
            tamam = True
        sonuc.append(tamam)
    print("✓ Korpuslar hazır." if all(sonuc) else "✗ Sorun var; yukarıya bakın.")
    return 0 if all(sonuc) else 1


if __name__ == "__main__":
    sys.exit(main())
