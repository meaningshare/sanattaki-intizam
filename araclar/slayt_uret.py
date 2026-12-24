#!/usr/bin/env python3
"""Kartlardan Quarto (revealjs + pptx) slayt dosyası üretir.

Kullanım:
    python araclar/slayt_uret.py                       # bütün kartlar, mana katmanı kapalı
    python araclar/slayt_uret.py --mana                # tefekkür notlarını da göster
    python araclar/slayt_uret.py --turler yasa,ayet    # yalnızca bu türler
    python araclar/slayt_uret.py --en-az-durum incelemede
    quarto render ciktilar/slaytlar.qmd                # HTML (revealjs) ve PowerPoint üretir

Tasarım:
  * Her kart bir slayt. Ayrıntılar (çalışma prensibi, tefsir notları, açık notlar) konuşmacı notunda.
  * Renk bantları katmanları ayırır: mavi bilim, yeşil mana/hakikat.
  * 'Ekip yorumu' olan bağlantılar slaytta açıkça öyle etiketlenir.
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import shutil
import sys
from pathlib import Path

import ortak
from dogrula import dogrula, raporu_yazdir
from ortak import Kart

# --- Okunur etiketler --------------------------------------------------------

ETIKET = {
    # alan
    "mekanik": "Mekanik", "termodinamik": "Termodinamik", "istatistiksel_fizik": "İstatistiksel fizik",
    "elektromanyetizma": "Elektromanyetizma", "optik_dalgalar": "Optik ve dalgalar", "kuantum": "Kuantum",
    "gorelilik": "Görelilik", "kimya": "Kimya", "biyoloji": "Biyoloji", "yer_uzay": "Yer ve uzay",
    "matematik": "Matematik", "bilgi_sinyal": "Bilgi ve sinyal", "muhendislik": "Mühendislik",
    # statü
    "temel_ilke": "Temel ilke", "kuram": "Kuram", "turetilmis_yasa": "Türetilmiş yasa",
    "ampirik_baginti": "Ampirik bağıntı", "teorem": "Teorem", "temel_sabit": "Temel sabit",
    # ölçek
    "atomalti": "Atomaltı", "atom": "Atom", "molekul": "Molekül", "hucre": "Hücre", "organizma": "Organizma",
    "ekosistem": "Ekosistem", "gezegen": "Gezegen", "yildiz": "Yıldız", "galaksi": "Galaksi", "evren": "Evren",
    "olcekten_bagimsiz": "Ölçekten bağımsız",
    # kalıp
    "aki_gradyan": "Akı = −k·gradyan", "ters_kare": "Ters kare", "degisime_direnc": "Değişime direnç",
    "ustel_bozunma": "Üstel bozunma", "rezonans": "Rezonans", "simetri_korunum": "Simetri → korunum",
    "ekstremum": "Ekstremum ilkesi", "dalga": "Dalga", "difuzyon": "Difüzyon", "guc_yasasi": "Güç yasası",
    "denge_geri_besleme": "Denge / geri besleme", "kuantumlanma": "Kuantumlanma", "istatistiksel": "İstatistiksel",
    # ayet yapısı
    "kasem": "Yemin", "efela_daveti": "“Efelâ…” daveti", "e_lem_yerav": "“E lem yerav” sorusu",
    "nazar_emri": "Bakma emri", "seyru_fil_ard": "“Seyrû fi'l-ard” emri", "diger": "Diğer",
    # bağlantı
    "ayni_kalip": "aynı kalıp", "turetilir": "türetilir", "dikkat_ceker": "dikkat çeker",
    "ornekler": "örnekler",
    "adeti_asar": "âdeti aşar", "anlatir": "anlatır",
    "kaynak_metin": "kaynak metin", "klasik_tefsir": "klasik tefsir", "ekip_yorumu": "ekip yorumu",
    "ekip_ozeti": "ekip özeti",
    # meal kaynağı
    "calisma_meali": "çalışma meali", "diyanet": "Diyanet meali", "tr-diyanet": "Diyanet meali", "elmalili": "Elmalılı meali",
    "yuksek": "yüksek", "orta": "orta", "dusuk": "düşük",
    # durum
    "taslak": "TASLAK", "incelemede": "İNCELEMEDE", "onayli": "ONAYLI",
}

TUR_BASLIK = {"ayet": "Kur'an", "hadis": "Hadisler", "yasa": "Bilim"}
TUR_SIRASI = ("ayet", "hadis", "yasa")  # sunumdaki bölüm sırası: bilimsel yasalar en sonda

ARAP_RAKAM = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")


def e(deger) -> str:
    return ETIKET.get(str(deger), str(deger).replace("_", " "))


def md(metin) -> str:
    """Kart metnini Markdown'da güvenle göstermek için kaçış uygular."""
    if metin is None:
        return ""
    return _kacis(" ".join(str(metin).split()))


def _kacis(s: str) -> str:
    """Markdown özel karakterlerinden kaçar; boşluklara dokunmaz."""
    for ch in "\\*_`[]<>#|":
        s = s.replace(ch, "\\" + ch)
    return s


VURGU_RENK_SAYISI = 8  # stil.css: .vurgu.v1 ... .v8


def meal_vurgulu(metin: str, vurgular: list) -> str:
    """Meali Markdown'a çevirir; 'vurgu' ifadeleri sırasıyla ayrı renk sınıfı alır (K-013, K-027)."""
    metin = " ".join(str(metin).split())
    ifadeler = [" ".join(v["meal"].split()) for v in ortak.vurgu_ogeleri(vurgular)]
    konumlar, _ = ortak.vurgu_konumlari(metin, ifadeler)
    parca, onceki = [], 0
    for bas, son, i in konumlar:
        if bas < onceki:  # üst üste binen vurgu (dogrula.py hata verir); atla
            continue
        parca.append(_kacis(metin[onceki:bas]))
        parca.append(f"[{_kacis(metin[bas:son])}]{{.vurgu .v{i % VURGU_RENK_SAYISI + 1}}}")
        onceki = son
    parca.append(_kacis(metin[onceki:]))
    return "".join(parca)


def arapca_vurgulu(metin: str, sure: int, ayet: int, renkler: dict) -> str:
    """Ayetin Arapça metni; vurgulanan kelimeler mealdeki karşılığıyla aynı renk sınıfını alır (K-027).
    Art arda aynı renkteki kelimeler tek parçada toplanır (aradaki durak işareti, iki yanı aynı
    renkteyse parçaya katılır). Metne dokunulmaz."""
    parcalar = ortak.arapca_kelimeler(metin)
    renk = [renkler.get((sure, ayet, no)) if no else None for _, no in parcalar]
    for i, (_, no) in enumerate(parcalar):
        if no is None and 0 < i < len(parcalar) - 1 and renk[i - 1] is not None and renk[i - 1] == renk[i + 1]:
            renk[i] = renk[i - 1]
    gruplar: list[list] = []
    for (parca, _), r in zip(parcalar, renk):
        if gruplar and gruplar[-1][0] == r:
            gruplar[-1][1].append(parca)
        else:
            gruplar.append([r, [parca]])
    return " ".join(f"[{' '.join(p)}]{{.vurgu .v{r % VURGU_RENK_SAYISI + 1}}}" if r is not None else " ".join(p)
                    for r, p in gruplar)


def ilk_cumle(metin: str) -> str:
    s = " ".join(str(metin).split())
    i = s.find(". ")
    return s if i == -1 else s[: i + 1]


_TR_SIRA = {h: i for i, h in enumerate("abcçdefgğhıijklmnoöpqrsştuüvwxyz")}
_SAPKASIZ = str.maketrans("âîû", "aiu")


def tr_anahtar(metin: str) -> list[int]:
    """Türkçe alfabe sırası (ç, ğ, ı, ö, ş, ü yerinde; I/İ doğru küçülür; şapkalı harf şapkasız sayılır).
    Boşluk, rakam ve noktalama harflerden önce gelir."""
    s = str(metin).replace("I", "ı").replace("İ", "i").lower().translate(_SAPKASIZ)
    return [1000 + _TR_SIRA[h] if h in _TR_SIRA else ord(h) for h in s]


# --- Slayt parçaları ----------------------------------------------------------

def _rozet(kart: Kart) -> list[str]:
    if kart.durum == "onayli":
        return []
    return [f"[{e(kart.durum)}]{{.rozet .{kart.durum}}}", ""]


def _baglanti_satirlari(kart: Kart, baglantilar, kimlikler, onay) -> list[str]:
    satirlar = []
    for b in baglantilar:
        v = b.veri
        if kart.id not in (v["kaynak"], v["hedef"]):
            continue
        diger_id = v["hedef"] if v["kaynak"] == kart.id else v["kaynak"]
        diger = kimlikler.get(diger_id)
        if diger is None:
            continue
        ok = "→" if v["kaynak"] == kart.id else "←"
        durum = "hakem onaylı" if onay.get(b.konum) else "hakem bekliyor"
        satirlar.append(
            f"{ok} **{md(diger.ad)}** — *{e(v['tur'])} · {e(v['kuran'])} · güven: {e(v['guven'])} · {durum}*"
        )
    if not satirlar:
        return []
    return ["::: {.baglantilar}", *[s + "\\" if i < len(satirlar) - 1 else s for i, s in enumerate(satirlar)], ":::", ""]


def _notlar(bolumler: list[tuple[str, str | list[str] | None]]) -> list[str]:
    cikti = ["::: notes"]
    for baslik, icerik in bolumler:
        if not icerik:
            continue
        if isinstance(icerik, list):
            cikti.append(f"**{baslik}:**\n")
            cikti.extend(f"- {md(x)}" for x in icerik)
            cikti.append("")
        else:
            cikti.append(f"**{baslik}:** {md(icerik)}\n")
    cikti.append(":::")
    return cikti


def _mana(kart: Kart, mana: bool) -> list[str]:
    tn = kart.veri.get("tefekkur_notu")
    if not (mana and tn):
        return []
    return ["::: {.bant .mana}", f"**Tefekkür:** {md(tn['metin'])}", ":::", ""]


def slayt_yasa(kart: Kart, ctx) -> list[str]:
    v = kart.veri
    et = v.get("etiketler", {})
    s = [f"## {md(kart.ad)} {{.kart .kart-yasa}}", "", *_rozet(kart)]
    s += ["::: {.oz}", md(v["oz"]["tr"]), ":::", ""]
    if v.get("denklem"):
        s += ["::: {.denklem}", f"$${v['denklem']['latex']}$$", ":::", ""]
    s += ["::: {.bant .bilim}", "**Nerede kullanılır?** " + " · ".join(md(k) for k in v.get("kullanim", [])), ":::", ""]
    s += ["::: {.bant .sinir}", f"**Sınır:** {md(ilk_cumle(v['gecerlilik']))}", ":::", ""]
    s += _mana(kart, ctx["mana"])
    s += _baglanti_satirlari(kart, ctx["baglantilar"], ctx["kimlikler"], ctx["onay"])
    kesif = v.get("kesif", {})
    kunye = [f"{', '.join(kesif.get('kim', []))}, {kesif.get('yil', '')}",
             " / ".join(e(a) for a in et.get("alan", [])), e(et.get("statu", "")),
             " / ".join(e(o) for o in et.get("olcek", []))]
    kunye += [e(k) for k in et.get("kalip", [])]
    s += ["::: {.kunye}", md(" · ".join(x for x in kunye if x)), ":::", ""]
    s += _notlar([
        ("Denklem", (v.get("denklem") or {}).get("aciklama")),
        ("Çalışma prensibi", v.get("calisma_prensibi")),
        ("Geçerlilik", v.get("gecerlilik")),
        ("Keşif", kesif.get("nasil")),
        ("Kaynaklar", ", ".join(v.get("kaynaklar", []))),
        ("Açık doğrulama notları", v.get("dogrulama_notlari")),
    ])
    return s


def _olgu_adlari(v: dict, ctx) -> list[str] | None:
    """Kartın (ve veçhelerinin) olgu atıflarının adları (K-049), konuşmacı notu için."""
    adlar = dict.fromkeys(((ctx.get("olgular") or {}).get(x["olgu"]) or {}).get("ad", {}).get("tr") or x["olgu"]
                          for x, _ in ortak.kart_olgu_atiflari(v))
    return list(adlar) or None


def ayet_etiketi(v: dict) -> str:
    """Bir ayet aralığının etiketi, ör. 'Tûr 52:1-8' (tekil kart ya da derleme kartının ayet yeri)."""
    sure, ay = v["sure"], v["ayetler"]
    aralik = f"{ay['baslangic']}" if ay["baslangic"] == ay["bitis"] else f"{ay['baslangic']}-{ay['bitis']}"
    return f"{sure['ad']} {sure['numara']}:{aralik}"


def _ayet_govdesi(v: dict, ctx) -> list[str]:
    """Bir ayet aralığının Arapça metni ve Diyanet meali, vurgular aynı renkte (K-027)."""
    sure, ay = v["sure"], v["ayetler"]
    kuran = ctx["kuran"]
    renkler = ortak.arapca_renkleri(v.get("vurgu"))
    parcalar = []
    for a in range(ay["baslangic"], ay["bitis"] + 1) if kuran else ():
        metin = kuran.get((sure["numara"], a))
        if metin:
            # Ayet numarası düz parantezle: süslü ayet parantezleri (﴿﴾) bazı
            # PowerPoint/LibreOffice sürümlerinde sağdan-sola düzende kayıyor.
            parcalar.append(f"{arapca_vurgulu(metin, sure['numara'], a, renkler)} ({str(a).translate(ARAP_RAKAM)})")
    s = []
    if parcalar:
        s += ['::: {.arapca dir="rtl" lang="ar"}', " ".join(parcalar), ":::", ""]
    else:
        s += ["[Arapça metin önbellekte yok (kaynaklar/kuran-metni.yaml; bkz. dogrula.py uyarısı).]{.soluk}", ""]
    meal = ortak.kart_meali(v, ctx.get("meal"))
    if meal:
        s += ["::: {.meal}", f"{meal_vurgulu(meal, v.get('vurgu'))} ({md(ayet_etiketi(v))})", ":::", ""]
    else:
        s += ["[Diyanet meali önbellekte yok (kaynaklar/meal-diyanet.yaml; bkz. dogrula.py uyarısı).]{.soluk}", ""]
    return s


def slayt_ayet(kart: Kart, ctx) -> list[str]:
    """Yalnız Arapça metin ve meal (sonunda parantez içinde sure ve ayet no).
    Başlık, durum rozeti, besmele ve kelimeler gösterilmez; kartın adı yalnız menüde görünür;
    öz, kelimeler ve künye konuşmacı notuna gider. Uzun kartlar slayta sığsın diye gövde
    yazısı tarayıcıda küçültülür (sablonlar/sigdir.html)."""
    v = kart.veri
    if ortak.derleme_mi(v):
        return slayt_derleme(kart, ctx)
    # Menüde sondaki "yemin" / "bakmazlar mı?" yazılmaz (kartın adı değişmez).
    menu_adi = re.sub(r"\s+(?:yemin|bakmazlar mı\?)$", "", str(kart.ad)).replace('"', "'")
    kimlik = str(kart.id).replace(".", "-")
    s = [f'## {{#{kimlik} .kart .kart-ayet data-menu-title="{menu_adi}"}}', "", ":::: {.govde}", ""]
    s += _ayet_govdesi(v, ctx)
    s += _mana(kart, ctx["mana"])
    s += _baglanti_satirlari(kart, ctx["baglantilar"], ctx["kimlikler"], ctx["onay"])
    s += ["::::", ""]
    tefsir = [f"{t['kaynak']}: {t['not'] or '(doldurulmadı)'}" for t in v.get("tefsir_notlari", [])]
    ry = v.get("risale_yorumu") or {}
    kunye = "Yapı: " + ", ".join(e(y) for y in v.get("yapi", [])) + " · Konu: " + ", ".join(e(k) for k in v.get("konu", []))
    s += _notlar([
        ("Ad", kart.ad),
        ("Öz", v["oz"]["tr"]),
        ("Kelimeler", [f"{k['kelime']}: {k['anlam']}" for k in v.get("anahtar_kelimeler") or []]),
        ("Künye", kunye),
        ("Tefsir notları", tefsir),
        ("Olgular", _olgu_adlari(v, ctx)),
        ("Risale'deki yorumu", (f"{ry.get('yer')}: {ry.get('ozet')}" if ry.get("yer") else None)),
        ("Kaynaklar", ", ".join(v.get("kaynaklar", []))),
        ("Arapça metin", "quran.ai, ar-uthmani-hafs (kaynaklar/kuran-metni.yaml)"),
        ("Meal", "Diyanet İşleri Başkanlığı, Kur'an-ı Kerim Meâli (quran.ai, tr-diyanet)"),
        ("Açık doğrulama notları", v.get("dogrulama_notlari")),
    ])
    return s


def slayt_derleme(kart: Kart, ctx) -> list[str]:
    """Derleme ayet kartı (K-047, ör. Mucizeler): her veçhe ayrı slayt; menüde 'Kart: veçhe'.
    Slaytta yalnız Arapça metin ve meal; veçhenin özü ve Risale tefsir notu konuşmacı notunda."""
    v, s = kart.veri, []
    for n, x in enumerate(v.get("vecheler") or []):
        menu_adi = f"{kart.ad}: {x['ad']}".replace('"', "'")
        kimlik = f"{kart.id}-{x['id']}".replace(".", "-")
        s += [f'## {{#{kimlik} .kart .kart-ayet data-menu-title="{menu_adi}"}}', "", ":::: {.govde}", ""]
        for y in x.get("ayet_yerleri") or []:
            s += _ayet_govdesi(y, ctx)
        if n == 0:
            s += _mana(kart, ctx["mana"])
            s += _baglanti_satirlari(kart, ctx["baglantilar"], ctx["kimlikler"], ctx["onay"])
        s += ["::::", ""]
        s += _notlar([
            ("Ad", f"{kart.ad}: {x['ad']}"),
            ("Öz", " ".join(x["oz"]["tr"].split())),
            ("Tefsir notları", [f"{t['kaynak']}: {t['not'] or '(doldurulmadı)'}" for t in x.get("tefsir_notlari") or []]),
            ("Kaynaklar", ", ".join(v.get("kaynaklar", []))),
            ("Arapça metin", "quran.ai, ar-uthmani-hafs (kaynaklar/kuran-metni.yaml)"),
            ("Meal", "Diyanet İşleri Başkanlığı, Kur'an-ı Kerim Meâli (quran.ai, tr-diyanet)"),
            ("Açık doğrulama notları", v.get("dogrulama_notlari") if n == 0 else None),
        ])
        s.append("")
    return s


def slayt_hadis(kart: Kart, ctx) -> list[str]:
    """Hadis kartı (K-046): öz ve Risale'deki yeri; hadis metni yazılmaz (K-024)."""
    v = kart.veri
    ry = v.get("risale_yeri") or {}
    s = [f"## {md(kart.ad)} {{.kart .kart-hadis}}", "", *_rozet(kart)]
    s += ["::: {.oz}", md(v["oz"]["tr"]), ":::", ""]
    # Tema kartının veçheleri (K-038, K-047): adı ve Risale'deki yerleri slaytta, özü konuşmacı notunda
    vecheler = v.get("vecheler") or []
    if vecheler:
        s += [f"{n}. **{md(x['ad'])}** ({md(ortak.yer_ozeti([y['bolum'] for y in x['yerler']]))})"
              for n, x in enumerate(vecheler, 1)] + [""]
    s += ["::: {.bant .kaynak}", "**Risale:** " + md(" › ".join(x for x in (ry.get("eser"), ry.get("bolum")) if x)), ":::", ""]
    s += _mana(kart, ctx["mana"])
    s += _baglanti_satirlari(kart, ctx["baglantilar"], ctx["kimlikler"], ctx["onay"])
    s += _notlar([
        ("Veçheler", [f"{x['ad']}: {' '.join(x['oz']['tr'].split())}" for x in vecheler] or None),
        ("Olgular", _olgu_adlari(v, ctx)),
        ("Kaynak (e-Risale dipnotu)", v.get("risale_kaynagi")),
        ("sunnah.com", v.get("sunnah")),
        ("Açık doğrulama notları", v.get("dogrulama_notlari")),
    ])
    return s


URETICI = {"yasa": slayt_yasa, "ayet": slayt_ayet, "hadis": slayt_hadis}


# --- Kur'anî hakikatler: gruplar ---------------------------------------------
# Grup, kartın 'konu' listesindeki etiketten belirlenir; kart birden çok etikete uyarsa
# GRUP_ONCELIGI'nde önce gelen kazanır (ör. yemin ayetinde 'akıl' geçse de yemin grubunda kalır).
# Gruplar ayrı başlık/tablo slaytı almaz; yalnız kartların sırasını belirler.

AYET_GRUPLARI = ("tefekkür", "akıl", "nazar", "kasem")  # sunum sırası
GRUP_ONCELIGI = ("kasem", "tefekkür", "akıl", "nazar")


def ayet_grubu(kart: Kart) -> str | None:
    if ortak.derleme_mi(kart.veri):
        return "derleme"   # derleme kartları (K-047) yemin grubundan sonra
    konu = kart.veri.get("konu") or []
    return next((g for g in GRUP_ONCELIGI if g in konu), None)


def ayet_bolumu(kartlar: list[Kart], ctx) -> list[str]:
    gruplar: dict[str | None, list[Kart]] = {g: [] for g in (*AYET_GRUPLARI, "derleme", None)}
    for k in kartlar:
        gruplar[ayet_grubu(k)].append(k)
    s = []
    for etiket in (*AYET_GRUPLARI, "derleme", None):
        sira = ((lambda k: tr_anahtar(k.ad)) if etiket == "derleme"
                else (lambda k: (k.veri["sure"]["numara"], k.veri["ayetler"]["baslangic"])))
        for k in sorted(gruplar[etiket], key=sira):
            s += slayt_ayet(k, ctx) + [""]
    return s


def ozet_slaytlari(kartlar: list[Kart], mana: bool) -> list[str]:
    # 'menu-disi': slayt sunumda kalır ama slayt menüsünde gösterilmez (bkz. sablonlar/menu.html).
    s = ["## Bu sunum hakkında {.menu-disi}", "", "| Tür | Kart | Taslak | İncelemede | Onaylı |", "|---|---|---|---|---|"]
    for t in TUR_SIRASI:
        grup = [k for k in kartlar if k.tur == t]
        if grup:
            s.append(f"| {TUR_BASLIK[t]} | {len(grup)} | "
                     + " | ".join(str(sum(1 for k in grup if k.durum == d)) for d in ortak.DURUM_SIRASI) + " |")
    s += ["", "## Renklerin anlamı {.menu-disi}", "",
          "::: {.bant .bilim}", "**Mavi:** bilim — kullanım alanları ve geçerlilik sınırları", ":::",
          "::: {.bant .hakikat}", "**Yeşil:** hakikat ve tefekkür — mana katmanı"
          + ("" if mana else " (bu sunumda tefekkür notları kapalı)"), ":::",
          "",
          "::: {.kunye}", "Bağlantılarda “ekip yorumu” etiketi, ilişkinin kaynak metinde değil ekibin okumasında olduğunu belirtir.", ":::", ""]
    # Sayfa herkese açık yayınlandığı için kaynaklar görünür biçimde anılır (K-020).
    s += ["## Kaynaklar {.menu-disi}", "",
          "- **Kur'an'ın Arapça metni:** quran.ai (Uthmani, Hafs rivayeti)",
          "- **Risale-i Nur metinleri:** e-Risale",
          "- **Meal:** Diyanet İşleri Başkanlığı, Kur'an-ı Kerim Meâli (quran.ai, tr-diyanet); renkli ifadeler "
          "yemin edilen veya bakılması istenen şeyleri, Arapça karşılıklarıyla aynı renkte gösterir",
          "- **Durum:** Kartlar taslaktır; hakem incelemesinden geçmemiştir.", ""]
    return s


def baglanti_tablosu(baglantilar, kimlikler, onay) -> list[str]:
    if not baglantilar:
        return []
    # Ayrı bir bölüm (#): menüde son kart bölümünün altına karışmasın.
    s = ["# Bağlantılar", "", "| Kaynak | Tür | Hedef | Kuran | Güven | Hakem |", "|---|---|---|---|---|---|"]
    for b in baglantilar:
        v = b.veri
        k, h = kimlikler.get(v["kaynak"]), kimlikler.get(v["hedef"])
        if not (k and h):
            continue
        s.append(f"| {md(k.ad)} | {e(v['tur'])} | {md(h.ad)} | {e(v['kuran'])} | {e(v['guven'])} | "
                 f"{'onaylı' if onay.get(b.konum) else 'bekliyor'} |")
    return s + [""]


def main() -> int:
    ortak.utf8_cikti()
    ap = argparse.ArgumentParser(description="Kartlardan Quarto slayt dosyası üretir.")
    ap.add_argument("--cikti", default=str(ortak.KOK / "ciktilar" / "slaytlar.qmd"))
    ap.add_argument("--baslik", default="Sanattaki İntizam")
    ap.add_argument("--alt-baslik", default="Ayetler, hadisler ve bilimsel yasalar")
    ap.add_argument("--turler", default=",".join(TUR_SIRASI), help="Virgülle: yasa,ayet,hadis")
    ap.add_argument("--en-az-durum", default="taslak", choices=list(ortak.DURUM_SIRASI))
    ap.add_argument("--mana", action="store_true", help="Tefekkür notlarını göster")
    ap.add_argument("--zorla", action="store_true", help="Doğrulama hatası olsa da üret")
    args = ap.parse_args()

    rapor = dogrula()
    if rapor.hatalar and not args.zorla:
        raporu_yazdir(rapor)
        print("\nSlayt üretilmedi: önce hataları düzeltin (veya --zorla).")
        return 1

    turler = [t.strip() for t in args.turler.split(",") if t.strip()]
    bilinmeyen = [t for t in turler if t not in URETICI]
    if bilinmeyen:
        print(f"Bilinmeyen tür(ler): {', '.join(bilinmeyen)}")
        return 2
    esik = ortak.DURUM_SIRASI[args.en_az_durum]
    kimlikler = {k.id: k for k in rapor.kartlar if k.id}
    secilen = [k for k in rapor.kartlar if k.tur in turler and ortak.DURUM_SIRASI.get(k.durum, 0) >= esik]
    secilen_idler = {k.id for k in secilen}
    baglantilar = [b for b in rapor.baglantilar
                   if b.veri.get("kaynak") in secilen_idler and b.veri.get("hedef") in secilen_idler]

    ctx = {"mana": args.mana, "baglantilar": baglantilar, "kimlikler": kimlikler,
           "onay": rapor.baglanti_onay, "kuran": rapor.kuran if "ayet" in turler else None,
           "meal": rapor.meal, "olgular": rapor.olgular}

    satirlar = [
        "---",
        f'title: "{args.baslik}"',
        f'subtitle: "{args.alt_baslik}"',
        f'date: "{dt.date.today().isoformat()}"',
        "lang: tr",
        "format:",
        "  revealjs:",
        "    css: stil.css",
        "    include-after-body:",
        "      - menu.html",
        "      - sigdir.html",
        "      - ana-sayfa.html",
        "    menu:",
        "      sticky: true",
        "    slide-number: true",
        "    width: 1280",
        "    height: 720",
        "  pptx: default",
        "---",
        "",
    ]
    satirlar += ozet_slaytlari(secilen, args.mana)
    for t in TUR_SIRASI:
        grup = [k for k in secilen if k.tur == t]
        if not grup:
            continue
        satirlar += [f"# {TUR_BASLIK[t]} {{.bolum-bos}}", ""]  # ad yalnız menüde; slayt boş görünür
        if t == "ayet":  # gruplara ayrılır, her grupta mushaf sırası
            satirlar += ayet_bolumu(grup, ctx)
            continue
        for kart in sorted(grup, key=lambda k: tr_anahtar(k.ad)):
            satirlar += URETICI[t](kart, ctx) + [""]
    satirlar += baglanti_tablosu(baglantilar, kimlikler, rapor.baglanti_onay)

    cikti = Path(args.cikti)
    cikti.parent.mkdir(parents=True, exist_ok=True)
    cikti.write_text("\n".join(satirlar), encoding="utf-8")
    for ad in ("stil.css", "menu.html", "sigdir.html", "ana-sayfa.html"):
        shutil.copyfile(ortak.KOK / "sablonlar" / ad, cikti.parent / ad)

    print(f"✓ {len(secilen)} kart, {len(baglantilar)} bağlantı → {ortak.goreli(cikti)}")
    if rapor.uyarilar:
        print(f"  ({len(rapor.uyarilar)} uyarı var; ayrıntı için: python araclar/dogrula.py)")
    print(f"  Sonraki adım: quarto render {ortak.goreli(cikti)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
