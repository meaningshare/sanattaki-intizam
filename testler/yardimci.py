"""Testler için ortak yardımcılar.

Çalıştırma (depo kökünden):  python -m unittest discover -s testler -v
"""
from __future__ import annotations

import contextlib
import shutil
import sys
import tempfile
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK / "araclar"))

import ortak  # noqa: E402

AYET_SAYILARI = ortak.AYET_SAYILARI


def sentetik_tanzil(yol: Path, eksik: tuple[int, int] | None = None, cift: tuple[int, int] | None = None,
                    surum: str = "Uthmani, Version 1.1", ozel: dict | None = None) -> Path:
    """Tanzil 'txt-2' biçiminde, Latin harfli sentetik bir Kur'an dosyası (Arapça metin yazmadan
    ayrıştırıcıyı sınamak için). 1:1 = 'b1 b2 b3 b4'; Fâtiha ve Tevbe dışında her surenin
    1. ayeti bu dört kelimeyle başlar."""
    satirlar = []
    for s, n in enumerate(AYET_SAYILARI, 1):
        for a in range(1, n + 1):
            if (s, a) == eksik:
                continue
            if (s, a) == (1, 1):
                metin = "b1 b2 b3 b4"
            elif a == 1 and s != 9:
                metin = f"b1 b2 b3 b4 s{s} a{a}"
            else:
                metin = f"s{s} a{a}"
            if ozel and (s, a) in ozel:
                metin = ozel[(s, a)]
            satirlar.append(f"{s}|{a}|{metin}")
            if (s, a) == cift:
                satirlar.append(f"{s}|{a}|{metin}")
    satirlar += ["", "#" + "=" * 20, f"#  Tanzil Quran Text ({surum})", "#  sentetik test dosyası"]
    yol.write_text("\n".join(satirlar) + "\n", encoding="utf-8")
    return yol


@contextlib.contextmanager
def gecici_depo(degistir=None):
    """Deponun kart, şema, bağlantı, kavram ve aday dosyalarının geçici bir kopyası; ortak.py'nin
    yolları bu kopyaya çevrilir. 'degistir(kok)' kopyada değişiklik yapar."""
    eski = {ad: getattr(ortak, ad) for ad in (
        "KOK", "SEMA_DIZINI", "KART_DIZINI", "BAGLANTI_DIZINI", "KAYNAKCA", "BAGLANTI_TURLERI",
        "KAVRAM_DIZINI", "OLGU_DIZINI", "ESMA_DIZINI", "MAKSAD_DIZINI", "ADAY_KARARLARI", "KURAN_METNI", "MEAL_DIYANET", "HADIS_METNI", "CANLI_DIZINI", "CIZGE_DIZINI",
        "ERISALE_ADRESLERI")}
    with tempfile.TemporaryDirectory() as d:
        kok = Path(d)
        for klasor in ("sema", "kartlar", "baglantilar", "kavramlar", "olgular", "esmalar", "maksadlar", "adaylar", "kaynaklar",
                       "gorseller", "cizgeler"):
            shutil.copytree(KOK / klasor, kok / klasor)
        if degistir:
            degistir(kok)
        ortak.KOK = kok
        ortak.SEMA_DIZINI = kok / "sema"
        ortak.KART_DIZINI = kok / "kartlar"
        ortak.BAGLANTI_DIZINI = kok / "baglantilar"
        ortak.KAYNAKCA = kok / "kaynaklar" / "kaynakca.bib"
        ortak.BAGLANTI_TURLERI = kok / "sema" / "baglanti_turleri.yaml"
        ortak.KAVRAM_DIZINI = kok / "kavramlar"
        ortak.OLGU_DIZINI = kok / "olgular"
        ortak.ESMA_DIZINI = kok / "esmalar"
        ortak.MAKSAD_DIZINI = kok / "maksadlar"
        ortak.ADAY_KARARLARI = kok / "adaylar" / "kararlar.yaml"
        ortak.KURAN_METNI = kok / "kaynaklar" / "kuran-metni.yaml"
        ortak.MEAL_DIYANET = kok / "kaynaklar" / "meal-diyanet.yaml"
        ortak.HADIS_METNI = kok / "kaynaklar" / "hadis-metni.yaml"
        ortak.CANLI_DIZINI = kok / "gorseller" / "canli"
        ortak.CIZGE_DIZINI = kok / "cizgeler"
        ortak.ERISALE_ADRESLERI = kok / "kaynaklar" / "erisale-adresleri.yaml"
        try:
            yield kok
        finally:
            for ad, deger in eski.items():
                setattr(ortak, ad, deger)


def sentetik_hadis(koleksiyon: str, numara: str, govde: str = "deneme metni") -> dict:
    """sunnah.com API'sinin hadis nesnesi biçiminde sentetik bir kayıt (Latin harfli)."""
    return {
        "collection": koleksiyon, "bookNumber": "1", "chapterId": "1.00", "hadithNumber": numara,
        "hadith": [
            {"lang": "en", "chapterNumber": "1", "chapterTitle": "Bab", "urn": 10, "body": f"EN {govde}",
             "grades": [{"graded_by": "Hakem", "grade": "Sahih"}]},
            {"lang": "ar", "chapterNumber": "1", "chapterTitle": "Bab", "urn": 20, "body": f"AR {govde}",
             "grades": []},
        ],
    }


def ozetsiz_kayit(dizin: Path) -> Path:
    """Korpus kaydının sha256 özetleri boşaltılmış kopyası: sentetik korpus dosyalarıyla yapılan
    derleme testleri, gerçek dosyaların sabitlenmiş özetine takılmasın."""
    import re
    yol = dizin / "korpuslar.yaml"
    metin = (KOK / "kaynaklar" / "korpuslar.yaml").read_text(encoding="utf-8")
    yol.write_text(re.sub(r"^(    sha256:).*$", r"\1 null", metin, flags=re.M), encoding="utf-8")
    return yol
