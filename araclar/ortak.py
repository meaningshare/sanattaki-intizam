"""Ortak yardımcılar: kartları, bağlantıları, şemaları ve kaynakçayı yükler.

Bütün dosyalar UTF-8 olarak okunur. Windows'ta Türkçe sistem kod sayfası (cp1254)
nedeniyle oluşabilecek bozulmaların önüne geçmek için açık 'encoding' kullanılır.
"""
from __future__ import annotations

import datetime as _dt
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

import yaml

KOK = Path(__file__).resolve().parent.parent
SEMA_DIZINI = KOK / "sema"
KART_DIZINI = KOK / "kartlar"
BAGLANTI_DIZINI = KOK / "baglantilar"
KAYNAKCA = KOK / "kaynaklar" / "kaynakca.bib"
BAGLANTI_TURLERI = SEMA_DIZINI / "baglanti_turleri.yaml"
KAVRAM_DIZINI = KOK / "kavramlar"
OLGU_DIZINI = KOK / "olgular"         # olgu sözlüğü: çizge ile yasa arasında köprü (K-049)
ESMA_DIZINI = KOK / "esmalar"         # çizgelerde anılan isimlerin sade listesi (K-053, K-076)
MAKSAD_DIZINI = KOK / "maksadlar"     # maksad sözlüğü: manevi çekirdekler (K-067)
CIZGE_DIZINI = KOK / "cizgeler"       # çizgeler: Risale bölümünün mana, temsil ve olguları (K-072)
ADAY_KARARLARI = KOK / "adaylar" / "kararlar.yaml"
CANLI_DIZINI = KOK / "gorseller" / "canli"   # yasa sayfalarının canlı görselleri (K-030)

KART_TURLERI = ("yasa",)   # Manevi kanadın kaydı çizgelerdir (K-072, K-076)
DURUM_SIRASI = {"taslak": 0, "incelemede": 1, "onayli": 2}


def utf8_cikti() -> None:
    """Konsol çıktısını UTF-8'e çevirir (Windows konsolu ve yönlendirilmiş çıktı için)."""
    for akis in (sys.stdout, sys.stderr):
        try:
            akis.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass


def goreli(yol: Path) -> str:
    try:
        return yol.resolve().relative_to(KOK).as_posix()
    except ValueError:
        return str(yol)


def _tarihleri_metne_cevir(deger):
    """YAML tırnaksız tarihleri date nesnesine çevirir; şemalar metin beklediği için geri çeviririz."""
    if isinstance(deger, (_dt.date, _dt.datetime)):
        return deger.isoformat()
    if isinstance(deger, dict):
        return {k: _tarihleri_metne_cevir(v) for k, v in deger.items()}
    if isinstance(deger, list):
        return [_tarihleri_metne_cevir(v) for v in deger]
    return deger


def yaml_oku(yol: Path):
    with open(yol, encoding="utf-8") as f:
        return _tarihleri_metne_cevir(yaml.safe_load(f))


@dataclass
class Kart:
    yol: Path
    veri: dict

    @property
    def id(self) -> str | None:
        return self.veri.get("id")

    @property
    def tur(self) -> str:
        """Kartın türü, bulunduğu klasörden belirlenir."""
        return self.yol.parent.name

    @property
    def ad(self) -> str:
        ad = self.veri.get("ad") or {}
        return ad.get("tr") or self.id or self.yol.stem

    @property
    def durum(self) -> str:
        return self.veri.get("durum", "taslak")


@dataclass
class Baglanti:
    yol: Path
    sira: int
    veri: dict

    @property
    def konum(self) -> str:
        return f"{goreli(self.yol)} #{self.sira + 1}"


def kartlari_yukle() -> tuple[list[Kart], list[str]]:
    kartlar: list[Kart] = []
    hatalar: list[str] = []
    if KART_DIZINI.exists():
        for dizin in sorted(p for p in KART_DIZINI.iterdir() if p.is_dir()):
            if dizin.name not in KART_TURLERI:
                hatalar.append(
                    f"{goreli(dizin)}: tanımsız kart klasörü (izin verilenler: {', '.join(KART_TURLERI)})"
                )
                continue
            for yol in sorted(list(dizin.glob("*.yaml")) + list(dizin.glob("*.yml"))):
                try:
                    veri = yaml_oku(yol)
                except yaml.YAMLError as e:
                    hatalar.append(f"{goreli(yol)}: YAML okunamadı: {e}")
                    continue
                if not isinstance(veri, dict):
                    hatalar.append(f"{goreli(yol)}: kart 'anahtar: değer' biçiminde bir sözlük olmalı")
                    continue
                kartlar.append(Kart(yol, veri))
    return kartlar, hatalar


def baglantilari_yukle() -> tuple[list[tuple[Path, object]], list[str]]:
    """Her bağlantı dosyasını ham hâliyle döndürür (şema doğrulaması dogrula.py'de)."""
    dosyalar: list[tuple[Path, object]] = []
    hatalar: list[str] = []
    if BAGLANTI_DIZINI.exists():
        for yol in sorted(list(BAGLANTI_DIZINI.glob("*.yaml")) + list(BAGLANTI_DIZINI.glob("*.yml"))):
            try:
                dosyalar.append((yol, yaml_oku(yol)))
            except yaml.YAMLError as e:
                hatalar.append(f"{goreli(yol)}: YAML okunamadı: {e}")
    return dosyalar, hatalar


def kavram_dosyalarini_yukle() -> tuple[list[tuple[Path, object]], list[str]]:
    """kavramlar/*.yaml dosyalarını ham hâliyle döndürür (şema doğrulaması dogrula.py'de)."""
    return sozluk_dosyalarini_yukle(KAVRAM_DIZINI)


def olgu_dosyalarini_yukle() -> tuple[list[tuple[Path, object]], list[str]]:
    """olgular/*.yaml dosyalarını (olgu sözlüğü, K-049) ham hâliyle döndürür."""
    return sozluk_dosyalarini_yukle(OLGU_DIZINI)


def esma_dosyalarini_yukle() -> tuple[list[tuple[Path, object]], list[str]]:
    """esmalar/*.yaml dosyalarını (Esmâ listesi, K-053, K-076) ham hâliyle döndürür."""
    return sozluk_dosyalarini_yukle(ESMA_DIZINI)


def maksad_dosyalarini_yukle() -> tuple[list[tuple[Path, object]], list[str]]:
    """maksadlar/*.yaml dosyalarını (manevi çekirdekler, K-067) ham hâliyle döndürür."""
    return sozluk_dosyalarini_yukle(MAKSAD_DIZINI)


# --- Çizgeler (K-072, K-073) ---------------------------------------------------------

# Düğüm türleri ve sitede kutunun küçük başlığı (None: etiket kutunun başlığıdır)
CIZGE_TURLERI = {"hakikat": None, "temsil": "Temsil", "cozum": "Çözüm", "olgu": "Olgu", "ister": "İster",
                 "eksik": "Burada", "netice": "Demek", "sahit": "Şahit", "vazife": None, "soru": "Suâl", "not": None}


def cizge_dosyalarini_yukle() -> tuple[list[tuple[Path, object]], list[str]]:
    """cizgeler/<eser>/<no>.yaml dosyalarını ham hâliyle döndürür."""
    dosyalar: list[tuple[Path, object]] = []
    hatalar: list[str] = []
    if CIZGE_DIZINI.exists():
        for yol in sorted(CIZGE_DIZINI.glob("*/*.yaml")):
            try:
                dosyalar.append((yol, yaml_oku(yol)))
            except yaml.YAMLError as e:
                hatalar.append(f"{goreli(yol)}: YAML okunamadı: {e}")
    return dosyalar, hatalar


def metin_idleri(deger) -> list[str]:
    """Tek kimlik ya da liste → liste (çizgede 'metin_id' ikisini de alır)."""
    if not deger:
        return []
    return [deger] if isinstance(deger, str) else list(deger)


def cizge_metin_idleri(cizge: dict) -> list[str]:
    """Çizgenin andığı bütün cümle kimlikleri: düğümler, okunuşlar, nazarlar ve maksatlar."""
    sonuc: list[str] = []
    for m in cizge.get("maksad") or []:
        sonuc.append(m["metin_id"])
    for n in cizge.get("nazarlar") or []:
        sonuc += metin_idleri(n.get("metin_id"))
    for d in cizge.get("dugumler") or []:
        sonuc += metin_idleri(d.get("metin_id"))
        for o in d.get("okunuslar") or []:
            sonuc += metin_idleri(o.get("metin_id"))
    return sonuc


# --- Çizgenin sol tarafı: ayetler ve isimler (K-076) ------------------------------------

_ISIM_HARF = str.maketrans({"İ": "i", "I": "ı", "à": "â", "ì": "î", "ù": "û", "’": "'", "\u2011": "-"})


def _isim_anahtari(parca: str) -> str:
    """İsim yazımının karşılaştırma anahtarı: küçük harf, izafet eki atılmış ("Kadîr-i" → "kadîr"). Şapka korunur:
    Hakîm ile Hâkim ayrı isimlerdir."""
    return re.sub(r"-(i|ı|u|ü|yi|yı)$", "", parca.translate(_ISIM_HARF).lower())


def isim_tablosu(esmalar: dict[str, dict]) -> dict[str, list[str]]:
    """Yazım anahtarı → isim kimlikleri (adı ve 'yazimlar' alanı). Birleşik yazım birden çok isme gidebilir
    ("Rahmânürrahîm" → Rahmân, Rahîm)."""
    tablo: dict[str, list[str]] = {}
    for kid, x in esmalar.items():
        for y in [x["ad"]] + list(x.get("yazimlar") or []):
            liste = tablo.setdefault(_isim_anahtari(y), [])
            if kid not in liste:
                liste.append(kid)
    return tablo


def isimleri_coz(yazim: str, tablo: dict[str, list[str]]) -> list[str]:
    """Metindeki yazımın isimleri: "Sâni'-i Hakîm" → [sani, hakim]. İsim olmayan sözler ("Zât-ı", "Mutlak", "Ezelî")
    atlanır; hiçbir isim yoksa boş liste ("Sultan-ı Ezel ve Ebed")."""
    sonuc: list[str] = []
    for parca in yazim.split():
        sonuc += [k for k in tablo.get(_isim_anahtari(parca), []) if k not in sonuc]
    return sonuc


def unvan_mi(yazim: str, unvanlar: set[str]) -> bool:
    """Yazım, isim olarak sayılmayan bir unvan mı (listenin 'unvanlar' alanı)."""
    return any(_isim_anahtari(p) in unvanlar for p in yazim.split())


def unvan_anahtarlari(unvanlar) -> set[str]:
    return {_isim_anahtari(u) for u in unvanlar}


def cizge_isim_yazimlari(cizge: dict) -> list[tuple[str, str]]:
    """Çizgede yazılan bütün isimler: (düğüm kimliği, metindeki yazım); okunuşlar düğümünde, nazarların isimleri
    'nazar-<kimlik>' altında."""
    sonuc = [(d["id"], ad) for d in cizge.get("dugumler") or []
             for ad in (d.get("esma") or []) + [a for o in d.get("okunuslar") or [] for a in o.get("esma") or []]]
    return sonuc + [("nazar-" + n["id"], ad) for n in cizge.get("nazarlar") or [] for ad in n.get("esma") or []]


SURELER = tuple((
    "Fâtiha,Bakara,Âl-i İmrân,Nisâ,Mâide,En'âm,A'râf,Enfâl,Tevbe,Yûnus,Hûd,Yûsuf,Ra'd,İbrâhîm,Hicr,Nahl,İsrâ,Kehf,"
    "Meryem,Tâhâ,Enbiyâ,Hac,Mü'minûn,Nûr,Furkân,Şuarâ,Neml,Kasas,Ankebût,Rûm,Lokmân,Secde,Ahzâb,Sebe,Fâtır,Yâsîn,"
    "Sâffât,Sâd,Zümer,Mü'min,Fussilet,Şûrâ,Zuhruf,Duhân,Câsiye,Ahkâf,Muhammed,Fetih,Hucurât,Kâf,Zâriyât,Tûr,Necm,"
    "Kamer,Rahmân,Vâkıa,Hadîd,Mücâdele,Haşr,Mümtehine,Saff,Cum'a,Münâfikûn,Teğâbün,Talâk,Tahrîm,Mülk,Kalem,Hâkka,"
    "Meâric,Nûh,Cin,Müzzemmil,Müddessir,Kıyâmet,İnsan,Mürselât,Nebe,Nâziât,Abese,Tekvîr,İnfitâr,Mutaffifîn,İnşikâk,"
    "Bürûc,Târık,A'lâ,Gâşiye,Fecr,Beled,Şems,Leyl,Duhâ,İnşirâh,Tîn,Alak,Kadr,Beyyine,Zilzâl,Âdiyât,Kâria,Tekâsür,Asr,"
    "Hümeze,Fîl,Kureyş,Mâûn,Kevser,Kâfirûn,Nasr,Tebbet,İhlâs,Felak,Nâs").split(","))


def ayet_coz(ad: str) -> tuple[int, int, int] | None:
    """Çizgedeki ayet adı → (sure, ilk, son): "Rûm 17-18" → (30, 17, 18). Sure adı SURELER'deki yazımla olmalı; sure
    ya da ayet yoksa None."""
    m = re.fullmatch(r"(\D+) (\d+)(?:-(\d+))?", ad)
    if not m or m.group(1) not in SURELER:
        return None
    sure, ilk = SURELER.index(m.group(1)) + 1, int(m.group(2))
    son = int(m.group(3) or ilk)
    return (sure, ilk, son) if 1 <= ilk <= son <= AYET_SAYILARI[sure - 1] else None


_BUYUK = str.maketrans({"İ": "i", "I": "ı"})
_SAPKA = str.maketrans({"â": "a", "à": "a", "î": "i", "ì": "i", "û": "u", "ù": "u", "ê": "e", "ô": "o",
                        "\u2011": "-", "’": "'"})


def sade_kucuk(metin: str) -> str:
    """Karşılaştırma için: Türkçe küçük harf, şapka ve vurgu işaretleri atılmış (ş, ç, ğ, ı, ö, ü korunur)."""
    return metin.translate(_BUYUK).lower().translate(_SAPKA)


def anis_var_mi(ifade: str, anislar: list[str]) -> bool:
    """İfadede, anış sözlerinden biriyle başlayan bir kelime var mı (K-067)."""
    s = sade_kucuk(ifade)
    return any(re.search(r"(?:^|[^a-zçğıöşü])" + re.escape(sade_kucuk(a)), s) for a in anislar)


def sozluk_dosyalarini_yukle(dizin: Path) -> tuple[list[tuple[Path, object]], list[str]]:
    dosyalar: list[tuple[Path, object]] = []
    hatalar: list[str] = []
    if dizin.exists():
        for yol in sorted(list(dizin.glob("*.yaml")) + list(dizin.glob("*.yml"))):
            try:
                dosyalar.append((yol, yaml_oku(yol)))
            except yaml.YAMLError as e:
                hatalar.append(f"{goreli(yol)}: YAML okunamadı: {e}")
    return dosyalar, hatalar


def sema_oku(ad: str) -> dict:
    with open(SEMA_DIZINI / ad, encoding="utf-8") as f:
        return json.load(f)


def sema_kaydi():
    """Şemalar arası $ref çözümlemesi için kayıt (ör. 'ortak.schema.json#/$defs/durum')."""
    from referencing import Registry, Resource
    from referencing.jsonschema import DRAFT202012

    kaynaklar = []
    for yol in sorted(SEMA_DIZINI.glob("*.schema.json")):
        with open(yol, encoding="utf-8") as f:
            icerik = json.load(f)
        kaynaklar.append((yol.name, Resource.from_contents(icerik, default_specification=DRAFT202012)))
    return Registry().with_resources(kaynaklar)


def kaynakca_anahtarlari() -> set[str] | None:
    if not KAYNAKCA.exists():
        return None
    metin = KAYNAKCA.read_text(encoding="utf-8")
    return set(re.findall(r"@\w+\s*\{\s*([^,\s]+)\s*,", metin))


# Her surenin ayet sayısı (Hafs, toplam 6236). 2026-12-06'da quran.ai'ın sure bilgisiyle
# (fetch_quran_metadata, verses_count) 114 surenin hepsi karşılaştırıldı; fark yok.
AYET_SAYILARI = (
    7, 286, 200, 176, 120, 165, 206, 75, 129, 109, 123, 111, 43, 52, 99, 128, 111, 110, 98, 135,
    112, 78, 118, 64, 77, 227, 93, 88, 69, 60, 34, 30, 73, 54, 45, 83, 182, 88, 75, 85,
    54, 53, 89, 59, 37, 35, 38, 29, 18, 45, 60, 49, 62, 55, 78, 96, 29, 22, 24, 13,
    14, 11, 11, 18, 12, 12, 30, 52, 52, 44, 28, 28, 20, 56, 40, 31, 50, 40, 46, 42,
    29, 19, 36, 25, 22, 17, 19, 26, 30, 20, 15, 21, 11, 8, 8, 19, 5, 8, 8, 11,
    11, 8, 3, 9, 5, 4, 7, 3, 6, 3, 5, 4, 5, 6,
)


_ARALIK = re.compile(r"^(?P<yol>.+)/c(?P<ilk>\d+)(?:\.\.(?:(?P<yol2>.+)/)?c(?P<son>\d+))?$")


def metin_araligi(metin_id: str) -> tuple[str, int, int] | None:
    """e-Risale cümle kimliği ya da aralığı (K-043) → (bölüm yolu, ilk, son); ör. 'sozler/10/parca-04/c002..c009'
    → ('sozler/10/parca-04', 2, 9). Hâşiye cümleleri kendi yollarıyla ('…/c001/h1') ayrı bölüm sayılır."""
    m = _ARALIK.match(metin_id or "")
    if not m:
        return None
    ilk = int(m.group("ilk"))
    son = int(m.group("son")) if m.group("son") else ilk
    return m.group("yol"), ilk, max(ilk, son)
