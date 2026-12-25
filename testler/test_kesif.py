"""Keşif yöntemleri ve aday durumları (küçük, elle kurulmuş bir çizge üzerinde)."""
from __future__ import annotations

import unittest
from pathlib import Path

import yardimci  # noqa: F401  (araclar/ yolunu ekler)

import kesif
import ortak
from cizge import Cizge
from ortak import Baglanti, Kart

TURLER = (ortak.yaml_oku(ortak.BAGLANTI_TURLERI) or {})["turler"]


def kart(kid: str, **veri) -> Kart:
    tur, ad = kid.split(".", 1)
    return Kart(Path(f"kartlar/{tur}/{ad}.yaml"), {"id": kid, "ad": {"tr": ad}, **veri})


def cizge(baglantilar=(), kararlar=None) -> Cizge:
    kartlar = {k.id: k for k in [
        kart("yasa.a", oz={"tr": "Manyetik alanda proton frekansı alanla orantılıdır."}),
        kart("yasa.b", oz={"tr": "Manyetik alanda proton frekansında rezonans soğurma olur."}),
        kart("yasa.c", oz={"tr": "Isı iletimi sıcaklık gradyanıyla orantılıdır."}),
    ]}
    c = Cizge(kartlar=kartlar, kavramlar={"rezonans": {}, "akis": {}},
              baglantilar=[Baglanti(Path("baglantilar/t.yaml"), i, v) for i, v in enumerate(baglantilar)],
              turler=TURLER, kararlar=kararlar or {})
    c.kart_kavram = {
        "yasa.a": {"rezonans": {"eslesme:yasa.kalip"}},
        "yasa.b": {"rezonans": {"eslesme:yasa.kalip"}},
        "yasa.c": {"akis": {"kart"}},
    }
    return c


class KesifTesti(unittest.TestCase):
    def test_ayni_kalip_onerisi(self):
        adaylar = kesif.ortak_kavram(cizge())
        self.assertEqual([a.kimlik for a in adaylar], ["ortak_kavram:yasa.a~yasa.b"])
        self.assertEqual(adaylar[0].tur_onerisi, "ayni_kalip")
        self.assertEqual(adaylar[0].kanit["ortak_kavramlar"], ["rezonans"])

    def test_tur_tanimsizsa_onerilmez(self):
        # Aralarında tanımlı bir bağlantı türü olmayan kartlar için aday çıkmaz.
        c = cizge()
        c.turler = {}
        self.assertEqual(kesif.adaylari_uret(c), [])

    def test_dislanan_turler_onerilmez(self):
        for a in kesif.adaylari_uret(cizge()):
            for t in a.olasi_turler:
                self.assertNotIn(t["tur"], ("ispatlar", "onceden_haber_verir"))

    def test_metin_benzerligi(self):
        adaylar = kesif.metin_benzerligi(cizge(), en_az=0.1)
        kimlikler = [a.kimlik for a in adaylar]
        self.assertIn("metin_benzerligi:yasa.a~yasa.b", kimlikler)
        a = next(a for a in adaylar if a.kimlik == "metin_benzerligi:yasa.a~yasa.b")
        self.assertIn("manye", a.kanit["ortak_terimler"])

    def test_durumlar(self):
        bag = {"kaynak": "yasa.a", "hedef": "yasa.b", "tur": "ayni_kalip", "kuran": "ekip_yorumu",
               "aday": {"kimlik": "ortak_kavram:yasa.a~yasa.b", "yontem": "ortak_kavram"}}
        durum = {a.kimlik: a.durum for a in kesif.adaylari_uret(cizge([bag]))}
        self.assertEqual(durum["ortak_kavram:yasa.a~yasa.b"], "kabul")
        self.assertEqual(durum.get("metin_benzerligi:yasa.a~yasa.b"), "bagli")

        karar = {"metin_benzerligi:yasa.a~yasa.b": {"aday": "metin_benzerligi:yasa.a~yasa.b",
                                                     "karar": "reddedildi", "gerekce": "deneme"}}
        durum = {a.kimlik: a.durum for a in kesif.adaylari_uret(cizge(kararlar=karar))}
        self.assertEqual(durum["metin_benzerligi:yasa.a~yasa.b"], "reddedildi")
        self.assertEqual(durum["ortak_kavram:yasa.a~yasa.b"], "bekliyor")

    def test_ortak_kavram_yalniz_ekip_yorumu_turu_onerir(self):
        # Ortak kavram ancak ekip yorumuna dayanak olabilir (K-037): yalnız metinle kurulabilen tür önerilmez
        c = cizge()
        c.turler = {"metinle": {"kaynak_turleri": ["yasa"], "hedef_turleri": ["yasa"], "kuran_zorunlu": "kaynak_metin"}}
        self.assertEqual(kesif.ortak_kavram(c) + kesif.metin_benzerligi(c, en_az=0.0), [])

    def test_turkce_terimler(self):
        self.assertEqual(kesif.terimler("IŞIK İstanbul'da â"), ["ışık", "istan"])


if __name__ == "__main__":
    unittest.main()
