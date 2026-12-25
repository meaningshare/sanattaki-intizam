#!/usr/bin/env python3
"""Çizgeleri, kartları ve bağlantıları doğrular.

Kullanım:
    python araclar/dogrula.py                 # rapor + hata varsa çıkış kodu 1
    python araclar/dogrula.py --uyarilar-hata # uyarıları da hata say

Denetlenenler:
  * Her kart kendi türünün şemasına uyuyor mu? (sema/*.schema.json)
  * id benzersiz mi, dosya adı id ile uyumlu mu?
  * 'onayli' kartta açık doğrulama notu kalmış mı?
  * Kaynak anahtarları kaynakca.bib içinde var mı?
  * Bağlantı türü tanımlı mı, dışlanan türlerden mi, kart türleri uygun mu?
  * Bağlantı hakem onayları yeterli mi? (yasa–yasa: 'bilim' alanından bir onay)
  * Çizgeler (cizgeler/*/*.yaml): şema, ağaç, cümle kimlikleri; andığı ayetler gerçekten var mı, isimleri Esmâ
    listesinde çözülüyor mu, olgu ve maksatları sözlükte mi? (K-072, K-076)
  * Kavram sözlüğü (kavramlar/*.yaml) şemaya uyuyor mu; kartların 'kavramlar' alanındaki
    kimlikler sözlükte var mı? (K-023)
  * Olgu sözlüğü (olgular/*.yaml) şemaya uyuyor mu, her olgu bir çizgede anılıyor mu? (K-049)
  * Keşif adaylarına verilen kararlar (adaylar/kararlar.yaml) ve bağlantıların 'aday' alanı
    tutarlı mı? (K-023)
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from jsonschema import Draft202012Validator

import ortak
from ortak import Baglanti, Kart, goreli


# --- Şema hatalarını Türkçeleştirme ---------------------------------------

def _sema_hatasi_metni(h, liste: bool = False) -> str:
    parcalar = list(h.absolute_path)
    if liste and parcalar and isinstance(parcalar[0], int):
        parcalar[0] = f"#{parcalar[0] + 1}"  # bağlantı dosyalarında 1'den başlayan sıra
    yol = "/".join(str(p) for p in parcalar) or "(kök)"
    v = h.validator
    if v == "required":
        m = re.search(r"'(.+?)' is a required property", h.message)
        alan = m.group(1) if m else h.message
        return f"{yol}: zorunlu alan eksik: '{alan}'"
    if v == "oneOf" and all(set(s) == {"required"} and len(s["required"]) == 1 for s in h.validator_value):
        secenek = " ya da ".join(f"'{s['required'][0]}'" for s in h.validator_value)
        return f"{yol}: {secenek} alanlarından tam olarak biri yazılmalı (K-067)"
    if v == "additionalProperties":
        m = re.findall(r"'([^']+)'", h.message)
        return f"{yol}: tanımsız alan: {', '.join(m) or h.message} (yazım hatası olabilir)"
    if v == "enum":
        izinli = ", ".join(str(x) for x in h.validator_value)
        return f"{yol}: izin verilmeyen değer {h.instance!r}; izin verilenler: {izinli}"
    if v == "const":
        return f"{yol}: değer {h.validator_value!r} olmalı (bulunan: {h.instance!r})"
    if v == "type":
        adlar = {"string": "metin", "integer": "tam sayı", "array": "liste", "object": "sözlük",
                 "null": "boş (null)", "boolean": "evet/hayır", "number": "sayı"}
        bulunan = {type(None): "null", str: "string", int: "integer", list: "array", dict: "object",
                   bool: "boolean", float: "number"}.get(type(h.instance), type(h.instance).__name__)
        beklenen = h.validator_value if isinstance(h.validator_value, list) else [h.validator_value]
        return (f"{yol}: tür hatası: {' veya '.join(adlar.get(b, b) for b in beklenen)} bekleniyordu, "
                f"{adlar.get(bulunan, bulunan)} bulundu")
    if v == "pattern":
        return f"{yol}: biçim hatası: {h.instance!r} beklenen kalıba uymuyor ({h.validator_value})"
    if v == "minItems":
        return f"{yol}: en az {h.validator_value} öğe olmalı"
    if v == "minLength":
        return f"{yol}: boş bırakılamaz"
    if v == "uniqueItems":
        return f"{yol}: tekrarlanan öğe var"
    if v in ("minimum", "maximum"):
        return f"{yol}: değer aralık dışında ({h.instance!r})"
    return f"{yol}: {h.message}"


@dataclass
class Rapor:
    hatalar: list[str] = field(default_factory=list)
    uyarilar: list[str] = field(default_factory=list)
    kartlar: list[Kart] = field(default_factory=list)
    baglantilar: list[Baglanti] = field(default_factory=list)
    acik_not: int = 0
    baglanti_onay: dict = field(default_factory=dict)  # (konum) -> bool
    kavramlar: dict = field(default_factory=dict)  # kimlik -> kavram (kavramlar/*.yaml)
    kavram_dosyasi: dict = field(default_factory=dict)  # kimlik -> dosya yolu
    olgular: dict = field(default_factory=dict)  # kimlik -> olgu (olgular/*.yaml, K-049)
    olgu_dosyasi: dict = field(default_factory=dict)  # kimlik -> dosya yolu
    esmalar: dict = field(default_factory=dict)  # kimlik -> isim (esmalar/*.yaml, K-053, K-076)
    unvanlar: set = field(default_factory=set)  # isim olarak sayılmayan unvanların anahtarları
    esma_dosyasi: dict = field(default_factory=dict)  # kimlik -> dosya yolu
    maksadlar: dict = field(default_factory=dict)  # kimlik -> maksat (maksadlar/*.yaml, K-067)
    maksad_dosyasi: dict = field(default_factory=dict)  # kimlik -> dosya yolu
    cizgeler: list = field(default_factory=list)  # (yol, içerik) çizgeler (cizgeler/*/*.yaml, K-072)
    aday_kararlari: list = field(default_factory=list)  # adaylar/kararlar.yaml kayıtları

    def hata(self, m: str) -> None:
        self.hatalar.append(m)

    def uyari(self, m: str) -> None:
        self.uyarilar.append(m)


# --- Kavram sözlüğü (K-023) -------------------------------------------------

# Kavram eşlemesinde kullanılabilen kart alanları ve (varsa) şemadaki izinli değerleri
def _eslesme_degerleri() -> dict[str, set[str]]:
    yasa = ortak.sema_oku("yasa.schema.json")
    return {"yasa.kalip": set(yasa["properties"]["etiketler"]["properties"]["kalip"]["items"]["enum"])}


def kavramlari_denetle(rapor: Rapor, registry) -> None:
    dogrulayici = Draft202012Validator(ortak.sema_oku("kavram.schema.json"), registry=registry)
    dosyalar, yukleme_hatalari = ortak.kavram_dosyalarini_yukle()
    for h in yukleme_hatalari:
        rapor.hata(h)
    izinli = _eslesme_degerleri()
    for yol, icerik in dosyalar:
        konum = goreli(yol)
        hatalar = list(dogrulayici.iter_errors(icerik))
        for h in hatalar:
            rapor.hata(f"{konum}: {_sema_hatasi_metni(h)}")
        if hatalar or not isinstance(icerik, dict):
            continue
        for kv in icerik.get("kavramlar") or []:
            kid = kv["id"]
            if kid in rapor.kavramlar:
                rapor.hata(f"{konum}: kavram '{kid}' zaten tanımlı ({goreli(rapor.kavram_dosyasi[kid])})")
                continue
            rapor.kavramlar[kid] = kv
            rapor.kavram_dosyasi[kid] = yol
            for alan, degerler in (kv.get("eslesme") or {}).items():
                for d in degerler:
                    if d not in izinli[alan]:
                        rapor.hata(f"{konum}: kavram '{kid}': '{alan}' alanında '{d}' diye bir değer yok")
    for kid, kv in rapor.kavramlar.items():
        for ust in kv.get("ust") or []:
            if ust not in rapor.kavramlar:
                rapor.hata(f"{goreli(rapor.kavram_dosyasi[kid])}: kavram '{kid}': üst kavram '{ust}' tanımlı değil")
            elif ust == kid:
                rapor.hata(f"{goreli(rapor.kavram_dosyasi[kid])}: kavram '{kid}' kendisinin üst kavramı olamaz")


def olgulari_denetle(rapor: Rapor, registry) -> None:
    """Olgu sözlüğü (K-049): şema ve kimliklerin tekilliği."""
    dogrulayici = Draft202012Validator(ortak.sema_oku("olgu.schema.json"), registry=registry)
    dosyalar, yukleme_hatalari = ortak.olgu_dosyalarini_yukle()
    for h in yukleme_hatalari:
        rapor.hata(h)
    for yol, icerik in dosyalar:
        konum = goreli(yol)
        hatalar = list(dogrulayici.iter_errors(icerik))
        for h in hatalar:
            rapor.hata(f"{konum}: {_sema_hatasi_metni(h)}")
        if hatalar or not isinstance(icerik, dict):
            continue
        for o in icerik.get("olgular") or []:
            if o["id"] in rapor.olgular:
                rapor.hata(f"{konum}: olgu '{o['id']}' zaten tanımlı ({goreli(rapor.olgu_dosyasi[o['id']])})")
                continue
            rapor.olgular[o["id"]] = o
            rapor.olgu_dosyasi[o["id"]] = yol


def esmalari_denetle(rapor: Rapor, registry) -> None:
    """Esmâ listesi (K-053, K-076): şema, kimliklerin tekilliği ve tek kelimelik yazımlar."""
    dogrulayici = Draft202012Validator(ortak.sema_oku("esma.schema.json"), registry=registry)
    dosyalar, yukleme_hatalari = ortak.esma_dosyalarini_yukle()
    for h in yukleme_hatalari:
        rapor.hata(h)
    for yol, icerik in dosyalar:
        konum = goreli(yol)
        hatalar = list(dogrulayici.iter_errors(icerik))
        for h in hatalar:
            rapor.hata(f"{konum}: {_sema_hatasi_metni(h)}")
        if hatalar or not isinstance(icerik, dict):
            continue
        for x in icerik.get("esmalar") or []:
            if x["id"] in rapor.esmalar:
                rapor.hata(f"{konum}: isim '{x['id']}' zaten tanımlı ({goreli(rapor.esma_dosyasi[x['id']])})")
                continue
            rapor.esmalar[x["id"]] = x
            rapor.esma_dosyasi[x["id"]] = yol
            for y in [x["ad"]] + list(x.get("yazimlar") or []):
                if " " in y:
                    rapor.hata(f"{konum}: isim '{x['id']}': '{y}' tek kelime olmalı (birleşik yazımlar kelime kelime çözülür)")
        rapor.unvanlar |= ortak.unvan_anahtarlari(icerik.get("unvanlar") or [])


def maksadlari_denetle(rapor: Rapor, registry) -> None:
    """Maksad sözlüğü (K-067): şema, kimliklerin tekilliği, iki kattan fazla olmaması."""
    dogrulayici = Draft202012Validator(ortak.sema_oku("maksad.schema.json"), registry=registry)
    dosyalar, yukleme_hatalari = ortak.maksad_dosyalarini_yukle()
    for h in yukleme_hatalari:
        rapor.hata(h)
    for yol, icerik in dosyalar:
        konum = goreli(yol)
        hatalar = list(dogrulayici.iter_errors(icerik))
        for h in hatalar:
            rapor.hata(f"{konum}: {_sema_hatasi_metni(h)}")
        if hatalar or not isinstance(icerik, dict):
            continue
        for x in icerik.get("maksadlar") or []:
            if x["id"] in rapor.maksadlar:
                rapor.hata(f"{konum}: maksat '{x['id']}' zaten tanımlı")
                continue
            rapor.maksadlar[x["id"]] = x
            rapor.maksad_dosyasi[x["id"]] = yol
    for mid, x in rapor.maksadlar.items():
        ust = x.get("ust")
        if ust is None:
            continue
        konum = f"{goreli(rapor.maksad_dosyasi[mid])}: maksat '{mid}'"
        if ust not in rapor.maksadlar:
            rapor.hata(f"{konum}: üst maksat '{ust}' sözlükte yok")
        elif rapor.maksadlar[ust].get("ust"):
            rapor.hata(f"{konum}: üst maksat '{ust}' de ikinci katta; sözlük iki kattan fazla olmaz (K-067)")


def cizgeleri_denetle(rapor: Rapor, registry) -> None:
    """Çizgeler (K-072): şema; dosya adı = kimlik; düğüm kimlikleri tekil; üst, girdi, grup ve nazarlar
    tanımlı; ağaçta döngü yok; bütün cümle kimlikleri çizgenin bölümünde; maksat ve olgu sözlükte; ayetler
    gerçekten var ve isimler Esmâ listesinde çözülüyor (K-076)."""
    dogrulayici = Draft202012Validator(ortak.sema_oku("cizge.schema.json"), registry=registry)
    dosyalar, yukleme_hatalari = ortak.cizge_dosyalarini_yukle()
    for h in yukleme_hatalari:
        rapor.hata(h)
    kimlikler: dict[str, Path] = {}
    isimler = ortak.isim_tablosu(rapor.esmalar)
    for yol, icerik in dosyalar:
        konum = goreli(yol)
        hatalar = list(dogrulayici.iter_errors(icerik))
        for h in hatalar:
            rapor.hata(f"{konum}: {_sema_hatasi_metni(h)}")
        if hatalar or not isinstance(icerik, dict):
            continue
        beklenen = f"cizge.{yol.parent.name}.{yol.stem}"
        if icerik["id"] != beklenen:
            rapor.hata(f"{konum}: kimlik '{icerik['id']}' dosya yoluyla uyuşmuyor (beklenen '{beklenen}')")
        if icerik["id"] in kimlikler:
            rapor.hata(f"{konum}: çizge '{icerik['id']}' zaten tanımlı ({goreli(kimlikler[icerik['id']])})")
        kimlikler[icerik["id"]] = yol
        if icerik["durum"] == "onayli" and icerik.get("dogrulama_notlari"):
            rapor.hata(f"{konum}: açık doğrulama notu varken çizge 'onayli' olamaz")
        dugumler = {d["id"]: d for d in icerik["dugumler"]}
        if len(dugumler) != len(icerik["dugumler"]):
            sayac = Counter(d["id"] for d in icerik["dugumler"])
            for kid, n in sayac.items():
                if n > 1:
                    rapor.hata(f"{konum}: düğüm '{kid}' {n} kez tanımlı")
        gruplar = set(icerik.get("gruplar") or {})
        nazarlar = {n["id"] for n in icerik.get("nazarlar") or []}
        for d in icerik["dugumler"]:
            yer = f"{konum}: düğüm '{d['id']}'"
            for alan, ad in (("ust", "üst"),):
                if d.get(alan) and d[alan] not in dugumler:
                    rapor.hata(f"{yer}: {ad} düğüm '{d[alan]}' yok")
            for g in d.get("girdi") or []:
                if g not in dugumler:
                    rapor.hata(f"{yer}: girdi düğümü '{g}' yok")
            if d.get("grup") and d["grup"] not in gruplar:
                rapor.hata(f"{yer}: grup '{d['grup']}' çizgenin 'gruplar' alanında yok")
            for nz in [d.get("nazar")] + [o["nazar"] for o in d.get("okunuslar") or []]:
                if nz and nz not in nazarlar:
                    rapor.hata(f"{yer}: nazar '{nz}' çizgenin 'nazarlar' alanında yok")
            if d.get("duzen") == "karsilastirma" and not nazarlar:
                rapor.hata(f"{yer}: karşılaştırma düzeni 'nazarlar' ister")
            for o in ortak.metin_idleri(d.get("olgu")):
                if o not in rapor.olgular:
                    rapor.hata(f"{yer}: olgu '{o}' olgu sözlüğünde yok (olgular/*.yaml)")
            for a in d.get("ayet") or []:
                if ortak.ayet_coz(a) is None:
                    rapor.hata(f"{yer}: ayet '{a}' yok (sure adının yazımı ortak.SURELER'deki gibi olmalı)")
            # Ağaçta döngü olmamalı
            gorulen, x = set(), d
            while x and x.get("ust"):
                if x["id"] in gorulen:
                    rapor.hata(f"{yer}: üst zincirinde döngü var")
                    break
                gorulen.add(x["id"])
                x = dugumler.get(x["ust"])
        for dugum, ad in ortak.cizge_isim_yazimlari(icerik):
            if not ortak.isimleri_coz(ad, isimler) and not ortak.unvan_mi(ad, rapor.unvanlar):
                rapor.hata(f"{konum}: düğüm '{dugum}': isim '{ad}' Esmâ listesinde çözülmüyor (esmalar/esmalar.yaml)")
        bolum = icerik["bolum"].rstrip("/") + "/"
        for m in ortak.cizge_metin_idleri(icerik):
            if not m.startswith(bolum):
                rapor.hata(f"{konum}: cümle kimliği '{m}' çizgenin bölümünde ({icerik['bolum']}) değil")
            elif ortak.metin_araligi(m) is None:
                rapor.hata(f"{konum}: cümle kimliği '{m}' okunamadı")
        for e in icerik.get("maksad") or []:
            if e["maksad"] not in rapor.maksadlar:
                rapor.hata(f"{konum}: maksat '{e['maksad']}' sözlükte yok (maksadlar/*.yaml)")
            elif not ortak.anis_var_mi(e["ifade"], rapor.maksadlar[e["maksad"]]["anis"]):
                rapor.hata(f"{konum}: maksat '{e['maksad']}' ifadesi anış sözlerinden birini içermiyor: \"{e['ifade']}\"")
            if e.get("dugum") and e["dugum"] not in dugumler:
                rapor.hata(f"{konum}: maksadın düğümü '{e['dugum']}' yok")
        rapor.cizgeler.append((yol, icerik))


# --- Kart denetimleri ------------------------------------------------------

def kartlari_denetle(rapor: Rapor, registry, bib: set[str] | None) -> dict[str, Kart]:
    dogrulayicilar = {
        tur: Draft202012Validator(ortak.sema_oku(f"{tur}.schema.json"), registry=registry)
        for tur in ortak.KART_TURLERI
    }
    kartlar, yukleme_hatalari = ortak.kartlari_yukle()
    for h in yukleme_hatalari:
        rapor.hata(h)
    rapor.kartlar = kartlar

    kimlikler: dict[str, Kart] = {}
    for kart in kartlar:
        konum = goreli(kart.yol)
        v = kart.veri

        # 1) Şema
        for h in sorted(dogrulayicilar[kart.tur].iter_errors(v), key=lambda e: list(e.absolute_path)):
            rapor.hata(f"{konum}: {_sema_hatasi_metni(h)}")

        kid = v.get("id")
        if not isinstance(kid, str):
            continue

        # 2) id benzersizliği ve dosya adı
        if kid in kimlikler:
            rapor.hata(f"{konum}: id '{kid}' zaten kullanılıyor ({goreli(kimlikler[kid].yol)})")
        else:
            kimlikler[kid] = kart
        onek = f"{kart.tur}."
        if kid.startswith(onek):
            beklenen = kid[len(onek):]
            if kart.yol.stem != beklenen:
                rapor.hata(f"{konum}: dosya adı id ile uyuşmuyor; beklenen '{beklenen}.yaml'")

        # 3) İki dillilik
        for alan in ("ad", "oz"):
            if isinstance(v.get(alan), dict) and not v[alan].get("en"):
                rapor.uyari(f"{konum}: '{alan}' alanında İngilizce ('en') eksik")

        # 4) Kavramlar (K-023)
        for kavram in v.get("kavramlar") or []:
            if kavram not in rapor.kavramlar:
                rapor.hata(f"{konum}: kavram '{kavram}' sözlükte yok (kavramlar/*.yaml)")

        # 5) Durum ve açık notlar
        notlar = v.get("dogrulama_notlari") or []
        rapor.acik_not += len(notlar)
        onayli = v.get("durum") == "onayli"
        if onayli and notlar:
            rapor.hata(f"{konum}: 'onayli' kartta {len(notlar)} açık doğrulama notu var")

        # 6) Kaynakça
        if bib is None:
            rapor.uyari("kaynaklar/kaynakca.bib bulunamadı; kaynak anahtarları denetlenmedi")
            bib = set()  # uyarıyı bir kez ver
        elif bib:
            for anahtar in v.get("kaynaklar") or []:
                if anahtar not in bib:
                    (rapor.hata if onayli else rapor.uyari)(
                        f"{konum}: kaynak anahtarı '{anahtar}' kaynakca.bib içinde yok"
                    )

    return kimlikler


# --- Bağlantı denetimleri ---------------------------------------------------

def baglantilari_denetle(rapor: Rapor, registry, kimlikler: dict[str, Kart]) -> None:
    turler_dosyasi = ortak.yaml_oku(ortak.BAGLANTI_TURLERI)
    turler = turler_dosyasi.get("turler") or {}
    dislanan = turler_dosyasi.get("dislanan_turler") or {}
    dogrulayici = Draft202012Validator(ortak.sema_oku("baglanti.schema.json"), registry=registry)

    dosyalar, yukleme_hatalari = ortak.baglantilari_yukle()
    for h in yukleme_hatalari:
        rapor.hata(h)

    gorulen: dict[tuple, str] = {}
    for yol, icerik in dosyalar:
        if icerik is None:   # yalnız yorum satırı: boş liste (K-040)
            continue
        sema_hatalari = list(dogrulayici.iter_errors(icerik))
        for h in sema_hatalari:
            rapor.hata(f"{goreli(yol)} {_sema_hatasi_metni(h, liste=True)}")
        if not isinstance(icerik, list):
            continue
        for sira, veri in enumerate(icerik):
            if not isinstance(veri, dict):
                continue
            b = Baglanti(yol, sira, veri)
            rapor.baglantilar.append(b)
            k, hd, tur = veri.get("kaynak"), veri.get("hedef"), veri.get("tur")

            if tur in dislanan:
                rapor.hata(f"{b.konum}: '{tur}' bilerek dışlanmış bir bağlantı türü. Gerekçe: {dislanan[tur]}")
                continue
            if tur not in turler:
                rapor.hata(f"{b.konum}: tanımsız bağlantı türü '{tur}' (bkz. sema/baglanti_turleri.yaml)")
                continue
            tanim = turler[tur]

            if k == hd:
                rapor.hata(f"{b.konum}: bir kart kendisine bağlanamaz")
            eksik = [x for x in (k, hd) if x not in kimlikler]
            for x in eksik:
                rapor.hata(f"{b.konum}: '{x}' id'li kart bulunamadı")
            if eksik:
                continue

            tur_k, tur_h = kimlikler[k].tur, kimlikler[hd].tur
            if tur_k not in tanim.get("kaynak_turleri", []):
                rapor.hata(f"{b.konum}: '{tur}' bağlantısının kaynağı {tanim['kaynak_turleri']} türünden olmalı ({tur_k} verildi)")
            if tur_h not in tanim.get("hedef_turleri", []):
                rapor.hata(f"{b.konum}: '{tur}' bağlantısının hedefi {tanim['hedef_turleri']} türünden olmalı ({tur_h} verildi)")
            zorunlu = tanim.get("kuran_zorunlu")
            if zorunlu and veri.get("kuran") != zorunlu:
                rapor.hata(f"{b.konum}: '{tur}' bağlantısı yalnızca '{zorunlu}' dayanağıyla kurulabilir")
            izinli = tanim.get("kuran_izinli")
            if izinli and veri.get("kuran") not in izinli:
                rapor.hata(f"{b.konum}: '{tur}' bağlantısı yalnızca {' veya '.join(izinli)} dayanağıyla kurulabilir")
            anahtar = (k, hd, tur) if tanim.get("yonlu", True) else (*sorted((k, hd)), tur)
            if anahtar in gorulen:
                rapor.hata(f"{b.konum}: aynı bağlantı zaten var ({gorulen[anahtar]})")
            else:
                gorulen[anahtar] = b.konum

            alanlar = {o.get("alan") for o in veri.get("onaylar") or []}
            rapor.baglanti_onay[b.konum] = "bilim" in alanlar   # yasa–yasa; olgu–yasa bağının hakemi Faz 2'de

            # Keşif adayından doğan bağlantı (K-023)
            aday = veri.get("aday") or {}
            if aday.get("kimlik"):
                yontem, cift = aday["kimlik"].split(":", 1)
                if cift != "~".join(sorted((k, hd))):
                    rapor.hata(f"{b.konum}: aday kimliği '{aday['kimlik']}' bu bağlantının kartlarına ait değil")
                if aday.get("yontem") != yontem:
                    rapor.hata(f"{b.konum}: aday yöntemi '{aday.get('yontem')}', kimlikteki '{yontem}' ile uyuşmuyor")


def canli_gorselleri_denetle(rapor: Rapor, kimlikler: dict[str, Kart]) -> None:
    """Her yasa kartının canlı görseli olmalı; her görselin de bir yasa kartı (K-030, K-037)."""
    dizin = ortak.CANLI_DIZINI
    yasalar = {k.yol.stem: k for k in kimlikler.values() if k.tur == "yasa"}
    gorseller = {p.stem for p in dizin.glob("*.js") if p.stem != "ortak"} if dizin.exists() else set()
    for ad in sorted(set(yasalar) - gorseller):
        rapor.uyari(f"{yasalar[ad].id}: canlı görsel yok ({ortak.goreli(dizin / (ad + '.js'))}); "
                    "yeni yasa kartının görseli de yazılır (K-030)")
    for ad in sorted(gorseller - set(yasalar)):
        rapor.uyari(f"{ortak.goreli(dizin / (ad + '.js'))}: bu ada sahip bir yasa kartı yok")


def aday_kararlarini_denetle(rapor: Rapor, registry, kimlikler: dict[str, Kart]) -> None:
    yol = ortak.ADAY_KARARLARI
    if not yol.exists():
        return
    try:
        icerik = ortak.yaml_oku(yol)
    except Exception as h:
        rapor.hata(f"{goreli(yol)}: YAML okunamadı: {h}")
        return
    dogrulayici = Draft202012Validator(ortak.sema_oku("aday_karari.schema.json"), registry=registry)
    hatalar = list(dogrulayici.iter_errors(icerik))
    for h in hatalar:
        rapor.hata(f"{goreli(yol)}: {_sema_hatasi_metni(h)}")
    if hatalar:
        return
    bagli = {"~".join(sorted((b.veri.get("kaynak"), b.veri.get("hedef"))))
             for b in rapor.baglantilar if b.veri.get("kaynak") and b.veri.get("hedef")}
    kabul = {(b.veri.get("aday") or {}).get("kimlik") for b in rapor.baglantilar}
    gorulen: set[str] = set()
    for sira, karar in enumerate(icerik.get("kararlar") or []):
        konum = f"{goreli(yol)} #{sira + 1}"
        aday = karar["aday"]
        if aday in gorulen:
            rapor.hata(f"{konum}: '{aday}' için zaten bir karar var")
        gorulen.add(aday)
        cift = aday.split(":", 1)[1]
        for kart_id in cift.split("~"):
            if kart_id not in kimlikler:
                rapor.uyari(f"{konum}: '{kart_id}' id'li kart artık yok; karar yalnız kayıt olarak duruyor")
        if aday in kabul:
            rapor.hata(f"{konum}: '{aday}' hem {karar['karar']} hem bir bağlantının 'aday' alanında")
        elif karar["karar"] == "reddedildi" and cift in bagli:
            rapor.uyari(f"{konum}: reddedilen adayın kartları arasında başka bir bağlantı var ({cift})")
        rapor.aday_kararlari.append(karar)


# --- Ana akış ---------------------------------------------------------------

def dogrula() -> Rapor:
    rapor = Rapor()
    registry = ortak.sema_kaydi()
    bib = ortak.kaynakca_anahtarlari()
    kavramlari_denetle(rapor, registry)
    olgulari_denetle(rapor, registry)
    esmalari_denetle(rapor, registry)
    maksadlari_denetle(rapor, registry)
    cizgeleri_denetle(rapor, registry)
    kimlikler = kartlari_denetle(rapor, registry, bib)
    kullanilan = {o for _, c in rapor.cizgeler for n in c["dugumler"] for o in ortak.metin_idleri(n.get("olgu"))}
    for oid in rapor.olgular:
        if oid not in kullanilan:
            rapor.uyari(f"{goreli(rapor.olgu_dosyasi[oid])}: olgu '{oid}' hiçbir çizgede anılmıyor")
    tablo = ortak.isim_tablosu(rapor.esmalar)
    anilan_isim = {k for _, c in rapor.cizgeler for _, ad in ortak.cizge_isim_yazimlari(c)
                   for k in ortak.isimleri_coz(ad, tablo)}
    for kid in rapor.esmalar:
        if kid not in anilan_isim:
            rapor.uyari(f"{goreli(rapor.esma_dosyasi[kid])}: isim '{kid}' hiçbir çizgede anılmıyor")
    anilan_maksad = {x["ust"] for x in rapor.maksadlar.values() if x.get("ust")}
    anilan_maksad |= {m["maksad"] for _, c in rapor.cizgeler for m in c.get("maksad") or []}
    for mid in rapor.maksadlar:
        if mid not in anilan_maksad:
            rapor.uyari(f"{goreli(rapor.maksad_dosyasi[mid])}: maksat '{mid}' hiçbir çizgede anılmıyor")
    baglantilari_denetle(rapor, registry, kimlikler)
    aday_kararlarini_denetle(rapor, registry, kimlikler)
    canli_gorselleri_denetle(rapor, kimlikler)
    return rapor


def raporu_yazdir(rapor: Rapor) -> None:
    tur_say = Counter(k.tur for k in rapor.kartlar)
    durum_say = Counter(k.durum for k in rapor.kartlar)
    onayli_bag = sum(1 for v in rapor.baglanti_onay.values() if v)

    print("Sanattaki İntizam — doğrulama raporu")
    print("=" * 40)
    print(f"Kartlar      : {len(rapor.kartlar)}  (" + ", ".join(f"{t} {tur_say.get(t, 0)}" for t in ortak.KART_TURLERI) + ")")
    print("Durum        : " + ", ".join(f"{d} {durum_say.get(d, 0)}" for d in ortak.DURUM_SIRASI))
    print(f"Açık not     : {rapor.acik_not}")
    print(f"Bağlantılar  : {len(rapor.baglantilar)}  (hakem onayı tamam {onayli_bag}, bekleyen {len(rapor.baglanti_onay) - onayli_bag})")
    etiketli = sum(1 for k in rapor.kartlar if k.veri.get("kavramlar"))
    print(f"Kavramlar    : {len(rapor.kavramlar)}  (kavramlar alanı dolu kart: {etiketli})")
    dugumler = [d for _, c in rapor.cizgeler for d in c["dugumler"]]
    ayetler = {a for d in dugumler for a in d.get("ayet") or []}
    print(f"Çizgeler     : {len(rapor.cizgeler)}  (düğüm: {len(dugumler)}, "
          f"olgu düğümü: {sum(1 for d in dugumler if d['tur'] == 'olgu')})")
    print(f"Andıkları    : {len(ayetler)} ayet yeri, {len(rapor.esmalar)} isim, {len(rapor.olgular)} olgu")
    maksadli = sum(1 for _, c in rapor.cizgeler if c.get("maksad"))
    print(f"Maksatlar    : {len(rapor.maksadlar)}  (maksadı yazılı çizge: {maksadli}, "
          f"'maksat bağlamda anılmıyor': {len(rapor.cizgeler) - maksadli})")
    print(f"Aday kararı  : {len(rapor.aday_kararlari)}")
    print()
    if rapor.hatalar:
        print(f"HATALAR ({len(rapor.hatalar)})")
        for h in rapor.hatalar:
            print(f"  ✗ {h}")
        print()
    if rapor.uyarilar:
        print(f"UYARILAR ({len(rapor.uyarilar)})")
        for u in rapor.uyarilar:
            print(f"  ! {u}")
        print()
    if not rapor.hatalar:
        print("✓ Hata yok.")


def main() -> int:
    ortak.utf8_cikti()
    ap = argparse.ArgumentParser(description="Çizgeleri, kartları ve bağlantıları doğrular.")
    ap.add_argument("--uyarilar-hata", action="store_true", help="Uyarıları da hata say")
    args = ap.parse_args()
    rapor = dogrula()
    raporu_yazdir(rapor)
    if rapor.hatalar or (args.uyarilar_hata and rapor.uyarilar):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
