#!/usr/bin/env python3
"""Yasa kartlarından Quarto (revealjs + pptx) slayt dosyası üretir. Manevi kanat sitede çizgelerle anlatılır (K-073).

Kullanım:
    python araclar/slayt_uret.py                       # bütün kartlar, mana katmanı kapalı
    python araclar/slayt_uret.py --mana                # tefekkür notlarını da göster
    python araclar/slayt_uret.py --en-az-durum incelemede
    quarto render ciktilar/slaytlar.qmd                # HTML (revealjs) ve PowerPoint üretir

Tasarım:
  * Her kart bir slayt. Ayrıntılar (çalışma prensibi, keşif, açık notlar) konuşmacı notunda.
  * Renk bantları katmanları ayırır: mavi bilim, yeşil mana (tefekkür notu).
  * 'Ekip yorumu' olan bağlantılar slaytta açıkça öyle etiketlenir.
"""
from __future__ import annotations

import argparse
import datetime as dt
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
    # bağlantı
    "ayni_kalip": "aynı kalıp", "turetilir": "türetilir",
    "kaynak_metin": "kaynak metin", "ekip_yorumu": "ekip yorumu",
    "yuksek": "yüksek", "orta": "orta", "dusuk": "düşük",
    # durum
    "taslak": "TASLAK", "incelemede": "İNCELEMEDE", "onayli": "ONAYLI",
}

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


def ozet_slaytlari(kartlar: list[Kart], mana: bool) -> list[str]:
    # 'menu-disi': slayt sunumda kalır ama slayt menüsünde gösterilmez (bkz. sablonlar/menu.html).
    durumlar = ", ".join(f"{sum(1 for k in kartlar if k.durum == d)} {d}" for d in ortak.DURUM_SIRASI)
    return ["## Bu sunum hakkında {.menu-disi}", "",
            f"{len(kartlar)} yasa kartı ({durumlar}). Kartlar taslaktır; hakem incelemesinden geçmemiştir.", "",
            "::: {.bant .bilim}", "**Mavi:** bilim — kullanım alanları ve geçerlilik sınırları", ":::",
            "::: {.bant .mana}", "**Yeşil:** tefekkür — mana katmanı"
            + ("" if mana else " (bu sunumda tefekkür notları kapalı)"), ":::", ""]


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
    ap.add_argument("--alt-baslik", default="Bilimsel yasalar")
    ap.add_argument("--en-az-durum", default="taslak", choices=list(ortak.DURUM_SIRASI))
    ap.add_argument("--mana", action="store_true", help="Tefekkür notlarını göster")
    ap.add_argument("--zorla", action="store_true", help="Doğrulama hatası olsa da üret")
    args = ap.parse_args()

    rapor = dogrula()
    if rapor.hatalar and not args.zorla:
        raporu_yazdir(rapor)
        print("\nSlayt üretilmedi: önce hataları düzeltin (veya --zorla).")
        return 1

    esik = ortak.DURUM_SIRASI[args.en_az_durum]
    kimlikler = {k.id: k for k in rapor.kartlar if k.id}
    secilen = [k for k in rapor.kartlar if ortak.DURUM_SIRASI.get(k.durum, 0) >= esik]
    secilen_idler = {k.id for k in secilen}
    baglantilar = [b for b in rapor.baglantilar
                   if b.veri.get("kaynak") in secilen_idler and b.veri.get("hedef") in secilen_idler]

    ctx = {"mana": args.mana, "baglantilar": baglantilar, "kimlikler": kimlikler, "onay": rapor.baglanti_onay}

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
    satirlar += ["# Bilim {.bolum-bos}", ""]  # ad yalnız menüde; slayt boş görünür
    for kart in sorted(secilen, key=lambda k: tr_anahtar(k.ad)):
        satirlar += slayt_yasa(kart, ctx) + [""]
    satirlar += baglanti_tablosu(baglantilar, kimlikler, rapor.baglanti_onay)

    cikti = Path(args.cikti)
    cikti.parent.mkdir(parents=True, exist_ok=True)
    cikti.write_text("\n".join(satirlar), encoding="utf-8")
    for ad in ("stil.css", "menu.html"):
        shutil.copyfile(ortak.KOK / "sablonlar" / ad, cikti.parent / ad)

    print(f"✓ {len(secilen)} kart, {len(baglantilar)} bağlantı → {ortak.goreli(cikti)}")
    if rapor.uyarilar:
        print(f"  ({len(rapor.uyarilar)} uyarı var; ayrıntı için: python araclar/dogrula.py)")
    print(f"  Sonraki adım: quarto render {ortak.goreli(cikti)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
