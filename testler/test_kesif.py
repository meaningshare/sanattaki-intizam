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
        kart("ayet.x.1", oz={"tr": "Göğe bakmaya davet."}),
        kart("ayet.y.2", oz={"tr": "Göğe ve yere bakmaya davet."}),
    ]}
    c = Cizge(kartlar=kartlar, kavramlar={"rezonans": {}, "gok": {}},
              baglantilar=[Baglanti(Path("baglantilar/t.yaml"), i, v) for i, v in enumerate(baglantilar)],
              turler=TURLER, kararlar=kararlar or {})
    c.kart_kavram = {
        "yasa.a": {"rezonans": {"eslesme:yasa.kalip"}},
        "yasa.b": {"rezonans": {"eslesme:yasa.kalip"}},
        "ayet.x.1": {"gok": {"eslesme:ayet.konu"}},
        "ayet.y.2": {"gok": {"eslesme:ayet.konu"}},
    }
    return c


class KesifTesti(unittest.TestCase):
    def test_ayni_kalip_onerisi(self):
        adaylar = kesif.ortak_kavram(cizge())
        self.assertEqual([a.kimlik for a in adaylar], ["ortak_kavram:yasa.a~yasa.b"])
        self.assertEqual(adaylar[0].tur_onerisi, "ayni_kalip")
        self.assertEqual(adaylar[0].kanit["ortak_kavramlar"], ["rezonans"])

    def test_baglanamaz_cift_onerilmez(self):
        # İki ayet arasında tanımlı bağlantı türü yok: ortak kavrama rağmen aday çıkmaz.
        adaylar = kesif.ortak_kavram(cizge())
        self.assertFalse(any(a.a.startswith("ayet.") and a.b.startswith("ayet.") for a in adaylar))
        for a in kesif.metin_benzerligi(cizge(), en_az=0.0):
            self.assertTrue(a.olasi_turler)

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

    def test_ortak_ayet_anlatir(self):
        c = cizge()
        c.kartlar["hadis.m"] = kart("hadis.m", oz={"tr": "Deneme hadisi."})
        c.kart_ayet = {"ayet.x.1": [(34, 12, "kart")], "hadis.m": [(34, 12, "atif"), (21, 81, "atif")],
                       "ayet.y.2": [(34, 12, "kart")]}
        adaylar = kesif.ortak_ayet(c)
        self.assertEqual(sorted(a.kimlik for a in adaylar),
                         ["ortak_ayet:ayet.x.1~hadis.m", "ortak_ayet:ayet.y.2~hadis.m"])
        self.assertTrue(all(a.tur_onerisi == "anlatir" for a in adaylar))
        self.assertEqual(adaylar[0].kanit["ortak_ayetler"], ["34:12"])

    def test_kavram_ortakligi_yalniz_ekip_yorumu_turu_onerir(self):
        # Ortak kavram, ayet → hadis 'anlatir' bağına dayanak olamaz (yalnız metin ya da tefsir, K-026).
        # Bu çift kavramdan önerilmez (K-037).
        c = cizge()
        c.kartlar["hadis.m"] = kart("hadis.m", oz={"tr": "Göğe bakmaya davet eden hadis."})
        c.kart_kavram["hadis.m"] = {"gok": {"kart"}}
        for a in kesif.ortak_kavram(c) + kesif.metin_benzerligi(c, en_az=0.0):
            self.assertNotEqual({a.a.split(".")[0], a.b.split(".")[0]}, {"ayet", "hadis"}, a.kimlik)
            self.assertTrue(all(t["ekip_yorumu_olur"] for t in a.olasi_turler), a.kimlik)
        # Metin kanıtına dayanan ortak_ayet yöntemi 'anlatir'i önermeye devam eder.
        c.kart_ayet = {"ayet.x.1": [(34, 12, "kart")], "hadis.m": [(34, 12, "atif")]}
        self.assertEqual([a.tur_onerisi for a in kesif.ortak_ayet(c)], ["anlatir"])

    def test_turkce_terimler(self):
        self.assertEqual(kesif.terimler("IŞIK İstanbul'da â"), ["ışık", "istan"])


if __name__ == "__main__":
    unittest.main()
