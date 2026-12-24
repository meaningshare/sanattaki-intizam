# Ayet derlemesi: düşünme, akletme, bakma davetleri ve yeminler

Kayıt: K-012 · 2026-12-04 · danışman (Claude ile)

> **Bırakıldı (K-069, 2026-12-10).** Kalıp taraması bırakıldı: ayet ve hadis kartları artık Risale merkezlidir;
> kart yalnız Risale-i Nur'un kendisinin açıkladığı ayet için açılır. Bu taramadan kalan kartlardan Risale'nin
> anmadığı dokuzu (Âdiyât 1-6, Beled 1-4, Duhâ 1-3, İnşikâk 16-19, Müddessir 32-35, Secde 27, Târık 1-4 ve 11-14,
> Zâriyât 7-9) çıkarıldı; Risale'nin açıkladığı ayet kartları ve `konu` etiketleri kalır. Aşağıdaki not tarihî
> kayıttır.

Bu not, "Kur'anî hakikatler" bölümündeki 66 ayet kartının nasıl toplandığını anlatır: hangi kalıplar
arandı, hangi ayetler alındı, hangileri neden dışarıda kaldı, sırada ne var.

## Yöntem

1. **Tarama.** Ayet taraması Claude oturumunda quran.ai'ın araçlarıyla yapılır:
   - `fetch_word_concordance`: bir kelimenin, kökün veya lemmanın Kur'an'daki bütün geçişleri
     (ör. tefekkür için f-k-r, akıl için a-k-l, nazar için n-z-r, basar için b-s-r, "lâ uksimu" için
     k-s-m kökü);
   - `search_quran`: anlamsal arama; kalıbın dışında kalan ama aynı daveti taşıyan ayetleri yakalamaya
     yardım eder.

   Bulunan geçişler aşağıdaki kalıp ve kurallarla süzülür. Karta giren ayetin Arapça metni `fetch_quran`
   ile alınıp `kaynaklar/kuran-metni.yaml` önbelleğine olduğu gibi aktarılır (K-017).
2. **İlk derleme (K-012, 2026-12-04).** Tablodaki aday sayıları ilk derlemenindir: Kur'an'ın tam metni
   harekesiz hâle getirildi (harekeler ve Kur'an işaretleri silindi; hemzeli, medli ve vasla elif düz
   elife, elif-i maksure ya harfine çevrildi) ve kalıplar düzenli ifadeyle arandı. Aynı kalıplar ve
   kurallar quran.ai taramasında da geçerlidir.
3. Sure başındaki besmele ayetin metnine dahil edilmez; slaytta da gösterilmez.
4. Liste bir **aday** listesidir. Konuşanın kim olduğu ve "ve"nin gerçekten yemin vav'ı olup olmadığı
   elle karara bağlandı. Pasajlar (ör. Şems 1-10) bağlam bütünlüğüne göre kuruldu.

| Kalıp | Ne arar | Aday |
|---|---|---:|
| `tefekkur` | efelâ / e-fe-lem / e-ve-lem + tefekkür fiili | 3 |
| `akil` | aynı soru + akıl fiili (ta'kılûn) | 15 |
| `nazar` | aynı soru + nazar fiili (yenzurûn) | 3 |
| `basar` | aynı soru + basar fiili (tubsirûn) | 4 |
| `la_uksimu` | "lâ uksimu" | 8 |
| `tallahi` | "tallâhi" | 9 |
| `lamruk` | "le'amruke" | 1 |
| `rab` | "fe lâ ve rabbike", "fe ve rabbike", "fe ve rabbi", "belâ ve rabbî", "bel ve rabbî", "î ve rabbî" | 7 |
| `vav_kasem` | ayet başında "ve" + mecrur isim (aşağıdaki kurallarla) | 54 |
| **Toplam** | | **104** |

**Kalıp ayrıntıları.**

- Soru kalıpları (`tefekkur`, `akil`, `nazar`, `basar`): soru hemzesi + "fe" veya "ve" + "lâ" veya
  "lem" (efelâ, e-fe-lem, e-ve-lâ, e-ve-lem). Edat ile fiil arasında en çok bir kelime olabilir. Fiil
  ikinci (te-) veya üçüncü (ye-) şahıs olabilir. Tefekkür ve nazar fiillerinde "-ûn" yanında "lem"den
  sonraki "-û" biçimi de aranır (ör. e-ve-lem yenzurû).
- `la_uksimu`: önünde "fe" veya "ve" de olabilir (fe-lâ uksimu). `tallahi`: önünde "ve" de olabilir.

**Vav-ı kasem kuralları.** Ayet başındaki "ve" çoğu zaman bağlaçtır. Aday sayılması için ayet,
kesik harf (ör. Kâf, Sâd, Nûn), "kellâ" ve ayet başındaki durak işaretleri atlandıktan sonra
"ve" + mecrur isimle başlamalı: kelimenin son harekesi kesre veya kesreteyndir ya da kelime elif-i
maksure ile biter (ör. ve'd-duhâ). Kesik harf, harekesiz hâli bir ile beş harf arasında olan, medd
işareti taşıyan ve "ve" ile başlamayan ilk kelimedir. Ayrıca şu koşullardan biri sağlanmalı:

- (a) ayet numarası en çok 2 (sure başı yemini),
- (b) önceki iki ayetten biri yemin ("lâ uksimu" ya da vav-ı kasem adayı),
- (c) ayet "kellâ" ile başlıyor,
- (d) en çok beş kelimelik kısa bir "ve'l-..." ayeti ve ardından başka bir yemin ("ve" + mecrur isimle
  başlayan ayet) ya da yemin cevabı (inne, inneke, innehû, innemâ, innekum veya "le-", "lekad" ile
  başlayan ayet) geliyor.

"ve" ile başlayan şu edat ve zamirler dışlandı: ve mâ, ve men, ve lâ, ve izâ, ve in/en/inne, ve lekad,
ve fî, ve alâ, ve ilâ, ve hattâ, ve ledâ, ve hâzâ ve "ve'llezî", "ve'lletî" gibi ilgi zamirleri (Şuarâ
81-82 ve A'lâ 3-4 bu yüzden yanlış aday olmaktan çıktı).

## Alma ve dışlama kuralı

- **Alındı:** Allah'ın yemin ettiği ayetler ve Peygamber'e "de ki: ... Rabbime andolsun" diye
  emredilen yeminler (Yûnus 53, Sebe 3, Teğâbün 7). Düşünme, akletme ve bakma sorularında soruyu
  soran Allah veya vahyi tebliğ eden peygamberdir.
- **Dışlandı (9 aday):**
  - Kıssalarda aktarılan kişilerin kendi yeminleri ("tallâhi"):
    - Yûsuf 73, 85, 91, 95: Hz. Yûsuf'un kardeşleri ve ailesi,
    - Şuarâ 97: cehennem ehli,
    - Sâffât 56: cennet ehli,
    - Enbiyâ 57: Hz. İbrahim'in putlara karşı yemini. Konuşan bir peygamber olsa da yemin vahiyle
      emredilmiş değil, kıssada aktarılmış. Sınır vakaydı; danışman dışarıda kalmasına karar verdi.
  - Zuhruf 51 "efelâ tubsirûn": soruyu Firavun soruyor.
  - Zilzâl 2: kural (a) yüzünden yanlış aday. "ve" burada bağlaç, yemin yok.
- Kalan 95 aday bir karta girdi.

## Kartlar ve gruplar

| Grup (konu etiketi) | Slayt başlığı | Kart |
|---|---|---:|
| `tefekkür` | Hiç düşünmez misiniz? | 3 |
| `akıl` | Hiç akletmez misiniz? | 15 |
| `nazar` | Hiç bakmaz mısınız? | 7 (Mülk 3-4 dahil) |
| `kasem` | Üzerine yemin edilenler | 41 |

- Grup, kartın `konu` listesindeki etiketten belirlenir. Birden çok etiket varsa öncelik
  kasem > tefekkür > akıl > nazar sırasıyla verilir. Bölüm içinde gruplar sunum sırasıyla, kartlar
  mushaf sırasıyla dizilir; gruplar ayrı tablo slaytı almaz.
- Yemin kartlarında ek `konu` etiketleri, yemin edilen şeyin kategorisidir:
  - gök ve gök cisimleri, zaman, yer ve mekân, bitki ve canlılar, insan ve nefs,
  - kitap ve yazı, melekler ve rüzgârlar, ahiret, görünen ve görünmeyen âlem, Rab.
- Yemin kartlarında `anahtar_kelimeler` yalnız **yemin edilen şeyleri** içerir; yeminin cevabı
  `oz` ve `meal` alanlarındadır.
- "e-ve-lem / e-fe-lem" soruları `yapi: efela_daveti` altında toplandı ve kartta doğrulama notuyla
  işaretlendi.

K-050 ile maddi olgusu olmayan yemin kartları silindi (Kalem 1-2, Mürselât 1-7, Nâziât 1-5, Sâffât 1-4); yukarıdaki sayılar taramanın aday sayılarıdır, kart sayıları Durum sayfasındadır.

Bütün kartlar `taslak` durumunda:

- Meal Diyanet İşleri Başkanlığı'nınkidir (`tr-diyanet`, K-025, K-027); vurgular Diyanet mealine göre ve Arapça karşılıklarıyla.
- Üç tefsir notu yeri (Taberî, Râzî, Elmalılı) boş (`not: null`).
- "Lâ uksimu" kartlarında "lâ"nın te'kid mi, red mi olduğu tefsirden kontrol edilecek.

## Kapsam dışı (henüz toplanmadı)

- **Örtük yeminler:** "ve le-kad", "le-..." ile gelen lâm-ı kasem (yemin edatı açıkça yok).
- **Aynı ailenin başka kalıpları:**
  - "efelâ tezekkerûn" (tezekkür),
  - "efelâ yetedebberûn" (tedebbür),
  - "e lem yerav / e lem tera" (hiç görmediler mi),
  - "seyrû fi'l-ard",
  - "li kavmin ya'kılûn / yetefekkerûn" (düşünen bir kavim için ayetler).

  Bunlar aynı taramaya (quran.ai araçlarıyla) ayrı kalıplar olarak eklenebilir.
- **Biçimbilimsel doğrulama:** Quranic Arabic Corpus'un etiketleriyle (vav-ı kasem, fiil kökü)
  denetim. Taramanın kaçırdığı ve yanlış yakaladığı ayetleri ölçmek için öğrencinin bağımsız teknik
  görevi olarak duruyor.
