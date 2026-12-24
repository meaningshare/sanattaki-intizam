"""Hadis (sunnah.com, K-024), Diyanet meali (K-025) ve ayet → hadis bağlantısı (K-026, K-047)."""
from __future__ import annotations

import io
import json
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from yardimci import KOK, gecici_depo, ozetsiz_kayit, sentetik_hadis, sentetik_tanzil

import dogrula
import hadis_al
import korpus
import korpus_indir
import ortak


def _ekle(yol: Path, metin: str) -> None:
    yol.write_text(yol.read_text(encoding="utf-8") + metin, encoding="utf-8")


HADIS_KARTI = "kartlar/hadis/su.yaml"


def _sunnah(ref: str):
    """Bütün hadis kartlarının misâl kimliklerini (K-062) siler, Su kartına tek bir 'sunnah' kimliği yazar."""
    def degistir(k: Path) -> None:
        for kart in (k / "kartlar/hadis").glob("*.yaml"):
            kart.write_text(re.sub(r", sunnah: \[[^\]]*\]", "", kart.read_text(encoding="utf-8")), encoding="utf-8")
        yol = k / HADIS_KARTI
        yol.write_text(yol.read_text(encoding="utf-8") + f"sunnah: '{ref}'\n", encoding="utf-8")
    return degistir


class SunnahTesti(unittest.TestCase):
    def test_kayit_donusumu(self):
        k = korpus.sunnah_kaydi(sentetik_hadis("bukhari", "7"))
        self.assertEqual((k["koleksiyon"], k["numara"], k["kitap_no"]), ("bukhari", "7", "1"))
        self.assertEqual((k["arapca"], k["ingilizce"]), ("AR deneme metni", "EN deneme metni"))
        self.assertEqual(k["dereceler"], [{"dil": "en", "derecelendiren": "Hakem", "derece": "Sahih"}])
        self.assertEqual(k["url"], "https://sunnah.com/bukhari:7")

    def test_koleksiyon_indirme_sayfalama(self):
        sayfalar = {1: {"data": [sentetik_hadis("bukhari", str(i)) for i in (1, 2)], "total": 3, "next": 2},
                    2: {"data": [sentetik_hadis("bukhari", "3")], "total": 3, "next": None}}
        istekler = []

        def sahte(yol, parametreler, anahtar):
            istekler.append((yol, parametreler["collection"], parametreler["page"]))
            return sayfalar[parametreler["page"]]

        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, {"NIZAM_VERI": d, "SUNNAH_API_KEY": "x"}), \
                mock.patch.object(korpus, "sunnah_api", sahte), redirect_stdout(io.StringIO()):
            tanim = {"koleksiyonlar": ["bukhari"], "dosya": "koleksiyonlar", "edinim": "api"}
            args = SimpleNamespace(kontrol=False, yeniden=False, bekleme=0)
            self.assertTrue(korpus_indir.sunnah_indir("sunnah-com", tanim, args))
            dizin = Path(d) / "korpus/sunnah-com/koleksiyonlar"
            kayitlar = list(korpus.sunnah_dizini_oku(dizin))
        self.assertEqual(istekler, [("hadiths", "bukhari", 1), ("hadiths", "bukhari", 2)])
        self.assertEqual([k["numara"] for k in kayitlar], ["1", "2", "3"])

    def test_anahtar_yoksa_atlar(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, {"NIZAM_VERI": d}, clear=False), \
                redirect_stdout(io.StringIO()) as cikti:
            os.environ.pop("SUNNAH_API_KEY", None)
            tanim = {"koleksiyonlar": ["bukhari"], "dosya": "koleksiyonlar", "edinim": "api"}
            self.assertTrue(korpus_indir.sunnah_indir("sunnah-com", tanim,
                                                      SimpleNamespace(kontrol=False, yeniden=False, bekleme=0)))
        self.assertIn("atlandı", cikti.getvalue())

    def test_hadis_al_ve_dogrulama(self):
        def sahte(yol, parametreler, anahtar):
            self.assertEqual(yol, "hadiths/refs")
            return {"count": 1, "missing": [], "data": [sentetik_hadis("bukhari", "1")]}

        with gecici_depo(_sunnah("bukhari:1")):
            r = dogrula.dogrula()
            self.assertEqual(r.hatalar, [])
            self.assertEqual(r.hadis_eksik, [("bukhari:1", "hadis.su")])
            with mock.patch.dict(os.environ, {"SUNNAH_API_KEY": "x"}), mock.patch.object(korpus, "sunnah_api", sahte), \
                    mock.patch.object(sys, "argv", ["hadis_al.py"]), redirect_stdout(io.StringIO()):
                self.assertEqual(hadis_al.main(), 0)
            hadisler, ust = ortak.hadis_metni_yukle()
            self.assertEqual(hadisler["bukhari:1"]["ingilizce"], "EN deneme metni")
            self.assertEqual(ust["kaynak"], "sunnah.com")
            self.assertEqual(dogrula.dogrula().hadis_eksik, [])

    def test_misal_kimlikleri(self):
        # K-062: tema kartında misâl yerlerinin kimlikleri karta sayılır; koleksiyon denetlenir
        kart = next(k for k in ortak.kartlari_yukle()[0] if k.id == "hadis.su")
        refs = ortak.hadis_atiflari(kart)
        self.assertIn("bukhari:3572", refs)
        self.assertEqual(len(refs), len(set(refs)))

        def bozuk(k: Path) -> None:
            yol = k / HADIS_KARTI
            yol.write_text(yol.read_text(encoding="utf-8").replace("bukhari:3572", "boyleyok:3572", 1), encoding="utf-8")
        with gecici_depo(bozuk):
            hatalar = dogrula.dogrula().hatalar
        self.assertTrue(any("boyleyok" in h for h in hatalar), hatalar)

    def test_bilinmeyen_koleksiyon(self):
        with gecici_depo(_sunnah("boyleyok:1")):
            hatalar = dogrula.dogrula().hatalar
        self.assertTrue(any("boyleyok" in h for h in hatalar), hatalar)


class MealTesti(unittest.TestCase):
    def test_onbellek_tam(self):
        meal, ust = ortak.meal_yukle()
        kuran, _ = ortak.kuran_metni_yukle()
        self.assertEqual(set(meal), set(kuran))
        self.assertEqual(ust["baski"], "tr-diyanet")
        self.assertEqual(dogrula.dogrula().meal_eksik, [])

    def test_grup_metni_bir_kez(self):
        self.assertEqual(ortak.aralik_metni(["a", "a", "b", "b", "a"]), "a b a")

    def test_bos_ceviri_satiri(self):
        with tempfile.TemporaryDirectory() as d:
            yol = sentetik_tanzil(Path(d) / "t.txt", ozel={(2, 3): ""})
            with self.assertRaises(ValueError):
                korpus.tanzil_oku(yol)
            self.assertEqual(korpus.tanzil_oku(yol, bos_izinli=True).ayetler[(2, 3)], "")


class AnlatirTesti(unittest.TestCase):
    BAG = ("\n- kaynak: ayet.mulk.3-4\n  hedef: hadis.agaclar\n  tur: anlatir\n"
           "  kuran: {kuran}\n  dayanak: {dayanak}\n  guven: orta\n  onaylar: []\n")

    def test_ekip_yorumu_olmaz(self):
        with gecici_depo(lambda k: _ekle(k / "baglantilar/pilot-mr.yaml", self.BAG.format(kuran="ekip_yorumu", dayanak="null"))):
            hatalar = dogrula.dogrula().hatalar
        self.assertTrue(any("anlatir" in h and "klasik_tefsir" in h for h in hatalar), hatalar)

    def test_atif_tutarliligi(self):
        with gecici_depo(lambda k: _ekle(k / "baglantilar/pilot-mr.yaml",
                                         self.BAG.format(kuran="klasik_tefsir", dayanak="deneme"))):
            r = dogrula.dogrula()
        self.assertEqual(r.hatalar, [])
        self.assertTrue(any("kuran_atiflari" in u for u in r.uyarilar), r.uyarilar)


class VeritabaniTesti(unittest.TestCase):
    def _derle(self, veri: Path, cikti: Path, *ek: str):
        ortam = {**os.environ, "NIZAM_VERI": str(veri), "PYTHONUTF8": "1",
                 "NIZAM_KORPUS_KAYDI": str(ozetsiz_kayit(veri.parent))}
        ortam.pop("GITHUB_ACTIONS", None)
        return subprocess.run([sys.executable, str(KOK / "araclar/vt_derle.py"), "--cikti", str(cikti), *ek],
                              cwd=KOK, env=ortam, capture_output=True, text=True)

    def test_meal_ve_karsilastirma(self):
        meal, _ = ortak.meal_yukle()
        with tempfile.TemporaryDirectory() as d:
            veri = Path(d) / "veri"
            (veri / "korpus/tanzil-uthmani").mkdir(parents=True)
            (veri / "korpus/tanzil-tr-diyanet").mkdir(parents=True)
            sentetik_tanzil(veri / "korpus/tanzil-uthmani/quran-uthmani.txt")
            # Tam meal yerine sentetik dosya; kart ayetlerinin biri dışında hepsi quran.ai seçkisiyle aynı
            ozel = dict(meal)
            ozel[(67, 3)] = "farklı bir çeviri"
            sentetik_tanzil(veri / "korpus/tanzil-tr-diyanet/tr.diyanet.txt", ozel=ozel)
            n = len(meal)   # kart ayetlerinin Diyanet seçkisi (kaynaklar/meal-diyanet.yaml)
            for ek, meal_satiri in (((), n + 6236), (("--yayin",), n)):
                cikti = Path(d) / ("y" if ek else "t") / "nizam.db"
                sonuc = self._derle(veri, cikti, "--tam", *ek)
                self.assertEqual(sonuc.returncode, 0, sonuc.stdout + sonuc.stderr)
                db = sqlite3.connect(cikti)
                self.assertEqual(db.execute("SELECT COUNT(*) FROM meal").fetchone()[0], meal_satiri)
                self.assertEqual(db.execute(
                    "SELECT COUNT(*), SUM(esit) FROM capraz_denetim WHERE tur = 'meal'").fetchone(), (n, n - 1))
                self.assertEqual(db.execute("SELECT COUNT(*) FROM meal_ara WHERE meal_ara MATCH 'yörüngeler'"
                                            ).fetchone()[0] >= 2, True)
                db.close()


if __name__ == "__main__":
    unittest.main()


class ArapcaVurguTesti(unittest.TestCase):
    """K-027: vurgular Diyanet mealinde ve Arapça metinde aynı renkle."""

    def test_kelime_bolme(self):
        parcalar = ortak.arapca_kelimeler("a b ۚ c")
        self.assertEqual(parcalar, [("a", None), ("b", None), ("ۚ", None), ("c", None)])
        kuran, _ = ortak.kuran_metni_yukle()
        kelimeler = ortak.arapca_kelimeler(kuran[(56, 75)])
        self.assertIsNone(kelimeler[0][1])          # baştaki işaret sayılmaz
        self.assertEqual([n for _, n in kelimeler[1:]], [1, 2, 3, 4])

    def test_renk_haritasi(self):
        renk = ortak.arapca_renkleri([{"meal": "a", "arapca": ["51:1:1-2"]}, {"meal": "b", "arapca": ["51:2:1"]}])
        self.assertEqual(renk, {(51, 1, 1): 0, (51, 1, 2): 0, (51, 2, 1): 1})

    def test_butun_kartlarin_vurgusu_gecerli(self):
        r = dogrula.dogrula()
        self.assertEqual([h for h in r.hatalar if "vurgu" in h], [])
        for k in r.kartlar:
            if k.tur == "ayet":
                self.assertEqual(k.veri["meal"], {"kaynak": "tr-diyanet"}, k.id)
                self.assertTrue(all(v.get("arapca") for v in ortak.vurgu_ogeleri(k.veri.get("vurgu"))), k.id)

    def _kart_degistir(self, eski, yeni):
        def degistir(kok):
            yol = kok / "kartlar/ayet/tin.1-4.yaml"
            yol.write_text(yol.read_text(encoding="utf-8").replace(eski, yeni), encoding="utf-8")
        with gecici_depo(degistir):
            return dogrula.dogrula().hatalar

    def test_aralik_disi_kelime(self):
        hatalar = self._kart_degistir("arapca: ['95:1:1']", "arapca: ['96:1:1']")
        self.assertTrue(any("kartın ayetlerinde değil" in h for h in hatalar), hatalar)

    def test_fazla_kelime(self):
        hatalar = self._kart_degistir("arapca: ['95:1:1']", "arapca: ['95:1:1-9']")
        self.assertTrue(any("kelime var" in h for h in hatalar), hatalar)

    def test_cakisan_kelime(self):
        hatalar = self._kart_degistir("arapca: ['95:1:2']", "arapca: ['95:1:1']")
        self.assertTrue(any("iki vurguda" in h for h in hatalar), hatalar)

    def test_mealde_olmayan_vurgu(self):
        hatalar = self._kart_degistir("meal: 'zeytine'", "meal: 'zeytinlere'")
        self.assertTrue(any("zeytinlere" in h for h in hatalar), hatalar)

    def test_baska_meal_yazilamaz(self):
        hatalar = self._kart_degistir("  kaynak: tr-diyanet", "  kaynak: calisma_meali")
        self.assertTrue(any("meal" in h for h in hatalar), hatalar)
