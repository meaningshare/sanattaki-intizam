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


@contextlib.contextmanager
def gecici_depo(degistir=None):
    """Deponun çizge, kart, şema, bağlantı, sözlük ve aday dosyalarının geçici bir kopyası; ortak.py'nin
    yolları bu kopyaya çevrilir. 'degistir(kok)' kopyada değişiklik yapar."""
    eski = {ad: getattr(ortak, ad) for ad in (
        "KOK", "SEMA_DIZINI", "KART_DIZINI", "BAGLANTI_DIZINI", "KAYNAKCA", "BAGLANTI_TURLERI",
        "KAVRAM_DIZINI", "OLGU_DIZINI", "ESMA_DIZINI", "MAKSAD_DIZINI", "ADAY_KARARLARI", "CANLI_DIZINI", "CIZGE_DIZINI")}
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
        ortak.CANLI_DIZINI = kok / "gorseller" / "canli"
        ortak.CIZGE_DIZINI = kok / "cizgeler"
        try:
            yield kok
        finally:
            for ad, deger in eski.items():
                setattr(ortak, ad, deger)
