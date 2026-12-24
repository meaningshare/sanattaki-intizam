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
OLGU_DIZINI = KOK / "olgular"         # olgu sözlüğü: manevi hakikat ile yasa arasında köprü (K-049)
ESMA_DIZINI = KOK / "esmalar"         # Esmâ sözlüğü: olguların dayandığı isimler, temel katman (K-053)
MAKSAD_DIZINI = KOK / "maksadlar"     # maksad sözlüğü: manevi çekirdekler (K-067)
CIZGE_DIZINI = KOK / "cizgeler"       # çizgeler: Risale bölümünün mana, temsil ve olguları (K-072)
ERISALE_ADRESLERI = KOK / "kaynaklar" / "erisale-adresleri.yaml"   # bölüm yolu → e-Risale sayfası
ADAY_KARARLARI = KOK / "adaylar" / "kararlar.yaml"
CANLI_DIZINI = KOK / "gorseller" / "canli"   # yasa sayfalarının canlı görselleri (K-030)

KART_TURLERI = ("yasa", "ayet", "hadis")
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


# Cevşenü'l-Kebîr (K-054): her babın kapanış cümlesi ("sübhâneke … el-emân el-emân … ﴿n﴾");
# bir cümlenin babı, kapanışı o cümleden önce gelmeyen ilk babdır.
CEVSEN_ONEKI = "hizbu-envaril-hakaik/cevsen-ul-kebir/c"
CEVSEN_BAB_SONLARI = (
    3, 5, 7, 10, 12, 15, 17, 20, 22, 25, 27, 30, 32, 34, 36, 39, 41, 43, 45, 47, 49, 51, 54, 56, 58, 60, 63, 65, 67, 69,
    71, 73, 75, 78, 80, 83, 85, 88, 90, 93, 95, 98, 100, 103, 105, 107, 109, 111, 113, 115, 118, 120, 123, 125, 127, 129,
    132, 134, 137, 139, 142, 144, 147, 149, 151, 153, 156, 158, 160, 162, 165, 167, 169, 171, 173, 175, 177, 180, 182,
    184, 186, 189, 191, 194, 196, 199, 201, 203, 205, 208, 210, 212, 214, 216, 218, 220, 223, 225, 227, 229)


def cevsen_babi(metin_id: str) -> int | None:
    """Cevşen cümle kimliğinin babı (1-100); Cevşen dışı ya da münâcâttan sonraki cümle için None."""
    if not metin_id.startswith(CEVSEN_ONEKI):
        return None
    n = int(metin_id[len(CEVSEN_ONEKI):])
    return next((i + 1 for i, son in enumerate(CEVSEN_BAB_SONLARI) if son >= n), None)


def esma_dosyalarini_yukle() -> tuple[list[tuple[Path, object]], list[str]]:
    """esmalar/*.yaml dosyalarını (Esmâ sözlüğü, K-053) ham hâliyle döndürür."""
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


def esma_kimligi(ad: str, esmalar: dict[str, dict]) -> str | None:
    """Çizgede metindeki adıyla yazılan ismin (ör. "Kadîr", "Rabb") Esmâ sözlüğündeki kimliği; birleşik adlar
    ("Mâlik-i Ebedî") ve sözlükte olmayanlar için None. Karşılaştırma şapkasız, küçük harfle."""
    sade = lambda x: re.sub(r"[^a-zçğıöşü]", "", sade_kucuk(x))  # noqa: E731
    hedef = sade(ad)
    for kid, x in esmalar.items():
        if hedef in (sade(kid), sade((x.get("ad") or {}).get("tr", ""))):
            return kid
    return None


def cizge_esma_atiflari(cizge: dict, esmalar: dict[str, dict]) -> list[tuple[dict, str, str]]:
    """Çizgenin sözlükte bulunan isimleri: (düğüm, isim kimliği, metindeki ad); okunuşlar ve nazarlar dâhil
    (nazarın isimleri için düğüm yerine {'id': 'nazar-<kimlik>'})."""
    sonuc = []
    for d in cizge.get("dugumler") or []:
        for ad in (d.get("esma") or []) + [a for o in d.get("okunuslar") or [] for a in o.get("esma") or []]:
            kid = esma_kimligi(ad, esmalar)
            if kid:
                sonuc.append((d, kid, ad))
    for n in cizge.get("nazarlar") or []:
        for ad in n.get("esma") or []:
            kid = esma_kimligi(ad, esmalar)
            if kid:
                sonuc.append(({"id": "nazar-" + n["id"]}, kid, ad))
    return sonuc


_ERISALE_ONBELLEK: dict[str, dict[str, str]] = {}


def erisale_adresleri() -> dict[str, str]:
    """Eklentideki bölüm yolu → e-Risale sayfası (kaynaklar/erisale-adresleri.yaml)."""
    yol = ERISALE_ADRESLERI
    if str(yol) not in _ERISALE_ONBELLEK:
        veri = yaml.safe_load(yol.read_text(encoding="utf-8")) if yol.exists() else None
        _ERISALE_ONBELLEK[str(yol)] = {str(k): str(v) for k, v in (veri or {}).items()}
    return _ERISALE_ONBELLEK[str(yol)]


def erisale_adresi(yol: str | None) -> str | None:
    """Bölüm yolunun ya da cümle kimliğinin e-Risale'deki sayfası (en uzun eşleşen kayıtlı bölüm yolu); yoksa None."""
    if not yol:
        return None
    ar = metin_araligi(yol)
    yol = ar[0] if ar else yol
    adresler = erisale_adresleri()
    while yol and yol not in adresler:
        yol = yol.rpartition("/")[0]
    return adresler.get(yol) if yol else None


_BUYUK = str.maketrans({"İ": "i", "I": "ı"})
_SAPKA = str.maketrans({"â": "a", "à": "a", "î": "i", "ì": "i", "û": "u", "ù": "u", "ê": "e", "ô": "o",
                        "\u2011": "-", "’": "'"})


def sade_kucuk(metin: str) -> str:
    """Karşılaştırma için: Türkçe küçük harf, şapka ve vurgu işaretleri atılmış (ş, ç, ğ, ı, ö, ü korunur)."""
    return metin.translate(_BUYUK).lower().translate(_SAPKA)


def anis_var_mi(ifade: str, anislar: list[str]) -> bool:
    """İfadede, anış sözlerinden biriyle başlayan bir kelime var mı (K-067)."""
    import re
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


# --- Ayet kartı yardımcıları ------------------------------------------------

def vurgu_konumlari(metin: str, vurgular: list[str]) -> tuple[list[tuple[int, int, int]], list[str]]:
    """Ayet kartındaki 'vurgu' ifadelerinin mealdeki yerleri: (başlangıç, bitiş, sıra) listesi
    (başlangıca göre sıralı) ve sorunlar.

    İfade yalnız kelime sınırında eşleşir ("aya", "araya" içinde aranmaz). Uzun ifadeler önce
    yerleşir; kısa ifade, uzunların kapladığı yerin dışındaki ilk geçişini alır (ör. "on geceye"
    ile "geceye" aynı mealde ayrı yerleri boyar)."""
    konumlar, sorunlar, dolu = [], [], []
    for i in sorted(range(len(vurgular)), key=lambda j: -len(vurgular[j])):
        ifade = vurgular[i]
        gecisler = [m.span() for m in re.finditer(r"(?<!\w)" + re.escape(ifade) + r"(?!\w)", metin)]
        if not gecisler:
            sorunlar.append(f"vurgu mealde aynen geçmiyor: '{ifade}'")
            continue
        bos = [(b, s) for b, s in gecisler if all(s <= b2 or b >= s2 for b2, s2 in dolu)]
        if not bos:
            sorunlar.append(f"vurgu başka bir vurgunun içinde kalıyor: '{ifade}'")
            continue
        if len(bos) > 1:
            sorunlar.append(f"vurgu mealde birden çok geçiyor, ilki renklenir: '{ifade}'")
        dolu.append(bos[0])
        konumlar.append((*bos[0], i))
    konumlar.sort()
    return konumlar, sorunlar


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


# --- Kur'an metni önbelleği (quran.ai, K-017) -------------------------------

KURAN_METNI = KOK / "kaynaklar" / "kuran-metni.yaml"
MEAL_DIYANET = KOK / "kaynaklar" / "meal-diyanet.yaml"
_YALNIZ_ARAPCA = re.compile(r"^[؀-ۿݐ-ݿࢠ-ࣿﭐ-﷿ﹰ-﻿ ]+$")


def kuran_metni_yukle(yol: Path | None = None) -> tuple[dict[tuple[int, int], str] | None, dict]:
    """Ayet kartlarının Arapça metni: kaynaklar/kuran-metni.yaml.

    Metin quran.ai bağlayıcısından (fetch_quran, ar-uthmani-hafs) Claude tarafından olduğu gibi
    aktarılır; burada değiştirilmez. Dönüş: ({(sure, ayet): metin}, üst bilgi). Dosya yoksa
    (None, {}). Anahtar, ayet numarası veya metin bozuksa ValueError."""
    return ayet_onbellegi_yukle(yol or KURAN_METNI, arapca=True)


def meal_yukle(yol: Path | None = None) -> tuple[dict[tuple[int, int], str] | None, dict]:
    """Ayet kartlarının Diyanet meali: kaynaklar/meal-diyanet.yaml (quran.ai, tr-diyanet; K-025).
    Dönüş ve hatalar kuran_metni_yukle gibidir."""
    return ayet_onbellegi_yukle(yol or MEAL_DIYANET, arapca=False)


def ayet_onbellegi_yukle(yol: Path, arapca: bool) -> tuple[dict[tuple[int, int], str] | None, dict]:
    if not yol.exists():
        return None, {}
    veri = yaml_oku(yol) or {}
    ust = {k: v for k, v in veri.items() if k != "ayetler"}
    sorunlar, metin = [], {}
    for anahtar, deger in (veri.get("ayetler") or {}).items():
        m = re.fullmatch(r"(\d+):(\d+)", str(anahtar))
        if not m:
            sorunlar.append(f"geçersiz anahtar '{anahtar}' (beklenen 'sure:ayet')")
            continue
        sure, ayet = int(m.group(1)), int(m.group(2))
        if not (1 <= sure <= 114 and 1 <= ayet <= AYET_SAYILARI[sure - 1]):
            sorunlar.append(f"'{anahtar}': böyle bir ayet yok")
            continue
        if not isinstance(deger, str) or not deger.strip():
            sorunlar.append(f"'{anahtar}': metin boş")
            continue
        if arapca and not _YALNIZ_ARAPCA.match(deger):
            sorunlar.append(f"'{anahtar}': metin Arapça dışı karakter içeriyor")
            continue
        metin[(sure, ayet)] = deger
    for alan in ("kaynak", "baski"):
        if not ust.get(alan):
            sorunlar.append(f"üst bilgide '{alan}' eksik")
    if sorunlar:
        raise ValueError(f"{goreli(yol)}: " + "; ".join(sorunlar))
    return metin, ust


def aralik_metni(metinler: list[str]) -> str:
    """Bir ayet aralığının metinlerini birleştirir; art arda gelen aynı metin (birden çok ayeti
    tek cümleyle çeviren meallerde) bir kez yazılır."""
    sonuc: list[str] = []
    for m in metinler:
        if not sonuc or sonuc[-1] != m:
            sonuc.append(m)
    return " ".join(sonuc)


def kart_meali(veri: dict, meal: dict | None) -> str | None:
    """Ayet kartının meali: Diyanet önbelleğinden (K-025, K-027), kartın ayet aralığı için.
    Önbellek yoksa veya bir ayet eksikse None."""
    sure = (veri.get("sure") or {}).get("numara")
    ay = veri.get("ayetler") or {}
    bas, son = ay.get("baslangic"), ay.get("bitis")
    if meal is None or not all(isinstance(x, int) for x in (sure, bas, son)):
        return None
    parcalar = [meal.get((sure, a)) for a in range(bas, son + 1)]
    return None if None in parcalar else aralik_metni(parcalar)


# --- Arapça kelimeler ve vurgular (K-027) -------------------------------------

_ARAP_HARF = re.compile("[\u0621-\u064A\u0671-\u06D3]")
_ARAPCA_REF = re.compile(r"^(\d+):(\d+):(\d+)(?:-(\d+))?$")


def arapca_kelimeler(metin: str) -> list[tuple[str, int | None]]:
    """Ayet metnini boşluklardan böler: [(parça, kelime no)]. Harf içermeyen parçalar (durak ve
    secde işaretleri) sayılmaz, kelime no'ları None olur. Metin değiştirilmez."""
    sonuc, no = [], 0
    for parca in metin.split():
        if _ARAP_HARF.search(parca):
            no += 1
            sonuc.append((parca, no))
        else:
            sonuc.append((parca, None))
    return sonuc


def arapca_ref_coz(ref: str) -> tuple[int, int, int, int] | None:
    """'51:1:1-2' → (51, 1, 1, 2); '95:1:1' → (95, 1, 1, 1)."""
    m = _ARAPCA_REF.match(str(ref))
    if not m:
        return None
    s, a, k1 = int(m.group(1)), int(m.group(2)), int(m.group(3))
    return s, a, k1, int(m.group(4) or k1)


def vurgu_ogeleri(vurgu: list | None) -> list[dict]:
    """Kartın 'vurgu' listesi: [{'meal': ifade, 'arapca': [ref, ...]}] (eski düz metin de olur)."""
    return [v if isinstance(v, dict) else {"meal": str(v)} for v in vurgu or []]


def arapca_renkleri(vurgu: list | None) -> dict[tuple[int, int, int], int]:
    """(sure, ayet, kelime) → vurgunun sırası (renk). Çakışmada ilk vurgu kazanır."""
    renk: dict[tuple[int, int, int], int] = {}
    for i, v in enumerate(vurgu_ogeleri(vurgu)):
        for ref in v.get("arapca") or []:
            coz = arapca_ref_coz(ref)
            if coz:
                s, a, k1, k2 = coz
                for k in range(k1, k2 + 1):
                    renk.setdefault((s, a, k), i)
    return renk


# --- Hadis önbelleği (sunnah.com, K-024) -------------------------------------

HADIS_METNI = KOK / "kaynaklar" / "hadis-metni.yaml"
SUNNAH_REF = re.compile(r"^([a-z0-9]+):([0-9A-Za-z.]+)$")


def hadis_metni_yukle(yol: Path | None = None) -> tuple[dict[str, dict] | None, dict]:
    """Kartların andığı hadisler: kaynaklar/hadis-metni.yaml. Metin sunnah.com API'sinden
    araclar/hadis_al.py ile olduğu gibi aktarılır; elle yazılmaz. Dönüş: ({'bukhari:1': kayıt},
    üst bilgi). Dosya yoksa (None, {})."""
    yol = yol or HADIS_METNI
    if not yol.exists():
        return None, {}
    veri = yaml_oku(yol) or {}
    ust = {k: v for k, v in veri.items() if k != "hadisler"}
    sorunlar, hadisler = [], {}
    for ref, kayit in (veri.get("hadisler") or {}).items():
        if not SUNNAH_REF.match(str(ref)) or not isinstance(kayit, dict):
            sorunlar.append(f"geçersiz kayıt '{ref}' (beklenen 'koleksiyon:numara')")
            continue
        if not (kayit.get("arapca") or kayit.get("ingilizce")):
            sorunlar.append(f"'{ref}': metin yok")
            continue
        hadisler[str(ref)] = kayit
    if not ust.get("kaynak"):
        sorunlar.append("üst bilgide 'kaynak' eksik")
    if sorunlar:
        raise ValueError(f"{goreli(yol)}: " + "; ".join(sorunlar))
    return hadisler, ust


def hadis_atiflari(kart: "Kart") -> list[str]:
    """Kartın andığı hadislerin sunnah.com kimlikleri: kartın 'sunnah' alanı ve tema kartında veçhe
    yerlerinin (misâllerin) 'sunnah' listeleri (K-062); sırayla, tekrarsız."""
    refs = [kart.veri["sunnah"]] if isinstance(kart.veri.get("sunnah"), str) else []
    for x in kart.veri.get("vecheler") or []:
        for y in x.get("yerler") or []:
            refs.extend(y.get("sunnah") or [])
    return list(dict.fromkeys(refs))


def kart_olgu_atiflari(veri: dict) -> list[tuple[dict, dict | None]]:
    """Kartın olgu atıfları (K-049): (atıf, veçhe) çiftleri; kart düzeyindekilerde veçhe None.
    Hadis tema kartında ve derleme ayet kartında atıf veçhede de durabilir (yeri veçhenin yeridir)."""
    sonuc = [(x, None) for x in veri.get("olgular") or [] if isinstance(x, dict)]
    for vc in veri.get("vecheler") or []:
        if isinstance(vc, dict):
            sonuc += [(x, vc) for x in vc.get("olgular") or [] if isinstance(x, dict)]
    return sonuc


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


def araliklar_ortusur(a: str, b: str) -> bool:
    """İki cümle kimliği ya da aralığı aynı bölümde örtüşüyor mu."""
    x, y = metin_araligi(a), metin_araligi(b)
    return bool(x and y and x[0] == y[0] and x[1] <= y[2] and y[1] <= x[2])


def derleme_mi(veri: dict) -> bool:
    """Derleme ayet kartı mı (K-047, ör. ayet.mucizeler): ayetler veçhelerde, kartın kendi aralığı yok."""
    return bool(veri.get("vecheler")) and not veri.get("sure")


def ayet_parcalari(veri: dict) -> list[dict]:
    """Ayet kartının ayet aralıkları; her biri {'sure': {...}, 'ayetler': {...}, 'vurgu': ...}.
    Tekil kart kendisini, derleme kartı veçhelerinin 'ayet_yerleri'ni verir (K-047)."""
    if derleme_mi(veri):
        return [y for x in veri["vecheler"] for y in x.get("ayet_yerleri") or []]
    return [veri]


def parca_ayetleri(parca: dict) -> list[tuple[int, int]]:
    """Bir ayet aralığının (sure, ayet) çiftleri; alanlar eksik ya da bozuksa boş."""
    sure = (parca.get("sure") or {}).get("numara")
    ay = parca.get("ayetler") or {}
    bas, son = ay.get("baslangic"), ay.get("bitis")
    if not all(isinstance(x, int) for x in (sure, bas, son)):
        return []
    return [(sure, a) for a in range(bas, son + 1)]


def ayet_listesi(ayetler: list[tuple[int, int]]) -> str:
    """[(51, 1), (51, 2), (52, 4)] → '51:1-2, 52:4' (quran.ai fetch_quran'a verilecek biçim)."""
    parcalar, sirali = [], sorted(set(ayetler))
    i = 0
    while i < len(sirali):
        sure, bas = sirali[i]
        son = bas
        while i + 1 < len(sirali) and sirali[i + 1] == (sure, son + 1):
            i += 1
            son += 1
        parcalar.append(f"{sure}:{bas}" if bas == son else f"{sure}:{bas}-{son}")
        i += 1
    return ", ".join(parcalar)


_SIRA_SAYI = {ad: i for i, ad in enumerate(
    ["Birinci", "İkinci", "Üçüncü", "Dördüncü", "Beşinci", "Altıncı", "Yedinci", "Sekizinci", "Dokuzuncu",
     "Onuncu", "Onbirinci", "Onikinci", "Onüçüncü", "Ondördüncü", "Onbeşinci", "Onaltıncı", "Onyedinci",
     "Onsekizinci", "Ondokuzuncu", "Yirminci"], 1)}


def yer_ozeti(bolumler: list[str]) -> str:
    """Veçhe yerlerini kısa yazar (K-039): 'Birinci Misâl, İkinci Misâl, Dördüncü Misâl' → 'Misâl 1–2, 4'.
    Sıra sayısıyla biten bölüm adları ('… Misâl', '… Hâdise') ön ekine göre toplanır; ötekiler bir kez yazılır."""
    gruplar: dict[str, list[int]] = {}
    sira: list[str] = []
    for b in dict.fromkeys(bolumler):
        m = re.fullmatch(r"(.*?)(\S+) (Misâl|Hâdise)", b)
        if m and m.group(2) in _SIRA_SAYI:
            anahtar = f"{m.group(1)}{m.group(3)}"
            if anahtar not in gruplar:
                gruplar[anahtar] = []
                sira.append(anahtar)
            gruplar[anahtar].append(_SIRA_SAYI[m.group(2)])
        else:
            sira.append(b)
    parca = []
    for s in sira:
        if s not in gruplar:
            parca.append(s)
            continue
        say = sorted(set(gruplar[s]))
        araliklar, bas = [], say[0]
        for onceki, x in zip(say, say[1:] + [None]):
            if x != onceki + 1:
                araliklar.append(str(bas) if bas == onceki else f"{bas}–{onceki}")
                bas = x
        parca.append(f"{s} {', '.join(araliklar)}")
    return ", ".join(parca)


# --- Risale-i Nur sırası -------------------------------------------------------------------------
# Çizgeler Külliyat'taki yerlerine göre dizilir: önce eser, sonra bölümler kitap sırasıyla. Eser sırası
# Külliyat'ın ana ciltleri; ötekiler sonra, adlarına göre.
ESER_SIRASI = ["sozler", "mektubat", "lemalar", "sualar", "mesnevi-i-nuriye", "isaratul-icaz",
               "barla-lahikasi", "kastamonu-lahikasi", "emirdag-lahikasi", "tarihce-i-hayat",
               "asa-yi-musa", "sikke-i-tasdik-i-gaybi", "zulfikar", "tilsimlar", "siracun-nur"]
ESER_ADI = {"sozler": "Sözler", "mektubat": "Mektubat", "lemalar": "Lem'alar", "sualar": "Şualar",
            "mesnevi-i-nuriye": "Mesnevî-i Nuriye", "isaratul-icaz": "İşaratü'l-İ'caz",
            "barla-lahikasi": "Barla Lâhikası", "kastamonu-lahikasi": "Kastamonu Lâhikası",
            "emirdag-lahikasi": "Emirdağ Lâhikası", "tarihce-i-hayat": "Tarihçe-i Hayat",
            "asa-yi-musa": "Asâ-yı Mûsâ", "sikke-i-tasdik-i-gaybi": "Sikke-i Tasdik-i Gaybî"}
# Sayısız bölüm adlarının kardeşleri arasındaki yeri: mukaddime başta, hâtime/netice ve zeyl sonda.
# Onuncu Söz'de On iki Sûret Mukaddime'den önce gelir (eklentinin bölüm ağacı).
_BOLUM_ONCELIGI = {"on-iki-suret": -1, "mukaddime": 0, "ihtar": 0, "hatime": 90, "zeyl": 95, "parca": 95}
_SIRA_KELIME = {k: i for i, k in enumerate(
    ["birinci", "ikinci", "ucuncu", "dorduncu", "besinci", "altinci", "yedinci", "sekizinci", "dokuzuncu",
     "onuncu", "onbirinci", "onikinci", "onucuncu", "ondorduncu", "onbesinci", "onaltinci", "onyedinci",
     "onsekizinci", "ondokuzuncu", "yirminci"], 1)}


def _bolum_anahtari(parca: str) -> tuple:
    m = re.fullmatch(r"c(\d+)(?:\.\.c?\d+)?", parca)
    if m:                                    # cümle: bölümün kendi cümleleri alt bölümlerinden önce gelir
        return (0, 0, int(m.group(1)), "")
    kelimeler = parca.split("-")
    oncelik = next((v for k, v in _BOLUM_ONCELIGI.items() if parca == k or parca.startswith(k + "-")), 50)
    if any(k in ("netice", "hulasasi", "hatimesi") for k in kelimeler):
        oncelik = 90
    sayi = int(kelimeler[-1]) if kelimeler[-1].isdigit() else _SIRA_KELIME.get(kelimeler[0], 0)
    return (1, oncelik, sayi, parca)


def risale_sirasi(metin_id: str | None) -> tuple:
    """Bir e-Risale cümle kimliğinin Külliyat'taki sıra anahtarı (ör. sozler/10/on-iki-hakikat/hakikat-09/c007)."""
    if not metin_id:
        return (len(ESER_SIRASI) + 1, "", ())
    eser, *bolumler = str(metin_id).split("/")
    sira = ESER_SIRASI.index(eser) if eser in ESER_SIRASI else len(ESER_SIRASI)
    return (sira, eser, tuple(_bolum_anahtari(p) for p in bolumler))
