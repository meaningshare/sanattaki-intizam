"""Bilgi çizgesi modeli (K-021, K-023).

Doğrulanmış kartlardan, sözlüklerden ve bağlantılardan bellekte bir çizge kurar: düğümler yasa kartları ve
kavramlardır; kenarlar incelenmiş bağlantılar ve kartların kavramlara bağlarıdır. Keşif yöntemleri (kesif.py) ve
veritabanı derleyicisi (vt_derle.py) bu modeli kullanır; dosyaları kendileri okumaz. Risale'nin çizgeleri
(cizgeler/, K-072) burada değil, doğrulama raporundadır (rapor.cizgeler)."""
from __future__ import annotations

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
    kart_kavram: dict[str, dict[str, set[str]]] = field(default_factory=dict)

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
    """Bu tür bağlantı ekip yorumuyla kurulabilir mi? (kuran_zorunlu / kuran_izinli, K-037)"""
    if tur.get("kuran_zorunlu"):
        return tur["kuran_zorunlu"] == "ekip_yorumu"
    izinli = tur.get("kuran_izinli")
    return izinli is None or "ekip_yorumu" in izinli


def cift_kimligi(a: str, b: str) -> str:
    return "~".join(sorted((a, b)))


# Kavram eşlemesinde kullanılan kart alanları: alan adı -> kartın değer listesi
_ESLESME_ALANLARI = {
    "yasa.kalip": lambda v: (v.get("etiketler") or {}).get("kalip") or [],
}


def cizge_kur(rapor) -> Cizge:
    """dogrula.dogrula() raporundan çizge kurar (rapor hatasız olmalı)."""
    kartlar = {k.id: k for k in rapor.kartlar if isinstance(k.id, str)}
    turler = (ortak.yaml_oku(ortak.BAGLANTI_TURLERI) or {}).get("turler") or {}
    cizge = Cizge(
        kartlar=kartlar, kavramlar=dict(rapor.kavramlar),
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
    return cizge


# --- Kart metni (benzerlik yöntemleri için) ----------------------------------

# Türe göre içerik alanları. Mana katmanı (tefekkur_notu) ve künye alanları alınmaz: keşif,
# kartın kendi içeriğine dayanmalı; ekibin yorumunu geri yansıtmamalı.
_METIN_ALANLARI = {"yasa": ("ad", "oz", "calisma_prensibi", "gecerlilik", "kullanim")}
_ATLANAN_ANAHTARLAR = {"en"}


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
