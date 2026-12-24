"""Korpus katmanı: kayıt, dosya yolları ve ayrıştırıcılar (K-022).

Ham dosyalar depoya girmez; veri/korpus/<ad>/ altında durur (NIZAM_VERI ortam değişkeni varsa
onun altında, ör. sunucuda D:\\nizam\\veri\\korpus\\<ad>\\). Bu modül dosyaları okur ama hiçbir
metni değiştirmez: türetilen her şey (harf iskeleti, besmele işareti) ayrı bir alandır.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import unicodedata
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator

import ortak

KORPUS_KAYDI = ortak.KOK / "kaynaklar" / "korpuslar.yaml"


# --- Kayıt ve yollar --------------------------------------------------------

def veri_koku() -> Path:
    deger = os.environ.get("NIZAM_VERI")
    return Path(deger) if deger else ortak.KOK / "veri"


def korpus_dizini(ad: str) -> Path:
    return veri_koku() / "korpus" / ad


def kayit_oku(yol: Path | None = None) -> dict[str, dict]:
    """Korpus kaydı. NIZAM_KORPUS_KAYDI ortam değişkeni başka bir kayıt dosyası gösterebilir
    (testler, sentetik dosyalarla özet denetimine takılmadan çalışsın diye)."""
    yol = yol or Path(os.environ.get("NIZAM_KORPUS_KAYDI") or KORPUS_KAYDI)
    veri = ortak.yaml_oku(yol) or {}
    return veri.get("korpuslar") or {}


def dosya_yolu(ad: str, tanim: dict) -> Path:
    if tanim.get("edinim") == "depoda":
        return ortak.KOK / tanim["dosya"]
    return korpus_dizini(ad) / tanim["dosya"]


def sha256(yol: Path) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for parca in iter(lambda: f.read(1 << 20), b""):
            h.update(parca)
    return h.hexdigest()


# --- Harf iskeleti (arama ve karşılaştırma için türetilmiş biçim) -----------
#
# Hareke, Kur'an işaretleri, tatvil, hemze ve rakamlar atılır; elif, vav ve ya'nın yazım
# çeşitleri tek harfe indirilir. İki ayrı imlanın (ör. quran.ai'ın QPC metni ile Tanzil'in
# Osmanlı imlası) aynı ayeti yazıp yazmadığı bu iskelet üzerinden karşılaştırılır.

_ISARETLER = re.compile(
    "[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u08D3-\u08FF"
    "\u0640\u0621\u0654\u0655\u0660-\u0669\u06F0-\u06F9]"
)
_HARFLER = str.maketrans({
    "\u0622": "\u0627", "\u0623": "\u0627", "\u0625": "\u0627",   # آ أ إ → ا
    "\u0671": "\u0627", "\u0672": "\u0627", "\u0673": "\u0627",   # ٱ ٲ ٳ → ا
    "\u0624": "\u0648",                                           # ؤ → و
    "\u0626": "\u064A", "\u0649": "\u064A", "\u06CC": "\u064A",   # ئ ى ی → ي
    "\u06A9": "\u0643", "\u06C1": "\u0647",                       # ک → ك, ہ → ه
})


def iskelet(metin: str) -> str:
    """Harf iskeleti; kelimeler tek boşlukla ayrılır."""
    t = unicodedata.normalize("NFC", metin)
    t = _ISARETLER.sub("", t).translate(_HARFLER)
    return " ".join(t.split())


def iskelet_esit(a: str, b: str) -> bool:
    """İki metin harf iskeletinde (boşluklar yok sayılarak) aynı mı?"""
    return iskelet(a).replace(" ", "") == iskelet(b).replace(" ", "")


# --- Kur'an metni -----------------------------------------------------------

@dataclass
class KuranMetni:
    ayetler: dict[tuple[int, int], str]
    surum: str | None = None
    ust_bilgi: list[str] = field(default_factory=list)


def _sayilari_denetle(ayetler: dict[tuple[int, int], str], kaynak: str) -> None:
    sayac: dict[int, int] = {}
    for s, _ in ayetler:
        sayac[s] = sayac.get(s, 0) + 1
    sorunlar = []
    for s in range(1, 115):
        beklenen = ortak.AYET_SAYILARI[s - 1]
        if sayac.get(s, 0) != beklenen:
            sorunlar.append(f"{s}. sure: {sayac.get(s, 0)} ayet (beklenen {beklenen})")
    if sorunlar:
        raise ValueError(f"{kaynak}: ayet sayıları tutmuyor: " + "; ".join(sorunlar[:5])
                         + (" ..." if len(sorunlar) > 5 else ""))


def tanzil_oku(yol: Path, bos_izinli: bool = False) -> KuranMetni:
    """Tanzil 'txt-2' biçimi (Kur'an metni ve çeviriler): her satır 'sure|ayet|metin'; '#' ile
    başlayan satırlar lisans notu.

    Metin olduğu gibi döner (Tanzil lisansı: değiştirilemez). Bozuk satır, eksik veya fazla
    ayet ValueError verir; böylece indirilen dosya yerine gelen bir hata sayfası da yakalanır.
    bos_izinli: çevirilerde bir ayetin metni boş olabilir (önceki ayetle birlikte çevrilmişse)."""
    ayetler: dict[tuple[int, int], str] = {}
    ust: list[str] = []
    with open(yol, encoding="utf-8-sig") as f:
        for no, satir in enumerate(f, 1):
            satir = satir.rstrip("\r\n")
            if not satir.strip():
                continue
            if satir.startswith("#"):
                ust.append(satir)
                continue
            parcalar = satir.split("|", 2)
            if len(parcalar) != 3 or not parcalar[0].isdigit() or not parcalar[1].isdigit():
                raise ValueError(f"{yol.name}:{no}: 'sure|ayet|metin' biçiminde değil")
            anahtar = (int(parcalar[0]), int(parcalar[1]))
            if anahtar in ayetler:
                raise ValueError(f"{yol.name}:{no}: {anahtar[0]}:{anahtar[1]} iki kez geçiyor")
            if not parcalar[2].strip() and not bos_izinli:
                raise ValueError(f"{yol.name}:{no}: metin boş")
            ayetler[anahtar] = parcalar[2]
    _sayilari_denetle(ayetler, yol.name)
    surum = None
    for s in ust:
        m = (re.search(r"Tanzil Quran Text \(([^)]+)\)", s)
             or re.search(r"(?:Version|Last Update)\s*:\s*(.+)$", s, re.I))
        if m:
            surum = m.group(1).strip()
            break
    return KuranMetni(ayetler, surum, ust)


def besmele_ofsetleri(ayetler: dict[tuple[int, int], str]) -> dict[tuple[int, int], int]:
    """Metni besmeleyle başlayan 1. ayetler: {(sure, 1): ayetin asıl başladığı karakter konumu}.

    Tanzil, Fâtiha ve Tevbe dışındaki surelerin 1. ayetine besmeleyi ekler. Besmele, Fâtiha'nın
    1. ayetiyle harf iskeletinde karşılaştırılarak bulunur (yazımı surelerde küçük farklar
    gösterebilir, ör. bir şedde). Metin değiştirilmez; yalnız konum döner."""
    besmele = ayetler.get((1, 1))
    if not besmele:
        return {}
    n = len(besmele.split())
    hedef = iskelet(besmele).replace(" ", "")
    ofsetler = {}
    for (s, a), metin in ayetler.items():
        if a != 1 or s in (1, 9):
            continue
        m = re.match(r"\s*(?:\S+\s+){%d}" % n, metin)
        if m and iskelet(metin[:m.end()]).replace(" ", "") == hedef:
            ofsetler[(s, a)] = m.end()
    return ofsetler


# --- Quranic Arabic Corpus (morfoloji, v0.4) ---------------------------------
#
# Satır biçimi: '(sure:ayet:kelime:parça)<TAB>biçim<TAB>etiket<TAB>özellikler'
# Biçim ve kökler Buckwalter harf çevirisiyle yazılır. Özellikler '|' ile ayrılır:
# ilk öğe parça türü (PREFIX, STEM, SUFFIX), sonra 'POS:..', 'LEM:..', 'ROOT:..' ve diğerleri.

@dataclass
class QacParca:
    sure: int
    ayet: int
    kelime: int
    parca: int
    bicim: str          # Buckwalter
    etiket: str         # ör. N, V, P, PRON
    tip: str            # PREFIX | STEM | SUFFIX
    ozellikler: str     # ham özellik dizisi
    pos: str | None
    lemma: str | None   # Buckwalter
    kok: str | None     # Buckwalter


_QAC_KONUM = re.compile(r"^\((\d+):(\d+):(\d+):(\d+)\)$")


def qac_oku(yol: Path) -> Iterator[QacParca]:
    with open(yol, encoding="utf-8-sig") as f:
        for no, satir in enumerate(f, 1):
            satir = satir.rstrip("\r\n")
            if not satir.strip() or satir.startswith("#") or satir.startswith("LOCATION"):
                continue
            alanlar = satir.split("\t")
            m = _QAC_KONUM.match(alanlar[0]) if alanlar else None
            if len(alanlar) != 4 or not m:
                raise ValueError(f"{yol.name}:{no}: QAC satırı ayrıştırılamadı")
            ozellik = alanlar[3].split("|")
            degerler = dict(o.split(":", 1) for o in ozellik if ":" in o)
            yield QacParca(
                *(int(x) for x in m.groups()), bicim=alanlar[1], etiket=alanlar[2],
                tip=ozellik[0], ozellikler=alanlar[3], pos=degerler.get("POS"),
                lemma=degerler.get("LEM"), kok=degerler.get("ROOT"),
            )


def qac_surum(yol: Path) -> str | None:
    with open(yol, encoding="utf-8-sig") as f:
        for satir in f:
            if not satir.startswith("#"):
                break
            m = re.search(r"version\s+([\d.]+)", satir, re.I)
            if m:
                return m.group(1)
    return None


# Buckwalter harf çevirisi → Arap harfi (yalnız harfler; kökleri göstermek için).
_BUCKWALTER = {
    "'": "\u0621", "|": "\u0622", ">": "\u0623", "&": "\u0624", "<": "\u0625", "}": "\u0626",
    "A": "\u0627", "b": "\u0628", "p": "\u0629", "t": "\u062A", "v": "\u062B", "j": "\u062C",
    "H": "\u062D", "x": "\u062E", "d": "\u062F", "*": "\u0630", "r": "\u0631", "z": "\u0632",
    "s": "\u0633", "$": "\u0634", "S": "\u0635", "D": "\u0636", "T": "\u0637", "Z": "\u0638",
    "E": "\u0639", "g": "\u063A", "f": "\u0641", "q": "\u0642", "k": "\u0643", "l": "\u0644",
    "m": "\u0645", "n": "\u0646", "h": "\u0647", "w": "\u0648", "Y": "\u0649", "y": "\u064A",
}


def bw_harfler(bw: str | None) -> str | None:
    """Buckwalter kök → bitişik Arap harfleri (ör. 'ksm' → kef, sin, mim)."""
    if bw is None:
        return None
    return "".join(_BUCKWALTER.get(c, c) for c in bw)


# --- sunnah.com (hadis, K-024) ------------------------------------------------
#
# API: https://api.sunnah.com/v1/ ; anahtar 'X-API-Key' başlığıyla gönderilir (anahtar,
# github.com/sunnah-com/api üzerinden istenir ve depoya asla yazılmaz; SUNNAH_API_KEY ortam
# değişkeninden okunur). sunnah.com toplu kopyalamayı ve bütün kitapların başka sitede yayımını
# yasaklar, tek tek hadislerin öğretim ve sunum amacıyla alıntılanmasına izin verir: tam koleksiyonlar
# yalnız yerelde/sunucuda durur (yayin: hayir); kartların andığı hadisler depodaki önbellektedir.

SUNNAH_API = "https://api.sunnah.com/v1/"
SUNNAH_AJAN = "sanattaki-intizam/1.0 (+https://github.com/meaningshare/sanattaki-intizam)"


def sunnah_api(yol: str, parametreler: dict, anahtar: str, zaman_asimi: int = 60) -> dict:
    """sunnah.com API'sine bir GET isteği; JSON yanıtı döner."""
    url = SUNNAH_API + yol.lstrip("/")
    if parametreler:
        url += "?" + urllib.parse.urlencode(parametreler, safe=":,")
    istek = urllib.request.Request(url, headers={"X-API-Key": anahtar, "User-Agent": SUNNAH_AJAN,
                                                 "Accept": "application/json"})
    with urllib.request.urlopen(istek, timeout=zaman_asimi) as yanit:
        return json.loads(yanit.read().decode("utf-8"))


def sunnah_kaydi(h: dict) -> dict:
    """API'nin hadis nesnesi → projenin kaydı. Metinler olduğu gibi; dereceler derecelendirenle."""
    diller = {x.get("lang"): x for x in h.get("hadith") or []}
    en, ar = diller.get("en") or {}, diller.get("ar") or {}
    ref = f"{h['collection']}:{h['hadithNumber']}"
    return {
        "koleksiyon": h["collection"],
        "numara": str(h["hadithNumber"]),
        "kitap_no": None if h.get("bookNumber") is None else str(h["bookNumber"]),
        "bab_no": h.get("chapterId"),
        "bab_ar": ar.get("chapterTitle"),
        "bab_en": en.get("chapterTitle"),
        "arapca": ar.get("body"),
        "ingilizce": en.get("body"),
        "dereceler": [{"dil": dil, "derecelendiren": g.get("graded_by"), "derece": g.get("grade")}
                      for dil, x in diller.items() for g in x.get("grades") or []],
        "urn_ar": ar.get("urn"),
        "urn_en": en.get("urn"),
        "url": f"https://sunnah.com/{ref}",
    }


def sunnah_dizini_oku(dizin: Path) -> Iterator[dict]:
    """veri/korpus/sunnah-com/koleksiyonlar/*.jsonl: her satır API'nin bir hadis nesnesi."""
    for yol in sorted(dizin.glob("*.jsonl")):
        with open(yol, encoding="utf-8") as f:
            for no, satir in enumerate(f, 1):
                if not satir.strip():
                    continue
                try:
                    h = json.loads(satir)
                    yield sunnah_kaydi(h)
                except (json.JSONDecodeError, KeyError) as e:
                    raise ValueError(f"{yol.name}:{no}: hadis kaydı okunamadı ({e})")
