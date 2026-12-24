"""Bilgi çizgesi modeli (K-021, K-023).

Doğrulanmış kartlardan, kavram sözlüğünden ve bağlantılardan bellekte bir çizge kurar:
düğümler kartlar ve kavramlardır; kenarlar incelenmiş bağlantılar, kartların kavramlara bağları
ve kartların andığı ayetlerdir. Keşif yöntemleri (kesif.py) ve veritabanı derleyicisi
(vt_derle.py) bu modeli kullanır; dosyaları kendileri okumaz.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

import ortak
from ortak import Baglanti, Kart


@dataclass
class Cizge:
    kartlar: dict[str, Kart]
    kavramlar: dict[str, dict]
    baglantilar: list[Baglanti]
    turler: dict[str, dict]                       # bağlantı türleri (sema/baglanti_turleri.yaml)
    kararlar: dict[str, dict]                     # aday kimliği -> inceleme kararı
    olgular: dict[str, dict] = field(default_factory=dict)   # olgu sözlüğü (olgular/*.yaml, K-049)
    esmalar: dict[str, dict] = field(default_factory=dict)   # Esmâ sözlüğü (esmalar/*.yaml, K-053)
    fenler: dict[str, dict] = field(default_factory=dict)    # Risale'nin adını andığı fenler (K-061)
    maksadlar: dict[str, dict] = field(default_factory=dict)  # manevi çekirdekler (maksadlar/*.yaml, K-067)
    kart_kavram: dict[str, dict[str, set[str]]] = field(default_factory=dict)
    kart_ayet: dict[str, list[tuple[int, int, str]]] = field(default_factory=dict)
    kart_hadis: dict[str, list[str]] = field(default_factory=dict)   # kart id -> sunnah.com kimlikleri
    kart_olgu: dict[str, list[tuple[str, str | None, dict]]] = field(default_factory=dict)  # (olgu, veçhe, atıf: metin_id, özellik, rol, esma; K-051, K-053)

    def olasi_turler(self, a: str, b: str) -> list[dict]:
        """İki kart arasında kurulabilecek bağlantı türleri (yönüyle)."""
        sonuc = []
        for ad, t in self.turler.items():
            for k, h in ((a, b), (b, a)):
                tk, th = self.kartlar[k].tur, self.kartlar[h].tur
                if tk in t.get("kaynak_turleri", []) and th in t.get("hedef_turleri", []):
                    if not t.get("yonlu", True) and k > h:
                        continue
                    sonuc.append({"tur": ad, "kaynak": k, "hedef": h,
                                  "yalniz_kaynak_metin": t.get("kuran_zorunlu") == "kaynak_metin",
                                  "ekip_yorumu_olur": ekip_yorumu_olur(t)})
        return sonuc

    def bagli_ciftler(self) -> dict[str, list[Baglanti]]:
        """'a~b' (alfabetik) -> aralarındaki bağlantılar."""
        sonuc: dict[str, list[Baglanti]] = {}
        for b in self.baglantilar:
            cift = cift_kimligi(b.veri["kaynak"], b.veri["hedef"])
            sonuc.setdefault(cift, []).append(b)
        return sonuc


def ekip_yorumu_olur(tur: dict) -> bool:
    """Bu tür bağlantı ekip yorumuyla kurulabilir mi? (kuran_zorunlu / kuran_izinli, K-026, K-037)"""
    if tur.get("kuran_zorunlu"):
        return tur["kuran_zorunlu"] == "ekip_yorumu"
    izinli = tur.get("kuran_izinli")
    return izinli is None or "ekip_yorumu" in izinli


def cift_kimligi(a: str, b: str) -> str:
    return "~".join(sorted((a, b)))


# Kavram eşlemesinde kullanılan kart alanları: alan adı -> kartın değer listesi
_ESLESME_ALANLARI = {
    "yasa.kalip": lambda v: (v.get("etiketler") or {}).get("kalip") or [],
    "ayet.konu": lambda v: v.get("konu") or [],
    "ayet.yapi": lambda v: v.get("yapi") or [],
}


def _ayet_parcasi(deger: str) -> list[int]:
    m = re.fullmatch(r"(\d+)(?:-(\d+))?", str(deger))
    if not m:
        return []
    bas = int(m.group(1))
    return list(range(bas, int(m.group(2) or bas) + 1))


def cizge_kur(rapor) -> Cizge:
    """dogrula.dogrula() raporundan çizge kurar (rapor hatasız olmalı)."""
    kartlar = {k.id: k for k in rapor.kartlar if isinstance(k.id, str)}
    turler = (ortak.yaml_oku(ortak.BAGLANTI_TURLERI) or {}).get("turler") or {}
    cizge = Cizge(
        kartlar=kartlar, kavramlar=dict(rapor.kavramlar), olgular=dict(rapor.olgular), esmalar=dict(rapor.esmalar),
        fenler=dict(rapor.fenler), maksadlar=dict(rapor.maksadlar),
        baglantilar=[b for b in rapor.baglantilar
                     if b.veri.get("kaynak") in kartlar and b.veri.get("hedef") in kartlar],
        turler=turler, kararlar={k["aday"]: k for k in rapor.aday_kararlari},
    )

    # Kart → kavram: kartın 'kavramlar' alanı ve sözlükteki eşlemeler
    eslesme: dict[tuple[str, str], list[str]] = {}
    for kid, kv in cizge.kavramlar.items():
        for alan, degerler in (kv.get("eslesme") or {}).items():
            for d in degerler:
                eslesme.setdefault((alan, d), []).append(kid)
    for kid, kart in kartlar.items():
        bag: dict[str, set[str]] = {}
        for kavram in kart.veri.get("kavramlar") or []:
            bag.setdefault(kavram, set()).add("kart")
        for alan, al in _ESLESME_ALANLARI.items():
            if not alan.startswith(kart.tur + "."):
                continue
            for d in al(kart.veri):
                for kavram in eslesme.get((alan, d), []):
                    bag.setdefault(kavram, set()).add(f"eslesme:{alan}")
        if bag:
            cizge.kart_kavram[kid] = bag

    # Kart → ayet
    for kid, kart in kartlar.items():
        v, liste = kart.veri, []
        if kart.tur == "ayet":   # derleme kartında veçhelerin ayetleri (K-047)
            liste += [(s, a, "kart") for p in ortak.ayet_parcalari(v) for s, a in ortak.parca_ayetleri(p)]
        for atif in v.get("kuran_atiflari") or []:
            liste += [(atif["sure"], a, "atif") for a in _ayet_parcasi(atif.get("ayet", ""))]
        if liste:
            cizge.kart_ayet[kid] = liste

    # Kart → olgu (K-049): kartın ve veçhelerinin olgu atıfları
    for kid, kart in kartlar.items():
        liste = [(x["olgu"], vc.get("id") if vc else None, x)
                 for x, vc in ortak.kart_olgu_atiflari(kart.veri) if x.get("olgu") in cizge.olgular]
        if liste:
            cizge.kart_olgu[kid] = liste

    # Kart → hadis (sunnah.com kimlikleri, K-024)
    for kid, kart in kartlar.items():
        refs = ortak.hadis_atiflari(kart)
        if refs:
            cizge.kart_hadis[kid] = refs
    return cizge


# --- Kart metni (benzerlik yöntemleri için) ----------------------------------

# Türe göre içerik alanları. Mana katmanı (tefekkur_notu) ve künye alanları alınmaz: keşif,
# kartın kendi içeriğine dayanmalı; ekibin yorumunu geri yansıtmamalı.
_METIN_ALANLARI = {
    "yasa": ("ad", "oz", "calisma_prensibi", "gecerlilik", "kullanim"),
    "ayet": ("ad", "oz", "meal", "vurgu", "anahtar_kelimeler", "vecheler"),
    "hadis": ("ad", "oz", "vecheler"),
}
# Veçhelerde (K-047) kimlik, Risale'deki yerler ve tefsir notları da alınmaz.
_ATLANAN_ANAHTARLAR = {"en", "kaynak", "dayanak", "metin_id", "kelime", "baski", "id", "yerler", "tefsir_notlari",
                       "tur", "esma"}


def _metinler(deger, anahtar: str | None = None):
    if anahtar in _ATLANAN_ANAHTARLAR:
        return
    if isinstance(deger, str):
        yield deger
    elif isinstance(deger, dict):
        for k, d in deger.items():
            yield from _metinler(d, k)
    elif isinstance(deger, list):
        for d in deger:
            yield from _metinler(d)


def kart_metni(kart: Kart) -> str:
    parcalar = []
    for alan in _METIN_ALANLARI.get(kart.tur, ("ad", "oz")):
        parcalar.extend(_metinler(kart.veri.get(alan)))
    return " ".join(" ".join(parcalar).split())
