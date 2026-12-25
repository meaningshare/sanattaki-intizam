#!/usr/bin/env python3
"""Kartları ve bağlantıları doğrular.

Kullanım:
    python araclar/dogrula.py                 # rapor + hata varsa çıkış kodu 1
    python araclar/dogrula.py --uyarilar-hata # uyarıları da hata say

Denetlenenler:
  * Her kart kendi türünün şemasına uyuyor mu? (sema/*.schema.json)
  * id benzersiz mi, dosya adı id ile uyumlu mu?
  * 'onayli' kartta açık doğrulama notu kalmış mı?
  * Kaynak anahtarları kaynakca.bib içinde var mı?
  * Bağlantı türü tanımlı mı, dışlanan türlerden mi, kart türleri uygun mu?
  * Bağlantı hakem onayları yeterli mi? (yasa ile yasa dışı kart arasındaki bağlantı:
    biri 'bilim', biri 'ilahiyat' veya 'risale' alanından iki onay)
  * Kavram sözlüğü (kavramlar/*.yaml) şemaya uyuyor mu; kartların 'kavramlar' alanındaki
    kimlikler sözlükte var mı? (K-023)
  * Olgu sözlüğü (olgular/*.yaml) şemaya uyuyor mu; kartların 'olgular' atıfları sözlükte var mı,
    yerleri (hadiste cümle kimliği, ayette kelimeler) belli mi? (K-049)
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
        karar = "K-067" if "maksad" in secenek else "K-057"
        return f"{yol}: {secenek} alanlarından tam olarak biri yazılmalı ({karar})"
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
    kuran: dict | None = None  # (sure, ayet) -> Arapça metin (kaynaklar/kuran-metni.yaml)
    kuran_eksik: list = field(default_factory=list)  # önbellekte olmayan (sure, ayet)
    kavramlar: dict = field(default_factory=dict)  # kimlik -> kavram (kavramlar/*.yaml)
    kavram_dosyasi: dict = field(default_factory=dict)  # kimlik -> dosya yolu
    olgular: dict = field(default_factory=dict)  # kimlik -> olgu (olgular/*.yaml, K-049)
    olgu_dosyasi: dict = field(default_factory=dict)  # kimlik -> dosya yolu
    esmalar: dict = field(default_factory=dict)
    fenler: dict = field(default_factory=dict)   # kimlik -> fen (esmalar/*.yaml 'fenler', K-061)
    fen_dosyasi: dict = field(default_factory=dict)  # kimlik -> isim (esmalar/*.yaml, K-053)
    esma_dosyasi: dict = field(default_factory=dict)  # kimlik -> dosya yolu
    maksadlar: dict = field(default_factory=dict)  # kimlik -> maksat (maksadlar/*.yaml, K-067)
    maksad_dosyasi: dict = field(default_factory=dict)  # kimlik -> dosya yolu
    cizgeler: list = field(default_factory=list)  # (yol, içerik) çizgeler (cizgeler/*/*.yaml, K-072)
    aday_kararlari: list = field(default_factory=list)  # adaylar/kararlar.yaml kayıtları
    meal: dict | None = None  # (sure, ayet) -> Diyanet meali (kaynaklar/meal-diyanet.yaml, K-025)
    meal_eksik: list = field(default_factory=list)
    hadis: dict | None = None  # 'bukhari:1' -> kayıt (kaynaklar/hadis-metni.yaml, K-024)
    hadis_eksik: list = field(default_factory=list)  # (kimlik, kart id)

    def hata(self, m: str) -> None:
        self.hatalar.append(m)

    def uyari(self, m: str) -> None:
        self.uyarilar.append(m)


# --- Kavram sözlüğü (K-023) -------------------------------------------------

# Kavram eşlemesinde kullanılabilen kart alanları ve (varsa) şemadaki izinli değerleri
def _eslesme_degerleri() -> dict[str, set[str] | None]:
    yasa = ortak.sema_oku("yasa.schema.json")
    ayet = ortak.sema_oku("ayet.schema.json")
    return {
        "yasa.kalip": set(yasa["properties"]["etiketler"]["properties"]["kalip"]["items"]["enum"]),
        "ayet.yapi": set(ayet["properties"]["yapi"]["items"]["enum"]),
        "ayet.konu": None,  # serbest metin
    }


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
                gecerli = izinli.get(alan)
                for d in degerler:
                    if gecerli is not None and d not in gecerli:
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
    """Esmâ sözlüğü (K-053): şema ve kimliklerin tekilliği."""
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
            if x.get("cevsen"):
                cevsen_yerini_denetle(rapor, f"{konum}: isim '{x['id']}'", x["cevsen"])
        for f in icerik.get("fenler") or []:   # K-061
            if f["id"] in rapor.fenler:
                rapor.hata(f"{konum}: fen '{f['id']}' zaten tanımlı")
                continue
            rapor.fenler[f["id"]] = f
            rapor.fen_dosyasi[f["id"]] = yol
    for fid, f in rapor.fenler.items():
        for y in f["yerler"]:
            for isim in y["isimler"]:
                if isim not in rapor.esmalar:
                    rapor.hata(f"{goreli(rapor.fen_dosyasi[fid])}: fen '{fid}': isim '{isim}' Esmâ sözlüğünde yok")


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
    tanımlı; ağaçta döngü yok; bütün cümle kimlikleri çizgenin bölümünde; maksat ve olgu sözlükte."""
    dogrulayici = Draft202012Validator(ortak.sema_oku("cizge.schema.json"), registry=registry)
    dosyalar, yukleme_hatalari = ortak.cizge_dosyalarini_yukle()
    for h in yukleme_hatalari:
        rapor.hata(h)
    kimlikler: dict[str, Path] = {}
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
            # Ağaçta döngü olmamalı
            gorulen, x = set(), d
            while x and x.get("ust"):
                if x["id"] in gorulen:
                    rapor.hata(f"{yer}: üst zincirinde döngü var")
                    break
                gorulen.add(x["id"])
                x = dugumler.get(x["ust"])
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


def cevsen_yerini_denetle(rapor: Rapor, konum: str, y: dict) -> None:
    """Cevşen yeri (K-054): bab numarası cümle kimliğiyle uyuşmalı."""
    bab = ortak.cevsen_babi(y["metin_id"])
    if bab is None:
        rapor.hata(f"{konum}: {y['metin_id']} Cevşen'in 100 babı içinde değil")
    elif bab != y["bab"]:
        rapor.hata(f"{konum}: {y['metin_id']} {bab}. babda; 'bab: {y['bab']}' yazılmış")


def olgu_cevsenini_denetle(rapor: Rapor) -> None:
    """Olgunun Cevşen'deki anışları (K-054): isimler sözlükte, bab doğru, aynı ifade iki kez yazılmaz."""
    for oid, o in rapor.olgular.items():
        konum, gorulen = goreli(rapor.olgu_dosyasi[oid]), set()
        for c in o.get("cevsen") or []:
            yer = f"{konum}: olgu '{oid}' (Cevşen {c['bab']}. bab)"
            cevsen_yerini_denetle(rapor, yer, c)
            for isim in c["isimler"]:
                if isim not in rapor.esmalar:
                    rapor.hata(f"{yer}: isim '{isim}' Esmâ sözlüğünde yok (esmalar/*.yaml)")
            if (c["metin_id"], c["ifade"]) in gorulen:
                rapor.uyari(f"{yer}: aynı ifade iki kez yazılmış")
            gorulen.add((c["metin_id"], c["ifade"]))


def esma_atfini_denetle(rapor: Rapor, konum: str, olgu: str, x: dict, kapsam: set | None = None,
                        meal_metni: str | None = None) -> None:
    """Bir olgu atfının Esmâ'sı (K-053): isimler sözlükte; ya isim ya da
    'isim bağlamda anılmıyor' notu; ayette Arapça kelimeler kartın ayetlerinde, meal sözü Diyanet mealinde."""
    esma = x.get("esma") or []   # isim ya da not, yalnız biri: şema denetler (K-057)
    for e in esma:
        for isim in e.get("isimler") or []:
            if isim not in rapor.esmalar:
                rapor.hata(f"{konum}: olgu '{olgu}': isim '{isim}' Esmâ sözlüğünde yok (esmalar/*.yaml)")
        for ref in e.get("arapca") or []:
            coz = ortak.arapca_ref_coz(ref)
            if kapsam is None:
                rapor.hata(f"{konum}: olgu '{olgu}': Esmâ için Arapça kelime ({ref}) yalnız ayet kartında yazılır")
            elif coz and (coz[0], coz[1]) not in kapsam:
                rapor.hata(f"{konum}: olgu '{olgu}': Esmâ kelimesi {ref} kartın ayetlerinde değil")
        if e.get("meal") and meal_metni is not None and e["meal"] not in meal_metni:
            rapor.hata(f"{konum}: olgu '{olgu}': Esmâ sözü '{e['meal']}' Diyanet mealinde aynen geçmiyor")


# --- Kart denetimleri ------------------------------------------------------

def _sunnah_koleksiyonlari() -> set[str]:
    kayit = (ortak.yaml_oku(ortak.KOK / "kaynaklar" / "korpuslar.yaml") or {}).get("korpuslar") or {}
    return set((kayit.get("sunnah-com") or {}).get("koleksiyon_adlari") or [])


def _ayet_araligi(kart_id: str) -> tuple[int, int] | None:
    m = re.match(r"^ayet\.[a-z0-9-]+\.(\d+)(?:-(\d+))?$", kart_id or "")
    if not m:
        return None
    bas = int(m.group(1))
    return bas, int(m.group(2) or bas)


def _ayet_parcasini_denetle(rapor: Rapor, konum: str, v: dict, kuran, durum) -> None:
    """Bir ayet aralığı (tekil kartın kendisi ya da derleme kartının bir ayet yeri, K-047): aralık,
    önbellekler (Arapça, Diyanet meali) ve vurgular (K-027)."""
    ayetler = v.get("ayetler") or {}
    bas, bit = ayetler.get("baslangic"), ayetler.get("bitis")
    sure_no = (v.get("sure") or {}).get("numara")
    if isinstance(bas, int) and isinstance(bit, int):
        if bit < bas:
            rapor.hata(f"{konum}: ayetler.bitis, baslangic'tan küçük olamaz")
        if isinstance(sure_no, int) and 1 <= sure_no <= 114:
            sayi = ortak.AYET_SAYILARI[sure_no - 1]
            if bit > sayi:
                rapor.hata(f"{konum}: {sure_no}. sure {sayi} ayettir; {bit}. ayet yok")
            elif kuran is not None:
                eksik = [(sure_no, a) for a in range(bas, bit + 1) if (sure_no, a) not in kuran]
                rapor.kuran_eksik.extend(eksik)
                if eksik and durum == "onayli":
                    rapor.hata(f"{konum}: Arapça metni önbellekte olmayan ayet(ler): {ortak.ayet_listesi(eksik)}")
            if bit <= sayi and rapor.meal is not None:
                rapor.meal_eksik.extend((sure_no, a) for a in range(bas, bit + 1) if (sure_no, a) not in rapor.meal)
    # Vurgular: Diyanet mealinde aynen geçmeli; Arapça kelimeler aralığın ayetlerinde olmalı (K-027)
    vurgular = ortak.vurgu_ogeleri(v.get("vurgu"))
    meal_metni = ortak.kart_meali(v, rapor.meal)
    if meal_metni is not None:
        for sorun in ortak.vurgu_konumlari(meal_metni, [x["meal"] for x in vurgular])[1]:
            (rapor.uyari if "birden çok" in sorun else rapor.hata)(f"{konum}: {sorun}")
    gorulen_kelime: dict[tuple, str] = {}
    for x in vurgular:
        for ref in x.get("arapca") or []:
            coz = ortak.arapca_ref_coz(ref)
            if not coz:
                continue  # biçim şemada denetlenir
            s, a, k1, k2 = coz
            if s != sure_no or not (isinstance(bas, int) and isinstance(bit, int) and bas <= a <= bit):
                rapor.hata(f"{konum}: vurgu '{x['meal']}': {ref} kartın ayetlerinde değil")
                continue
            if k2 < k1:
                rapor.hata(f"{konum}: vurgu '{x['meal']}': {ref} aralığı ters")
                continue
            if kuran is not None and (s, a) in kuran:
                sayi_k = sum(1 for _, n in ortak.arapca_kelimeler(kuran[(s, a)]) if n)
                if k2 > sayi_k:
                    rapor.hata(f"{konum}: vurgu '{x['meal']}': {s}:{a} ayetinde {sayi_k} kelime var ({ref})")
            for k in range(k1, k2 + 1):
                if (s, a, k) in gorulen_kelime and gorulen_kelime[(s, a, k)] != x["meal"]:
                    rapor.hata(f"{konum}: {s}:{a}:{k} kelimesi iki vurguda: "
                               f"'{gorulen_kelime[(s, a, k)]}' ve '{x['meal']}'")
                gorulen_kelime[(s, a, k)] = x["meal"]


def kartlari_denetle(rapor: Rapor, registry, bib: set[str] | None, kuran) -> dict[str, Kart]:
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

        # 3a) Olgu atıfları (K-049): sözlükte olmalı; kart düzeyinde hadiste cümle kimliği,
        # ayette kelimeler (veçhedeki atfın yeri veçhenin yeridir)
        for x, vc in ortak.kart_olgu_atiflari(v):
            if "olgu" not in x:
                continue  # biçim şemada denetlenir
            if x["olgu"] not in rapor.olgular:
                rapor.hata(f"{konum}: olgu '{x['olgu']}' sözlükte yok (olgular/*.yaml)")
            if vc is None and kart.tur == "hadis" and not x.get("metin_id"):
                rapor.uyari(f"{konum}: olgu '{x['olgu']}' için cümle kimliği (metin_id) yok")
            if kart.tur == "ayet":
                parcalar = (vc.get("ayet_yerleri") or []) if vc else ortak.ayet_parcalari(v)
                kapsam = {c for p in parcalar for c in ortak.parca_ayetleri(p)}
                for ref in x.get("arapca") or []:
                    coz = ortak.arapca_ref_coz(ref)
                    if coz and (coz[0], coz[1]) not in kapsam:
                        rapor.hata(f"{konum}: olgu '{x['olgu']}': {ref} kartın ayetlerinde değil")
                if not x.get("arapca") and not x.get("metin_id"):
                    rapor.uyari(f"{konum}: olgu '{x['olgu']}' için ayetteki kelimeler (arapca) ya da Risale yeri (metin_id) yok")
                meal_kapsam = " ".join(filter(None, (rapor.meal.get(c) for c in sorted(kapsam)))) if rapor.meal else None
                esma_atfini_denetle(rapor, konum, x["olgu"], x, kapsam, meal_kapsam)
            else:
                esma_atfini_denetle(rapor, konum, x["olgu"], x)

        # 3b) Kavramlar (K-023)
        for kavram in v.get("kavramlar") or []:
            if kavram not in rapor.kavramlar:
                rapor.hata(f"{konum}: kavram '{kavram}' sözlükte yok (kavramlar/*.yaml)")

        # 4) Durum ve açık notlar
        notlar = v.get("dogrulama_notlari") or []
        rapor.acik_not += len(notlar)
        onayli = v.get("durum") == "onayli"
        if onayli and notlar:
            rapor.hata(f"{konum}: 'onayli' kartta {len(notlar)} açık doğrulama notu var")

        # 5) Kaynakça
        if bib is None:
            rapor.uyari("kaynaklar/kaynakca.bib bulunamadı; kaynak anahtarları denetlenmedi")
            bib = set()  # uyarıyı bir kez ver
        elif bib:
            for anahtar in v.get("kaynaklar") or []:
                if anahtar not in bib:
                    (rapor.hata if onayli else rapor.uyari)(
                        f"{konum}: kaynak anahtarı '{anahtar}' kaynakca.bib içinde yok"
                    )

        # 6) Türe özgü kurallar
        if kart.tur == "ayet":
            derleme = ortak.derleme_mi(v)
            if derleme:
                # Derleme kartı (K-047): veçhe kimlikleri tekil, her veçhenin kendi Risale tefsir notu
                gorulen_vech = set()
                for x in v.get("vecheler") or []:
                    if x["id"] in gorulen_vech:
                        rapor.hata(f"{konum}: veçhe kimliği '{x['id']}' tekrarlanmış")
                    gorulen_vech.add(x["id"])
                    if v.get("durum") in ("incelemede", "onayli") and not any(
                            t.get("not") for t in x.get("tefsir_notlari") or []):
                        rapor.hata(f"{konum}: veçhe '{x['id']}': incelemeye/onaya gönderilmeden önce Risale tefsir notu doldurulmalı")
            else:
                ay = v.get("ayetler") or {}
                aralik = _ayet_araligi(kid)
                if aralik and isinstance(ay.get("baslangic"), int) and aralik != (ay.get("baslangic"), ay.get("bitis")):
                    rapor.hata(f"{konum}: id'deki ayet aralığı {aralik} ile 'ayetler' alanı "
                               f"({ay.get('baslangic')}, {ay.get('bitis')}) uyuşmuyor")
                elif not aralik:
                    rapor.hata(f"{konum}: ayet kartının id'si 'ayet.<sure>.<ilk>[-<son>]' biçiminde olmalı "
                               "(derleme kartı değilse; K-047)")
                dolu = sum(1 for t in v.get("tefsir_notlari") or [] if t.get("not"))
                # Tefsir yalnız Risale-i Nur (K-044): incelemeden önce Risale notu dolu olmalı
                if v.get("durum") in ("incelemede", "onayli") and dolu < 1:
                    rapor.hata(f"{konum}: incelemeye/onaya gönderilmeden önce Risale tefsir notu doldurulmalı")
            for parca in ortak.ayet_parcalari(v):
                _ayet_parcasini_denetle(rapor, konum, parca, kuran, v.get("durum"))

        elif kart.tur == "hadis":
            # Risale'de yer: bölüm ve e-Risale cümle kimliği (K-043, K-046)
            ry = v.get("risale_yeri") or {}
            if onayli and not (ry.get("bolum") and ry.get("metin_id")):
                rapor.hata(f"{konum}: 'onayli' hadis kartında Risale'deki bölüm ve cümle kimliği (metin_id) zorunlu")
            # sunnah.com kimliği (K-024)
            for ref in ortak.hadis_atiflari(kart):
                koleksiyon = ref.split(":", 1)[0]
                if koleksiyon not in _sunnah_koleksiyonlari():
                    rapor.hata(f"{konum}: '{ref}': sunnah.com'da '{koleksiyon}' diye bir koleksiyon yok")
                elif rapor.hadis is not None and ref not in rapor.hadis:
                    rapor.hadis_eksik.append((ref, kid))
                    if onayli:
                        rapor.hata(f"{konum}: '{ref}' hadis önbelleğinde yok (python araclar/hadis_al.py)")
            # Tema kartının veçheleri (K-038, K-047): kimlik tekil; onaylı kartta her yerin cümle kimliği
            gorulen = set()
            for x in v.get("vecheler") or []:
                if x["id"] in gorulen:
                    rapor.hata(f"{konum}: veçhe kimliği '{x['id']}' tekrarlanmış")
                gorulen.add(x["id"])
                if onayli and any(not y.get("metin_id") for y in x["yerler"]):
                    rapor.hata(f"{konum}: 'onayli' hadis kartında veçhe '{x['id']}' yerlerinin cümle kimliği zorunlu")

    return kimlikler


# --- Bağlantı denetimleri ---------------------------------------------------

def _gereken_onay(tur_k: str, tur_h: str) -> str:
    yasa_k, yasa_h = tur_k == "yasa", tur_h == "yasa"
    if yasa_k and yasa_h:
        return "bilim"
    if yasa_k != yasa_h:
        return "capraz"
    return "ilahiyat"


def _onay_yeterli(gereken: str, alanlar: set[str]) -> bool:
    ilahiyat = bool(alanlar & {"ilahiyat", "risale"})
    if gereken == "bilim":
        return "bilim" in alanlar
    if gereken == "ilahiyat":
        return ilahiyat
    return "bilim" in alanlar and ilahiyat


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
            # Ayet → hadis: hadis kartının Kur'an atıflarıyla tutarlılık (K-026, K-047)
            if tur == "anlatir":
                kapsam = {c for p in ortak.ayet_parcalari(kimlikler[k].veri) for c in ortak.parca_ayetleri(p)}
                atif = set()
                for x in kimlikler[hd].veri.get("kuran_atiflari") or []:
                    parca = str(x.get("ayet", "")).split("-")
                    if all(p.isdigit() for p in parca):
                        atif |= {(x.get("sure"), a) for a in range(int(parca[0]), int(parca[-1]) + 1)}
                if not kapsam & atif:
                    rapor.uyari(f"{b.konum}: '{hd}' kartının kuran_atiflari alanında '{k}' kartının ayetleri yok; "
                                "atfı hadis kartına da ekleyin")
            anahtar = (k, hd, tur) if tanim.get("yonlu", True) else (*sorted((k, hd)), tur)
            if anahtar in gorulen:
                rapor.hata(f"{b.konum}: aynı bağlantı zaten var ({gorulen[anahtar]})")
            else:
                gorulen[anahtar] = b.konum

            alanlar = {o.get("alan") for o in veri.get("onaylar") or []}
            rapor.baglanti_onay[b.konum] = _onay_yeterli(_gereken_onay(tur_k, tur_h), alanlar)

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
    yol = ortak.goreli(ortak.KURAN_METNI)
    try:
        kuran, _ = ortak.kuran_metni_yukle()
        if kuran is None:
            rapor.uyari(f"Kur'an metni önbelleği bulunamadı ({yol}); slaytlarda Arapça metin çıkmaz.")
    except ValueError as h:
        kuran = None
        rapor.hata(f"Kur'an metni önbelleği okunamadı: {h}")
    rapor.kuran = kuran
    for ad, yukle, alan in (("Diyanet meali", ortak.meal_yukle, "meal"), ("hadis", ortak.hadis_metni_yukle, "hadis")):
        try:
            veri, _ = yukle()
            setattr(rapor, alan, veri)
            if veri is None:
                rapor.uyari(f"{ad} önbelleği bulunamadı")
        except ValueError as h:
            rapor.hata(f"{ad} önbelleği okunamadı: {h}")
    kavramlari_denetle(rapor, registry)
    olgulari_denetle(rapor, registry)
    esmalari_denetle(rapor, registry)
    maksadlari_denetle(rapor, registry)
    cizgeleri_denetle(rapor, registry)
    kimlikler = kartlari_denetle(rapor, registry, bib, kuran)
    olgu_cevsenini_denetle(rapor)
    kullanilan = {x.get("olgu") for k in rapor.kartlar for x, _ in ortak.kart_olgu_atiflari(k.veri)}
    kullanilan |= {o for _, c in rapor.cizgeler for n in c["dugumler"] for o in ortak.metin_idleri(n.get("olgu"))}
    for oid in rapor.olgular:
        if oid not in kullanilan:
            rapor.uyari(f"{goreli(rapor.olgu_dosyasi[oid])}: olgu '{oid}' ne bir kartta ne bir çizgede anılıyor")
    anilan_isim = {i for k in rapor.kartlar for x, _ in ortak.kart_olgu_atiflari(k.veri)
                   for e in x.get("esma") or [] for i in e.get("isimler") or []}
    anilan_isim |= {i for o in rapor.olgular.values() for c in o.get("cevsen") or [] for i in c["isimler"]}
    anilan_isim |= {i for f in rapor.fenler.values() for y in f["yerler"] for i in y["isimler"]}
    anilan_isim |= {kid for _, c in rapor.cizgeler for _, kid, _ in ortak.cizge_esma_atiflari(c, rapor.esmalar)}
    for kid, x in rapor.esmalar.items():
        if kid not in anilan_isim:
            rapor.uyari(f"{goreli(rapor.esma_dosyasi[kid])}: isim '{kid}' hiçbir olguda ya da çizgede anılmıyor")
    anilan_maksad = {x["ust"] for x in rapor.maksadlar.values() if x.get("ust")}
    anilan_maksad |= {m["maksad"] for _, c in rapor.cizgeler for m in c.get("maksad") or []}
    for mid in rapor.maksadlar:
        if mid not in anilan_maksad:
            rapor.uyari(f"{goreli(rapor.maksad_dosyasi[mid])}: maksat '{mid}' hiçbir çizgede anılmıyor")
    baglantilari_denetle(rapor, registry, kimlikler)
    aday_kararlarini_denetle(rapor, registry, kimlikler)
    canli_gorselleri_denetle(rapor, kimlikler)
    if rapor.kuran_eksik:
        rapor.uyari(
            f"Kur'an metni önbelleğinde {len(set(rapor.kuran_eksik))} ayet eksik; bu ayetlerin slaytında "
            f"Arapça metin çıkmaz. Claude, quran.ai fetch_quran (ar-uthmani-hafs) ile alıp {yol} "
            f"dosyasına eklemeli: {ortak.ayet_listesi(rapor.kuran_eksik)}"
        )
    if rapor.meal_eksik:
        rapor.uyari(
            f"Diyanet meali önbelleğinde {len(set(rapor.meal_eksik))} ayet eksik. Claude, quran.ai "
            f"fetch_translation (tr-diyanet) ile alıp {ortak.goreli(ortak.MEAL_DIYANET)} dosyasına olduğu gibi "
            f"eklemeli: {ortak.ayet_listesi(rapor.meal_eksik)}"
        )
    if rapor.hadis_eksik:
        rapor.uyari(
            f"Hadis önbelleğinde {len({r for r, _ in rapor.hadis_eksik})} hadis eksik: "
            + ", ".join(sorted({r for r, _ in rapor.hadis_eksik}))
            + ". Almak için: SUNNAH_API_KEY=... python araclar/hadis_al.py"
        )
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
    olgulu = sum(1 for k in rapor.kartlar if ortak.kart_olgu_atiflari(k.veri))
    print(f"Olgular      : {len(rapor.olgular)}  (olgu atfı olan kart: {olgulu})")
    esmali = sum(1 for k in rapor.kartlar for x, _ in ortak.kart_olgu_atiflari(k.veri) if x.get("esma"))
    notlu = sum(1 for k in rapor.kartlar for x, _ in ortak.kart_olgu_atiflari(k.veri) if x.get("esma_notu"))
    print(f"Esmâ         : {len(rapor.esmalar)}  (ismi yazılı atıf: {esmali}, "
          f"'isim bağlamda anılmıyor': {notlu}; "
          f"Cevşen yeri yazılı isim: {sum(1 for x in rapor.esmalar.values() if x.get('cevsen'))}, "
          f"Cevşen'de ismi yazılı olgu: {sum(1 for o in rapor.olgular.values() if o.get('cevsen'))})")
    maksadli = sum(1 for _, c in rapor.cizgeler if c.get("maksad"))
    maksadsiz = sum(1 for _, c in rapor.cizgeler if c.get("maksad_notu"))
    print(f"Maksatlar    : {len(rapor.maksadlar)}  (maksadı yazılı çizge: {maksadli}, 'maksat bağlamda anılmıyor': {maksadsiz})")
    alanli = sorted({a for f in rapor.fenler.values() for a in f["alanlar"]})
    dugum = sum(len(c["dugumler"]) for _, c in rapor.cizgeler)
    olgu = sum(1 for _, c in rapor.cizgeler for d in c["dugumler"] if d["tur"] == "olgu")
    print(f"Çizgeler     : {len(rapor.cizgeler)}  (düğüm: {dugum}, olgu düğümü: {olgu})")
    print(f"Fenler       : {len(rapor.fenler)}  (bilim alanına eşlenen alan: {len(alanli)}: {', '.join(alanli)})")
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
    ap = argparse.ArgumentParser(description="Kartları ve bağlantıları doğrular.")
    ap.add_argument("--uyarilar-hata", action="store_true", help="Uyarıları da hata say")
    args = ap.parse_args()
    rapor = dogrula()
    raporu_yazdir(rapor)
    if rapor.hatalar or (args.uyarilar_hata and rapor.uyarilar):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
