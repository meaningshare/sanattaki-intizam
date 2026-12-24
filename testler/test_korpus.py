"""Korpus ayrıştırıcıları: Tanzil txt-2, besmele konumu, harf iskeleti, Quranic Arabic Corpus."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from yardimci import sentetik_tanzil

import korpus
import ortak


class TanzilTesti(unittest.TestCase):
    def setUp(self):
        self.dizin = tempfile.TemporaryDirectory()
        self.yol = Path(self.dizin.name) / "quran-uthmani.txt"

    def tearDown(self):
        self.dizin.cleanup()

    def test_tam_dosya(self):
        km = korpus.tanzil_oku(sentetik_tanzil(self.yol))
        self.assertEqual(len(km.ayetler), 6236)
        self.assertEqual(km.surum, "Uthmani, Version 1.1")
        self.assertEqual(km.ayetler[(2, 2)], "s2 a2")
        self.assertTrue(any("sentetik" in s for s in km.ust_bilgi))

    def test_besmele_konumu(self):
        km = korpus.tanzil_oku(sentetik_tanzil(self.yol))
        ofset = korpus.besmele_ofsetleri(km.ayetler)
        self.assertEqual(len(ofset), 112)               # 114 sure − Fâtiha − Tevbe
        self.assertNotIn((1, 1), ofset)
        self.assertNotIn((9, 1), ofset)
        self.assertEqual(km.ayetler[(2, 1)][ofset[(2, 1)]:], "s2 a1")

    def test_eksik_ayet(self):
        with self.assertRaisesRegex(ValueError, "ayet sayıları tutmuyor"):
            korpus.tanzil_oku(sentetik_tanzil(self.yol, eksik=(2, 255)))

    def test_tekrarlanan_ayet(self):
        with self.assertRaisesRegex(ValueError, "iki kez"):
            korpus.tanzil_oku(sentetik_tanzil(self.yol, cift=(3, 1)))

    def test_hata_sayfasi(self):
        self.yol.write_text("<html><body>Service unavailable</body></html>\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            korpus.tanzil_oku(self.yol)


class IskeletTesti(unittest.TestCase):
    """Önbellekteki (quran.ai) gerçek ayetler üzerinde: iskelette hareke kalmaz, işlem kararlıdır."""

    @classmethod
    def setUpClass(cls):
        cls.kuran, _ = ortak.kuran_metni_yukle()

    def test_hareke_kalmaz(self):
        for anahtar, metin in self.kuran.items():
            isk = korpus.iskelet(metin)
            self.assertFalse(any("ً" <= ch <= "ٟ" or ch == "ٰ" for ch in isk), anahtar)
            self.assertEqual(korpus.iskelet(isk), isk, anahtar)

    def test_esitlik(self):
        metin = next(iter(self.kuran.values()))
        self.assertTrue(korpus.iskelet_esit(metin, korpus.iskelet(metin)))
        self.assertFalse(korpus.iskelet_esit(metin, metin + metin))


class QacTesti(unittest.TestCase):
    def test_ayristirma(self):
        with tempfile.TemporaryDirectory() as d:
            yol = Path(d) / "qac.txt"
            yol.write_text(
                "# Sentetik test dosyası (version 0.4)\n"
                "LOCATION\tFORM\tTAG\tFEATURES\n"
                "(1:2:3:1)\twa\tCONJ\tPREFIX|w:CONJ+\n"
                "(1:2:3:2)\tqawol\tN\tSTEM|POS:N|LEM:qawol|ROOT:qwl|M|NOM\n",
                encoding="utf-8")
            parcalar = list(korpus.qac_oku(yol))
            self.assertEqual(korpus.qac_surum(yol), "0.4")
        self.assertEqual(len(parcalar), 2)
        p = parcalar[1]
        self.assertEqual((p.sure, p.ayet, p.kelime, p.parca), (1, 2, 3, 2))
        self.assertEqual((p.tip, p.pos, p.lemma, p.kok), ("STEM", "N", "qawol", "qwl"))
        self.assertIsNone(parcalar[0].kok)
        self.assertEqual(korpus.bw_harfler("qwl"), "قول")

    def test_bozuk_satir(self):
        with tempfile.TemporaryDirectory() as d:
            yol = Path(d) / "qac.txt"
            yol.write_text("1:1:1:1 bi P\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                list(korpus.qac_oku(yol))


class KayitTesti(unittest.TestCase):
    def test_kayit(self):
        kayit = korpus.kayit_oku()
        for ad, t in kayit.items():
            for alan in ("baslik", "tur", "edinim", "dosya", "bicim", "lisans", "atif", "yayin"):
                self.assertIn(alan, t, f"{ad}: '{alan}' eksik")
            self.assertIn(t["edinim"], ("otomatik", "elle", "depoda", "api"))
            self.assertIn(t["yayin"], ("evet", "hayir"))
            if t["edinim"] == "otomatik":
                self.assertTrue(t.get("url"), ad)


if __name__ == "__main__":
    unittest.main()
