"""Doğrulayıcının kuralları, veritabanı derlemesi ve sitenin üretimi."""
from __future__ import annotations

import html
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from yardimci import KOK, gecici_depo

import dogrula
import ortak


def _ekle(yol: Path, metin: str) -> None:
    yol.write_text(yol.read_text(encoding="utf-8") + metin, encoding="utf-8")


class DogrulaTesti(unittest.TestCase):
    def test_depo_temiz(self):
        self.assertEqual(dogrula.dogrula().hatalar, [])

    def test_canli_gorsel_eksik_ve_sahipsiz(self):
        # K-030, K-037: görseli olmayan yasa kartı ve kartı olmayan görsel uyarı verir
        def boz(k):
            (k / "gorseller/canli/larmor.js").rename(k / "gorseller/canli/boyle-bir-yasa-yok.js")
        with gecici_depo(boz):
            uyarilar = dogrula.dogrula().uyarilar
        self.assertTrue(any(u.startswith("yasa.larmor: canlı görsel yok") for u in uyarilar), uyarilar)
        self.assertTrue(any("boyle-bir-yasa-yok.js" in u for u in uyarilar), uyarilar)

    def test_bilinmeyen_kavram(self):
        with gecici_depo(lambda k: _ekle(k / "kartlar/yasa/larmor.yaml", "\nkavramlar: [boyle-bir-kavram-yok]\n")):
            hatalar = dogrula.dogrula().hatalar
        self.assertTrue(any("boyle-bir-kavram-yok" in h for h in hatalar), hatalar)

    def test_kavram_esleme_degeri(self):
        ek = ("\n  - id: deneme\n    ad: {tr: Deneme}\n    eslesme: {yasa.kalip: [boyle_kalip_yok]}\n"
              "    durum: taslak\n")
        with gecici_depo(lambda k: _ekle(k / "kavramlar/kaliplar.yaml", ek)):
            hatalar = dogrula.dogrula().hatalar
        self.assertTrue(any("boyle_kalip_yok" in h for h in hatalar), hatalar)

    def test_olgular(self):
        # K-049: kullanılmayan olgu uyarı verir
        r = dogrula.dogrula()
        self.assertTrue(r.olgular and not any("olgu" in u for u in r.uyarilar), r.uyarilar)
        ek = ("\n  - id: deneme-olgu\n    ad: {tr: Deneme, en: Test}\n    tanim: Deneme.\n    alan: [mekanik]\n"
              "    durum: taslak\n")
        with gecici_depo(lambda k: _ekle(k / "olgular/olgular.yaml", ek)):
            r = dogrula.dogrula()
        self.assertEqual(r.hatalar, [])
        self.assertTrue(any("deneme-olgu" in u for u in r.uyarilar), r.uyarilar)

    def test_yalniz_yasa_karti(self):
        # K-076: ayet ve hadis kartı yoktur; kart klasörü yalnız kartlar/yasa
        def ayet_klasoru(k):
            (k / "kartlar/ayet").mkdir()
        with gecici_depo(ayet_klasoru):
            self.assertTrue(any("tanımsız kart klasörü" in h for h in dogrula.dogrula().hatalar))

    def test_metin_araligi(self):
        self.assertEqual(ortak.metin_araligi("sozler/10/parca-04/c002..c009"), ("sozler/10/parca-04", 2, 9))
        self.assertEqual(ortak.metin_araligi("sozler/10/parca-05/c001/h1/c006"), ("sozler/10/parca-05/c001/h1", 6, 6))
        self.assertIsNone(ortak.metin_araligi("gecersiz"))

    def test_maksad(self):
        # K-067: çizge metnin andığı maksada bağlanır; maksat sözlükte olmalı, sözlük iki kattan fazla olmaz
        # (anış sözü denetimi: CizgeTesti.test_maksat_anis_sozu)
        def bilinmeyen(k):
            p = k / "cizgeler/sozler/01.yaml"
            t = p.read_text(encoding="utf-8")
            assert "{maksad: tevhid," in t
            p.write_text(t.replace("{maksad: tevhid,", "{maksad: yokmaksat,", 1), encoding="utf-8")
        def iki_kat(k):
            p = k / "maksadlar/maksadlar.yaml"
            p.write_text(p.read_text(encoding="utf-8") + """
  - id: sabah-namazi
    ad: {tr: Sabah namazı, en: Dawn prayer}
    ust: namaz
    kaynak: {ifade: "namaz", metin_id: sozler/5/c038}
    anis: [namaz]
    durum: taslak
""", encoding="utf-8")
        for degistir, beklenen in ((bilinmeyen, "sözlükte yok"), (iki_kat, "iki kattan fazla")):
            with gecici_depo(degistir):
                hatalar = dogrula.dogrula().hatalar
            self.assertTrue(any(beklenen in h for h in hatalar), (beklenen, hatalar))

    def test_tekrarlanan_kavram(self):
        ek = "\n  - id: rezonans\n    ad: {tr: Rezonans}\n    durum: taslak\n"
        with gecici_depo(lambda k: _ekle(k / "kavramlar/kaliplar.yaml", ek)):
            hatalar = dogrula.dogrula().hatalar
        self.assertTrue(any("zaten tanımlı" in h for h in hatalar), hatalar)

    def test_aday_kimligi_baglantiya_uymali(self):
        ek = ("\n- kaynak: yasa.larmor\n  hedef: yasa.manyetik-rezonans\n  tur: ayni_kalip\n"
              "  kuran: ekip_yorumu\n  dayanak: null\n  guven: orta\n  onaylar: []\n"
              "  aday: {kimlik: 'ortak_kavram:yasa.bloch-denklemleri~yasa.larmor', yontem: ortak_kavram}\n")
        with gecici_depo(lambda k: _ekle(k / "baglantilar/yasalar.yaml", ek)):
            hatalar = dogrula.dogrula().hatalar
        self.assertTrue(any("bu bağlantının kartlarına ait değil" in h for h in hatalar), hatalar)

    def test_aday_karari(self):
        kayit = ("  - aday: ortak_kavram:yasa.larmor~yasa.manyetik-rezonans\n    karar: reddedildi\n"
                 "    gerekce: deneme\n    karar_veren: danisman\n    tarih: '2026-12-06'\n")

        def yaz(k: Path, n: int):
            (k / "adaylar/kararlar.yaml").write_text("kararlar:\n" + kayit * n, encoding="utf-8")

        with gecici_depo(lambda k: yaz(k, 1)):
            r = dogrula.dogrula()
        self.assertEqual(r.hatalar, [])
        self.assertEqual(len(r.aday_kararlari), 1)
        with gecici_depo(lambda k: yaz(k, 2)):
            hatalar = dogrula.dogrula().hatalar
        self.assertTrue(any("zaten bir karar var" in h for h in hatalar), hatalar)


class CizgeTesti(unittest.TestCase):
    """Çizgeler (K-072): şema ve çizgenin iç tutarlılığı."""

    def _hatalar(self, degistir) -> list[str]:
        def boz(k):
            yol = k / "cizgeler/sozler/01.yaml"
            yol.write_text(degistir(yol.read_text(encoding="utf-8")), encoding="utf-8")
        with gecici_depo(boz):
            return [h for h in dogrula.dogrula().hatalar if "cizgeler/" in h]

    def test_cizgeler_temiz(self):
        r = dogrula.dogrula()
        self.assertEqual([h for h in r.hatalar if "cizgeler/" in h], [])
        self.assertGreaterEqual(len(r.cizgeler), 3)
        for _, c in r.cizgeler:
            # Her düğüm en az bir cümle kimliği taşır ve hepsi çizgenin bölümündedir
            for d in c["dugumler"]:
                self.assertTrue(ortak.metin_idleri(d["metin_id"]), d["id"])
            self.assertTrue(all(m.startswith(c["bolum"] + "/") for m in ortak.cizge_metin_idleri(c)), c["id"])

    def test_olmayan_ust(self):
        h = self._hatalar(lambda t: t.replace("{id: kudret, ust: acz,", "{id: kudret, ust: boyle-dugum-yok,"))
        self.assertTrue(any("üst düğüm 'boyle-dugum-yok' yok" in x for x in h), h)

    def test_bolum_disi_kimlik(self):
        h = self._hatalar(lambda t: t.replace("metin_id: sozler/1/c072}", "metin_id: sozler/2/c072}"))
        self.assertTrue(any("sozler/2/c072" in x and "bölümünde" in x for x in h), h)

    def test_tanimsiz_grup_ve_olgu(self):
        h = self._hatalar(lambda t: t.replace("grup: nimet, olgu: sut,", "grup: boyle-grup-yok, olgu: boyle-olgu-yok,"))
        self.assertTrue(any("grup 'boyle-grup-yok'" in x for x in h), h)
        self.assertTrue(any("olgu 'boyle-olgu-yok'" in x for x in h), h)

    def test_kimlik_dosya_adi(self):
        h = self._hatalar(lambda t: t.replace("id: cizge.sozler.01", "id: cizge.sozler.99"))
        self.assertTrue(any("dosya yoluyla uyuşmuyor" in x for x in h), h)

    def test_maksat_anis_sozu(self):
        h = self._hatalar(lambda t: t.replace('ifade: "Ehad, Samed’in"', 'ifade: "Samed’in"'))
        self.assertTrue(any("anış sözlerinden birini içermiyor" in x for x in h), h)

    def test_tekrar_eden_dugum(self):
        h = self._hatalar(lambda t: t.replace("{id: kudret, ust: acz,", "{id: rahmet, ust: acz,"))
        self.assertTrue(any("'rahmet' 2 kez" in x for x in h), h)

    def test_ayetler(self):
        # K-076: ayet okunur adıyla yazılır; sure adı ve ayet numarası gerçekten var olmalı
        self.assertEqual(len(ortak.SURELER), 114)
        self.assertEqual(sum(ortak.AYET_SAYILARI), 6236)
        self.assertEqual(ortak.ayet_coz("Rûm 17-18"), (30, 17, 18))
        self.assertEqual(ortak.ayet_coz("Âl-i İmrân 200"), (3, 200, 200))
        for yanlis in ("Âl-i İmrân 201", "Rum 17", "Rûm 18-17", "Rûm", "Kevser 0"):
            self.assertIsNone(ortak.ayet_coz(yanlis), yanlis)
        for bozuk in ("Bakara 287", "Bakkara 60"):
            h = self._hatalar(lambda t: t.replace('ayet: ["Bakara 60"]', f'ayet: ["{bozuk}"]')
                              .replace("Mûsâ'nın asası (Bakara 60)", bozuk))
            self.assertTrue(any(f"ayet '{bozuk}' yok" in x for x in h), h)

    def test_isimler(self):
        # K-076: metindeki yazım isimlere çözülür; şapka ayırt edicidir (Hakîm, Hâkim); çözülemeyen yazım hatadır
        tablo = ortak.isim_tablosu(dogrula.dogrula().esmalar)
        for yazim, beklenen in (("Sâni'-i Hakîm", ["sani", "hakim"]), ("Hâkim-i Mutlak", ["haakim"]),
                                ("Kadîr-i Zülcelâl", ["kadir", "celil"]), ("Kàdir-i Mutlak", ["kadir"]),
                                ("Zât-ı Rahmânürrahîm", ["rahim", "rahman"]), ("Cenâb-ı Hak", ["hak"]),
                                ("Sultan-ı Ezel ve Ebed", [])):
            self.assertEqual(sorted(ortak.isimleri_coz(yazim, tablo)), sorted(beklenen), yazim)
        h = self._hatalar(lambda t: t.replace("esma: [Kadîr], metin_id: sozler/1/c038", "esma: [Yokisim], metin_id: sozler/1/c038"))
        self.assertTrue(any("isim 'Yokisim' Esmâ listesinde çözülmüyor" in x for x in h), h)
        with gecici_depo(lambda k: (k / "esmalar/esmalar.yaml").write_text(
                (k / "esmalar/esmalar.yaml").read_text(encoding="utf-8").replace(
                    '{id: adl, ad: "Adl"}', '{id: adl, ad: "Adl"}\n  - {id: deneme, ad: "Deneme"}'), encoding="utf-8")):
            self.assertTrue(any("isim 'deneme' hiçbir çizgede" in u for u in dogrula.dogrula().uyarilar))


class VeritabaniTesti(unittest.TestCase):
    """vt_derle.py ve site_uret.py ayrı süreçte."""

    def test_derleme(self):
        with tempfile.TemporaryDirectory() as d:
            cikti = Path(d) / "c" / "nizam.db"
            ortam = {**os.environ, "PYTHONUTF8": "1"}
            ortam.pop("GITHUB_ACTIONS", None)
            for betik, *ek in (("vt_derle.py", "--cikti", str(cikti)), ("site_uret.py", "--vt", str(cikti))):
                sonuc = subprocess.run([sys.executable, str(KOK / "araclar" / betik), *ek], cwd=KOK, env=ortam,
                                       capture_output=True, text=True)
                self.assertEqual(sonuc.returncode, 0, sonuc.stdout + sonuc.stderr)
            r = dogrula.dogrula()
            self._veritabani(cikti, r)
            self._site(cikti.parent, r)

    def _veritabani(self, yol: Path, r) -> None:
        db = sqlite3.connect(yol)
        q = lambda s: db.execute(s).fetchall()  # noqa: E731
        dugumler = [(c, d) for _, c in r.cizgeler for d in c["dugumler"]]
        for tur, sayi in (("yasa", len(r.kartlar)), ("olgu", len(r.olgular)), ("esma", len(r.esmalar)),
                          ("maksad", len(r.maksadlar)), ("kavram", len(r.kavramlar))):
            self.assertEqual(q(f"SELECT COUNT(*) FROM dugum WHERE tur = '{tur}'"), [(sayi,)], tur)
        self.assertEqual(q("SELECT COUNT(*) FROM cizge"), [(len(r.cizgeler),)])
        self.assertEqual(q("SELECT COUNT(*) FROM cizge_dugum"), [(len(dugumler),)])
        self.assertEqual(q("SELECT COUNT(*) FROM cizge_olgu"), [(sum(len(ortak.metin_idleri(d.get("olgu"))) for _, d in dugumler),)])
        self.assertEqual(q("SELECT COUNT(*) FROM cizge_ayet"), [(sum(len(d.get("ayet") or []) for _, d in dugumler),)])
        self.assertEqual(q("SELECT COUNT(*) FROM cizge_maksad"), [(sum(len(c.get("maksad") or []) for _, c in r.cizgeler),)])
        # Listedeki her isim en az bir çizgede; metindeki yazımla
        self.assertEqual(q("SELECT COUNT(DISTINCT esma) FROM cizge_esma"), [(len(r.esmalar),)])
        self.assertTrue(q("SELECT * FROM cizge_esma WHERE ad LIKE '%Zülcelâl%' AND esma = 'esma.celil'"))
        self.assertTrue(q("SELECT * FROM iliski WHERE a = 'cizge.sozler.10' AND b = 'maksad.hasir'"))
        self.assertTrue(q("SELECT * FROM iliski WHERE a = 'Rûm 50' AND b = 'cizge.sozler.10'"))
        self.assertEqual(q("SELECT COUNT(*) FROM kenar"), [(len(r.baglantilar),)])
        self.assertTrue(q("SELECT * FROM yontem_basarisi"))
        self.assertEqual(q("PRAGMA foreign_key_check"), [])
        db.close()

    def _site(self, dizin: Path, r) -> None:
        oku = lambda *p: dizin.joinpath(*p).read_text(encoding="utf-8")  # noqa: E731
        dosya = lambda c: c["id"].split(".", 1)[1].replace(".", "-") + ".html"  # noqa: E731
        for ad in ("index.html", "manevi.html", "olgular.html", "harita.html", "adaylar.html", "durum.html",
                   "veritabani.html", "site.css", "adaylar.csv"):
            self.assertTrue((dizin / ad).exists(), ad)
        # Eski sayfalar (K-076) ve ayrı çizge sekmesi (K-073) yok; hiçbir sayfa onlara ya da slaytlara bağlanmaz (K-030)
        for sayfa in dizin.rglob("*.html"):
            metin = sayfa.read_text(encoding="utf-8")
            for eski in ("esma.html", "maksad.html", "cizgeler/index.html", "slaytlar.html"):
                self.assertNotIn(eski, metin, (sayfa.name, eski))
            self.assertIsNone(re.search(r"\böz çizge", metin.lower()), sayfa.name)   # "Söz çizgede" sayılmaz
        # Çizge sayfası: menüde Manevi seçili, her düğüm ve okunuş görünür; solda çizgenin bütün ayet ve isimleri
        for _, c in r.cizgeler:
            sayfa = oku("manevi", dosya(c))
            self.assertIn('href="../manevi.html" class="aktif"', sayfa)
            for d in c["dugumler"]:
                self.assertIn(html.escape(d["etiket"]), sayfa, (c["id"], d["id"]))
                for o in d.get("okunuslar") or []:
                    self.assertIn(html.escape(o["etiket"]), sayfa, (c["id"], d["id"], o["nazar"]))
            if len(c.get("nazarlar") or []) > 2:   # ikiden çok nazar tablo olur (Dokuzuncu Söz)
                self.assertIn('class="cz-karsi cok"', sayfa, c["id"])
            sol, cizge = re.fullmatch(r'(?s).*<aside class="sol"(.*?)</aside>(.*)', sayfa).groups()
            soldaki = set(re.findall(r'data-b="([^"]+)"', sol))
            cizgedeki = {k for x in re.findall(r'data-b="([^"]*)"', cizge) for k in x.split()}
            self.assertEqual(soldaki, cizgedeki, c["id"])   # soldan seçilen her bağın çizgede yeri var ve tersi
            ayetler = {a for d in c["dugumler"] for a in d.get("ayet") or []}
            self.assertEqual(sum(1 for k in soldaki if k.startswith("a")), len(ayetler), c["id"])
        # Manevi: bütün çizgeler, bütün ayetler ve isimler; ayet metni sitede tutulmaz (K-076)
        manevi = oku("manevi.html")
        self.assertEqual(manevi.count('class="cz-satir"'), len(r.cizgeler))
        for _, c in r.cizgeler:
            self.assertIn(f'href="manevi/{dosya(c)}"', manevi)
        self.assertEqual(manevi.count('class="isim" data-b="e-'), len(r.esmalar))
        self.assertIn('data-oku="https://quran.com/tr/30/17-18"', manevi)
        # Durum (K-037)
        self.assertIn(f"<b>{len(r.kartlar)}</b><span>yasa kartı</span>", oku("durum.html"))
        # Maddi: dizin ve her yasa için bir sayfa; solda ağaç, görsel varsa betikleri
        self.assertTrue((dizin / "maddi" / "index.html").exists())
        self.assertTrue((dizin / "canli" / "ortak.js").exists())
        for k in r.kartlar:
            sayfa = oku("maddi", k.yol.stem + ".html")
            self.assertIn('class="agac"', sayfa)
            self.assertIn('class="aktif"', sayfa)
            if (KOK / "gorseller/canli" / (k.yol.stem + ".js")).exists():
                self.assertIn(f'src="../canli/{k.yol.stem}.js"', sayfa)
                self.assertTrue((dizin / "canli" / (k.yol.stem + ".js")).exists())


if __name__ == "__main__":
    unittest.main()
