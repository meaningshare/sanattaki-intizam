"""Keşif katmanı: kartlar arasında bağlantı ADAYI öneren yöntemler (K-023).

Bir aday bir iddia değildir: "bu iki karta bir insan baksın" önerisidir. Türü, yönü ve dayanağı
inceleyen kişi seçer; kabul edilen aday bir bağlantı dosyasına girer (bağlantının 'aday' alanı),
reddedilen veya ertelenen aday adaylar/kararlar.yaml dosyasına yazılır. Böylece her yöntemin
isabeti ölçülebilir.

Kurallar
  * Yalnız aralarında en az bir bağlantı türü tanımlı kart çiftleri önerilir
    (sema/baglanti_turleri.yaml); dışlanan türler (K-003) hiçbir zaman önerilmez.
  * Aday kimliği kararlıdır: 'yontem:kart1~kart2' (kartlar alfabetik). Kartlar değişse de aynı
    çift aynı kimliği alır; kararlar bu kimliğe bağlanır.
  * Her aday, neden önerildiğini gösteren bir kanıt taşır (ortak kavramlar, ortak terimler...).

Yeni yöntem eklemek: Aday listesi döndüren bir fonksiyon yazıp YONTEMLER sözlüğüne ekleyin ve
notlar/mimari.md'deki yöntem tablosunu güncelleyin.
"""
from __future__ import annotations

import math
import re
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from itertools import combinations

from cizge import Cizge, cift_kimligi, kart_metni


@dataclass
class Aday:
    yontem: str
    a: str
    b: str
    skor: float
    kanit: dict
    tur_onerisi: str | None = None
    olasi_turler: list[dict] = field(default_factory=list)
    durum: str = "bekliyor"          # bekliyor | kabul | bagli | reddedildi | ertelendi
    karar: dict | None = None

    @property
    def kimlik(self) -> str:
        return f"{self.yontem}:{self.a}~{self.b}"


def _cift(c: Cizge, yontem: str, x: str, y: str, skor: float, kanit: dict,
          tur_onerisi: str | None = None, yalniz_ekip_yorumu: bool = False) -> Aday | None:
    """Kart çiftinden aday kurar; aralarında kurulabilecek bir tür yoksa None.
    yalniz_ekip_yorumu: yöntemin kanıtı (ortak kavram, benzer kelimeler) ancak bir ekip yorumuna dayanak
    olabilir; yalnız metinle ya da tefsirle kurulabilen türler (anlatir) önerilmez (K-037)."""
    a, b = sorted((x, y))
    olasi = c.olasi_turler(a, b)
    if yalniz_ekip_yorumu:
        olasi = [t for t in olasi if t["ekip_yorumu_olur"]]
    if not olasi:
        return None
    return Aday(yontem, a, b, round(skor, 4), kanit, tur_onerisi, olasi)


# --- Yöntem 1: ortak kavram --------------------------------------------------

def ortak_kavram(c: Cizge) -> list[Aday]:
    """Aynı kavrama bağlı kart çiftleri. Skor: ortak kavramların ağırlığı / birleşimin ağırlığı;
    nadir kavram daha ağır basar (ağırlık = log(kart sayısı / kavramın kart sayısı) + 1)."""
    df = Counter(k for bag in c.kart_kavram.values() for k in bag)
    n = max(len(c.kartlar), 1)
    agirlik = {k: math.log(n / d) + 1 for k, d in df.items()}
    sonuc = []
    for x, y in combinations(sorted(c.kart_kavram), 2):
        ortak = set(c.kart_kavram[x]) & set(c.kart_kavram[y])
        if not ortak:
            continue
        birlesim = set(c.kart_kavram[x]) | set(c.kart_kavram[y])
        skor = sum(agirlik[k] for k in ortak) / sum(agirlik[k] for k in birlesim)
        # İki yasa aynı kalıp kavramına yasa.kalip eşlemesiyle bağlıysa: 'ayni_kalip'
        tur = None
        if c.kartlar[x].tur == c.kartlar[y].tur == "yasa" and any(
            "eslesme:yasa.kalip" in c.kart_kavram[x][k] and "eslesme:yasa.kalip" in c.kart_kavram[y][k]
            for k in ortak
        ):
            tur = "ayni_kalip"
        kanit = {"ortak_kavramlar": sorted(ortak),
                 "nereden": {k: sorted(c.kart_kavram[x][k] | c.kart_kavram[y][k]) for k in sorted(ortak)}}
        aday = _cift(c, "ortak_kavram", x, y, skor, kanit, tur, yalniz_ekip_yorumu=True)
        if aday:
            sonuc.append(aday)
    return sonuc


# --- Yöntem 2: ortak ayet ---------------------------------------------------

def ortak_ayet(c: Cizge) -> list[Aday]:
    """Aynı ayetleri anan kartlar (ör. hadis kartının Kur'an atfı ile o ayetin kartı).
    Skor: ortak ayet sayısı / küçük kartın ayet sayısı. Ayet → hadis çiftinde 'anlatir' önerilir;
    dayanağı (metin mi, tefsir mi) inceleyen belirler."""
    ayetler = {k: {(s, a) for s, a, _ in v} for k, v in c.kart_ayet.items()}
    sonuc = []
    for x, y in combinations(sorted(ayetler), 2):
        ortak = ayetler[x] & ayetler[y]
        if not ortak:
            continue
        turler = {c.kartlar[x].tur, c.kartlar[y].tur}
        tur = "anlatir" if turler == {"ayet", "hadis"} else None
        skor = len(ortak) / min(len(ayetler[x]), len(ayetler[y]))
        aday = _cift(c, "ortak_ayet", x, y, skor, {"ortak_ayetler": [f"{s}:{a}" for s, a in sorted(ortak)]}, tur)
        if aday:
            sonuc.append(aday)
    return sonuc


# --- Yöntem 3: metin benzerliği (TF-IDF) ------------------------------------

_DURAK = set("""
ve veya ile ki de da bir bu şu o onu onun ona için gibi kadar daha en çok her hiç ne
mi mı mu mü ise ama fakat yani olan olarak olur olan olduğu olduğunu sonra önce üzere
bütün tüm aynı diye kendi kendisi ancak bile değil var yok ise şey şeyi şeyin
""".split())


_DUZELTME = str.maketrans("âîûÂÎÛ", "aiuaiu")


def _sadelestir(metin: str) -> str:
    """Türkçe küçük harf (I → ı, İ → i); düzeltme işareti atılır (â → a)."""
    metin = unicodedata.normalize("NFC", metin).translate(_DUZELTME)
    return metin.replace("I", "ı").replace("İ", "i").lower()


def terimler(metin: str, kok_uzunlugu: int = 5) -> list[str]:
    """Kaba Türkçe gövdeleme: kelimenin ilk 5 harfi ('frekansta' → 'freka')."""
    sonuc = []
    for kelime in re.findall(r"[a-zçğıöşü]+", _sadelestir(metin)):
        if len(kelime) < 3 or kelime in _DURAK:
            continue
        sonuc.append(kelime[:kok_uzunlugu])
    return sonuc


def metin_benzerligi(c: Cizge, en_az: float = 0.12, komsu: int = 3) -> list[Aday]:
    """Kart metinleri arasında TF-IDF kosinüs benzerliği. Her kart için en yakın 'komsu' kart
    (yalnız bağlanabilir çiftler) ve skoru en_az üzerindekiler. Kanıt: skora en çok katkı veren
    ortak terimler."""
    belgeler = {kid: Counter(terimler(kart_metni(k))) for kid, k in c.kartlar.items()}
    belgeler = {k: v for k, v in belgeler.items() if v}
    n = len(belgeler)
    df = Counter(t for v in belgeler.values() for t in v)
    idf = {t: math.log((n + 1) / (d + 1)) + 1 for t, d in df.items()}
    vektor = {}
    for kid, sayac in belgeler.items():
        v = {t: (1 + math.log(s)) * idf[t] for t, s in sayac.items()}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        vektor[kid] = {t: x / norm for t, x in v.items()}
    ters = defaultdict(list)
    for kid, v in vektor.items():
        for t, x in v.items():
            ters[t].append((kid, x))

    skorlar: dict[tuple[str, str], float] = {}
    for kid, v in vektor.items():
        toplam = Counter()
        for t, x in v.items():
            for diger, y in ters[t]:
                if diger != kid:
                    toplam[diger] += x * y
        adaylar = [(d, s) for d, s in toplam.items()
                   if s >= en_az and any(t["ekip_yorumu_olur"] for t in c.olasi_turler(*sorted((kid, d))))]
        for d, s in sorted(adaylar, key=lambda p: -p[1])[:komsu]:
            skorlar[tuple(sorted((kid, d)))] = s

    sonuc = []
    for (x, y), s in skorlar.items():
        katki = sorted(((vektor[x][t] * vektor[y][t], t) for t in set(vektor[x]) & set(vektor[y])), reverse=True)
        kanit = {"ortak_terimler": [t for _, t in katki[:8]]}
        aday = _cift(c, "metin_benzerligi", x, y, s, kanit, yalniz_ekip_yorumu=True)
        if aday:
            sonuc.append(aday)
    return sonuc


YONTEMLER = {
    "ortak_kavram": ortak_kavram,
    "ortak_ayet": ortak_ayet,
    "metin_benzerligi": metin_benzerligi,
}


def adaylari_uret(c: Cizge, yontemler: list[str] | None = None) -> list[Aday]:
    """Bütün yöntemleri çalıştırır ve her adayın durumunu belirler:
    kabul (bir bağlantı bu adaydan doğmuş), bagli (kartlar zaten bağlı), reddedildi/ertelendi
    (adaylar/kararlar.yaml), yoksa bekliyor."""
    bagli = c.bagli_ciftler()
    kabul = {(b.veri.get("aday") or {}).get("kimlik") for b in c.baglantilar}
    sonuc = []
    for ad in yontemler or list(YONTEMLER):
        for aday in YONTEMLER[ad](c):
            if aday.kimlik in kabul:
                aday.durum = "kabul"
            elif cift_kimligi(aday.a, aday.b) in bagli:
                aday.durum = "bagli"
            elif aday.kimlik in c.kararlar:
                aday.karar = c.kararlar[aday.kimlik]
                aday.durum = aday.karar["karar"]
            sonuc.append(aday)
    sonuc.sort(key=lambda a: (a.durum != "bekliyor", -a.skor, a.kimlik))
    return sonuc
