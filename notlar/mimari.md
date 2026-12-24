# Veri mimarisi

Kayıtlar: K-021 (mimari), K-022 (korpuslar), K-023 (kavram ve keşif katmanı), K-024 (hadis: sunnah.com),
K-025 (meal: Diyanet), K-026 (`anlatir` bağlantısı; K-047'den beri ayet → hadis) · 2026-12-06/07 · danışman (Claude ile)

Bu not projenin verisinin nasıl düzenlendiğini anlatır: ne nerede durur, neyin kaynağı neresidir,
yeni ilişkiler nasıl önerilir ve nasıl doğrulanır. Kartlar binlere, bağlantılar on binlere çıktığında
da aynı düzen geçerli kalacak biçimde kuruldu.

## İlkeler

1. **Her bilginin nereden geldiği bellidir.** Kur'an metni, kelime ve kök bilgisi, Risale alıntısı,
   tefsir notu, bilimsel değer ve bağlantı: hepsi kaynağıyla, sürümüyle ve kimin kurduğuyla durur.
2. **Doğruluğun tek kaynağı git'tir.** İnsanın yazdığı her şey (kart, kavram, bağlantı, inceleme
   kararı) YAML dosyasıdır ve birleştirme isteğiyle (PR) gözden geçirilerek girer. Veritabanı bu
   dosyalardan ve korpuslardan **derlenir**; elle değiştirilmez.
3. **Dış korpuslar okunur, değiştirilmez.** Resmi açık kaynaklardan sürümü ve sha256 özetiyle indirilir;
   lisansı kayıtta yazılıdır.
4. **Makine önerir, insan karar verir.** Keşif yöntemlerinin önerdiği her ilişki bir *aday*dır;
   incelenmeden bağlantı olmaz. Her yöntemin isabeti ölçülür.

## Katmanlar

```
  ┌──────────────── Sunum ────────────────┐   site (site_uret.py): manevi, maddi/ (canlı görsel),
  │  manevi · maddi/ · harita · adaylar   │   ilişki haritası, adaylar; slaytlar yalnız yerelde
  └───────────────────▲───────────────────┘
                      │ okur
  ┌──────────────── Keşif ────────────────┐   araclar/kesif.py: ortak kavram, metin benzerliği,
  │  aday (öneri) → inceleme → bağlantı   │   (sonra) anlamsal benzerlik, kök ortaklığı...
  └───────────────────▲───────────────────┘   kararlar: adaylar/kararlar.yaml
                      │
  ┌──────────── Bilgi çizgesi ────────────┐   düğüm: kart (yasa, ayet, hadis), çizge ve
  │  düğüm · kenar · kavram · ayet bağı   │   kavram; kenar: türü belli bağlantı
  └───────────────────▲───────────────────┘   kartlar/, cizgeler/, kavramlar/, baglantilar/
                      │
  ┌──────────────── Kaynak ───────────────┐   Kur'an: Tanzil (tam metin), quran.ai önbelleği, QAC
  │  korpuslar: sürümlü, lisanslı, özetli │   Meal: Diyanet (quran.ai seçkisi + Tanzil tam metin)
  └───────────────────────────────────────┘   Hadis: sunnah.com · kayıt: kaynaklar/korpuslar.yaml
```

Hepsi tek bir SQLite dosyasında birleşir: `ciktilar/nizam.db` (`python araclar/vt_derle.py`).
Sunum katmanı veritabanından okur: `python araclar/site_uret.py` ana sayfayı, kataloğu, ilişki
haritasını, keşif adaylarını ve veritabanı sayfasını üretir (K-028). GitHub her birleştirmede
hepsini derleyip https://meaningshare.github.io/sanattaki-intizam/ adresinde yayınlar.

## Kimlikler

Her şeyin değişmeyen bir kimliği vardır; bağlantılar ve kararlar bu kimliklere bağlanır.

| Ne | Kimlik | Örnek |
|---|---|---|
| Kart | `tur.ad` | `yasa.larmor`, `ayet.mulk.3-4` |
| Kavram | `kavram.<kimlik>` (sözlükte `<kimlik>`) | `kavram.rezonans` |
| Ayet | sure:ayet | `67:3` |
| Kelime parçası (QAC) | sure:ayet:kelime:parça | `67:3:5:1` |
| Risale cümlesi | e-Risale cümle kimliği (`metin_id`, K-016) | `sozler/29/.../c011` |
| Çizge | `cizge.<eser>.<no>`; düğüm çizge içinde tekil (K-072) | `cizge.sozler.10`, düğüm `h9-o1` |
| Keşif adayı | `yontem:kart1~kart2` (alfabetik) | `ortak_kavram:yasa.larmor~yasa.manyetik-rezonans` |
| Hadis | sunnah.com kimliği `koleksiyon:numara` (K-024; tema kartında misâl yerinde, K-062) | `bukhari:3583` → https://sunnah.com/bukhari:3583 |
| Bilimsel kavram, yasa (isteğe bağlı) | Wikidata QID | kavramın `wikidata` alanı |

## Dosyalar (insanın yazdığı)

| Yer | İçerik | Kim |
|---|---|---|
| `kartlar/<tur>/` | Kartlar, her biri ayrı YAML | yasa: öğrenci; diğerleri: danışman |
| `cizgeler/<eser>/<no>.yaml` | Çizgeler (K-072): bölümün mana, temsil ve olguları; düğüm ağacı, her düğümde cümle kimlikleri (K-073, K-074) | danışman |
| `kavramlar/*.yaml` | Kavram sözlüğü (ad, tanım, üst kavram, etiket eşlemesi) | ikisi |
| `baglantilar/*.yaml` | İncelenmiş bağlantılar (tür, kim kurdu, dayanak, güven, hakem onayı) | K-011'deki gibi |
| `adaylar/kararlar.yaml` | Reddedilen ve ertelenen keşif adayları | inceleyen |
| `kaynaklar/korpuslar.yaml` | Dış korpusların kaydı (adres, lisans, sha256) | şema gibi, konuşarak |
| `kaynaklar/kuran-metni.yaml` | Slaytlardaki Arapça metin (quran.ai önbelleği, K-017) | Claude oturumu |
| `kaynaklar/meal-diyanet.yaml` | Kart ayetlerinin Diyanet meali (quran.ai, `tr-diyanet`; K-025) | Claude oturumu |
| `kaynaklar/hadis-metni.yaml` | Kartların andığı hadisler (sunnah.com API; K-024) | `araclar/hadis_al.py` |

## Veritabanı (derlenen)

Şema: `araclar/vt_sema.sql`. Başlıca tablolar:

| Tablo / görünüm | Ne tutar |
|---|---|
| `korpus` | Okunan korpuslar: sürüm, sha256, lisans, atıf, kaynağın kendi lisans notu |
| `ayet`, `ayet_ara` | Kur'an metni (her korpus ayrı satır, metin değiştirilmeden) ve harf iskeleti üzerinde tam metin arama |
| `meal`, `meal_ara` | Mealler (her korpus ayrı satır) ve Türkçe tam metin arama |
| `hadis`, `hadis_ara`, `dugum_hadis` | Hadisler (sunnah.com; metin, bab, dereceler) ve kartların andığı hadisler |
| `kelime_parcasi` | Kelime, kök, lemma (Quranic Arabic Corpus; dosya konduysa) |
| `capraz_denetim` | Aynı ayetin iki kaynakta karşılaştırması: Kur'an metni (quran.ai ↔ Tanzil, harf iskeleti) ve Diyanet meali (quran.ai ↔ Tanzil) |
| `dugum`, `dugum_ara` | Kartlar, kavramlar, olgular ve isimler (tamamı JSON olarak) ve içeriklerinde tam metin arama |
| `dugum_kavram` | Kartın kavram bağı ve nereden geldiği (`kart` veya `eslesme:yasa.kalip` gibi) |
| `dugum_olgu` | Kartın vurguladığı maddi olgular (K-049): kart, `olgu.<kimlik>` düğümü, veçhe, cümle kimliği, metnin vurguladığı özellik ve rol (dayanak, ornek; K-051) |
| `esma_atif` | Temel katman (K-053): `esma.<kimlik>`, olgu, onu anan kart, olgunun geçtiği yer (`yer_metin_id`), veçhe, metindeki ifade, kaynak (Risale cümlesi ya da ayet kelimeleri) |
| `esma_fen` | Risale'nin bir fenni bir isme dayandırdığı ya da fennin bir ismi tanıttırdığı yerler (K-053, K-061): isim, fen, ifade, cümle kimliği |
| `fen_alan` | Fen ile bilim alanı (K-061; ekip okuması): fen adı, alan |
| `esma_cevsen` | Cevşenü'l-Kebîr (K-054): ismin Cevşen'deki yeri (olgu boş) ve Cevşen'in bir olguyu andığı ifade; isim, olgu, bab, cümle kimliği, Arapça ifade |
| `cizge`, `cizge_dugum` | Çizgeler (K-072): çizge başına bir satır (bölüm, ad, durum, sorumlu, tamamı JSON) ve düğüm başına bir satır (üst, sıra, tür, etiket, özellik, cümle kimlikleri) |
| `cizge_olgu`, `cizge_esma`, `cizge_maksad` | Çizgenin bağları (K-073): olgu düğümünün sözlükteki olgusu ve özelliği; düğümde, okunuşta ya da nazarda anılan isim (metindeki adıyla); çizgenin maksadı (birebir ifade, cümle kimliği, gösterildiği düğüm). `iliski` görünümünde de |
| `maksad_ust` | Maksad sözlüğünün ikinci katı: düğüm ve bağlı olduğu maksat (K-067, K-068) |
| `dugum_ayet` | Kartın andığı ayetler (ayet kartının kapsadığı, hadis kartlarının atıfları) |
| `kenar`, `baglanti_turu` | İncelenmiş bağlantılar ve türleri |
| `aday`, `yontem_basarisi` | Keşif adayları ve yöntem başına isabet |
| `iliski` | Bağlantılar, kavram bağları ve bekleyen adaylar tek görünümde |

Örnek sorgu: "lâ uksimu" yeminlerini bulmak için 75:1'in ikinci kelimesinin harf iskeleti
`ayet_ara` tablosunda aranır; sonuç, `notlar/ayet-derlemesi.md`'deki 8 adayın aynısıdır
(56:75, 69:38, 70:40, 75:1, 75:2, 81:15, 84:16, 90:1).

Veritabanına bakmak için: Windows'ta **DB Browser for SQLite**, ya da `pip install datasette` ve
`datasette ciktilar/nizam.db` (tarayıcıda tablolar, süzme, SQL).

## Korpuslar ve lisanslar (K-022)

| Korpus | Edinim | Lisans | Yayın | Kullanım |
|---|---|---|---|---|
| Tanzil, Osmanlı imlası (`tanzil-uthmani`) | otomatik | CC BY 3.0, yalnız birebir | evet | Tam metin: arama, keşif, önbelleğin çapraz denetimi |
| quran.ai önbelleği (`quran-ai-onbellek`) | depoda | quran.ai / quran.com | evet | Slaytlardaki Arapça metin (K-017) |
| Diyanet meali, kart ayetleri (`quran-ai-diyanet`) | depoda | Diyanet; quran.ai üzerinden, seçki | evet | Projenin Türkçe meali (K-025) |
| Diyanet meali, tam metin (`tanzil-tr-diyanet`) | otomatik | Tanzil çevirileri: ticari olmayan kullanım | hayır | Türkçe tam metin arama ve keşif; seçkiyle karşılaştırma |
| sunnah.com koleksiyonları (`sunnah-com`) | api (anahtarla) | toplu yayım yasak; tek tek alıntı serbest | hayır | Dokuz koleksiyonun tamamı, yerelde ve sunucuda (K-024) |
| sunnah.com seçkisi (`sunnah-com-secki`) | depoda | tek tek hadis, kaynağıyla | evet | Kartların andığı hadisler |
| Quranic Arabic Corpus 0.4 (`qac-morfoloji`) | elle (e-posta formu) | GNU GPL, birebir, atıflı | hayır | Kelime, kök, lemma; yemin ve davet kalıplarının biçimbilimsel denetimi |

- **Tanzil ve quran.ai birlikte:** slaytlar quran.ai metnini göstermeye devam eder (K-017). Tanzil'in
  tam metni veritabanına girer ve önbellekteki her ayet onunla harf iskeletinde karşılaştırılır.
  İki bağımsız kaynağın aynı iskeleti vermesi, Claude'un önbelleğe aktarırken hata yapmadığını
  gösterir. Tanzil metninin bir aynasıyla yapılan ilk denemede 115 ayetin 115'i aynı çıktı; resmi
  indirmeyle GitHub'daki ilk derlemede tekrarlanacak. (Tanzil 1. ayetlerin başına besmele ekler;
  karşılaştırmada atlanır, metne dokunulmaz.)
- **Risale-i Nur metni korpus olarak alınmaz.** Toplu ve açık lisanslı bir kaynak yok; Risale
  bilgisi çizgelerde ekip sözüyle kısa öz, kartlarda kısa alıntı olarak, cümle kimliğiyle (`metin_id`) durur;
  eklentiyle doğrulanır (K-014, K-072).
- **Eklentiler (quran.ai, Risale-i Nur) araştırma ve doğrulama aracıdır.** Yalnız Claude oturumunda
  çalışırlar; GitHub'daki otomatik derleme onları çağıramaz. Bu yüzden derlemenin okuduğu her şey ya
  depodadır ya da korpus kaydındaki açık bir kaynaktan iner.

## Keşif döngüsü (K-023)

```
 kartlar + kavramlar + korpuslar
            │  araclar/kesif.py (her derlemede)
            ▼
    aday  ──(insan inceler)──►  kabul  → baglantilar/*.yaml  (aday: {kimlik, yontem, skor})
            │                   ret / erteleme → adaylar/kararlar.yaml
            ▼
   yontem_basarisi: isabet = kabul / (kabul + ret)
```

- Yalnız aralarında tanımlı bir bağlantı türü olan kart çiftleri önerilir; dışlanan türler (K-003)
  hiçbir zaman önerilmez. Adayın türü çoğunlukla boştur: türü, yönü ve dayanağı inceleyen seçer.
  Kendi kurduğumuz her bağlantı gibi, adaydan doğan bağlantı da `kuran: ekip_yorumu` olur
  (metin kendisi kuruyorsa `kaynak_metin`, okunarak doğrulandıktan sonra).
- Her aday kanıtını taşır (ortak kavramlar, ortak terimler); inceleme sayfası: `ciktilar/adaylar.html`.
- Kanıt türü önerilecek türü sınırlar (K-037): ortak kavram ya da benzer kelimeler ancak bir ekip
  yorumuna dayanak olabilir; bu yöntemler yalnız metinle ya da tefsirle kurulabilen türleri (`anlatir`)
  önermez. Bunlar kendi kanıtına dayanan yöntemlerle gelir
  (`ortak_ayet`, ileride `risale_atfi`).
- Yöntemlerin bilinen bağlantıları yeniden bulması da ölçülür (`zaten_bagli`): bir yöntemin işe
  yarayıp yaramadığının ilk göstergesi.

| Yöntem | Ne yapar | Durum |
|---|---|---|
| `ortak_kavram` | Aynı kavrama bağlı kartlar; nadir kavram ağır basar. İki yasa aynı kalıbı paylaşıyorsa `ayni_kalip` önerir | çalışıyor |
| `ortak_ayet` | Aynı ayetleri anan kartlar; ayet kartı ile hadis kartının Kur'an atfı örtüşüyorsa `anlatir` önerir | çalışıyor |
| `metin_benzerligi` | Türkçe kart metinlerinde TF-IDF benzerliği (kaba gövdeleme) | çalışıyor; alan içinde işe yarıyor |
| `anlamsal` | Çok dilli gömme modeliyle anlam benzerliği (Türkçe, Arapça, İngilizce) | sunucuda (Ollama), sırada |
| `kok_ortakligi` | Ortak Arapça kök ve lemma (QAC) | QAC dosyası konunca |
| `risale_atfi` | Risale'nin bir ayeti açıkladığı yerler (eklentinin `find_ayah` aracıyla toplanıp depoya yazılır) | sırada |

İlk sonuç (36 kart): `ortak_kavram`, Larmor ile manyetik rezonansı `ayni_kalip` adayı olarak buldu
(ikisi de rezonans kalıbında). `metin_benzerligi` yasalar arasında 7 aday buldu ve mevcut iki
`turetilir` bağlantısını kendiliğinden yeniden buldu. Alanlar arasında (ayet ↔ yasa) kelime
benzerliği eşiğin çok altında kaldı (en yüksek 0,06): iki alanın dili farklı. Alanlar arası keşif
için kavram katmanı ve anlamsal yöntem gerekiyor; kelime benzerliği tek başına yetmez.

## İş akışı

```bash
python araclar/korpus_indir.py      # korpusları indir/doğrula (bir kez; sonra kayıt değişince)
python araclar/dogrula.py           # her değişiklikten sonra
python araclar/vt_derle.py          # ciktilar/nizam.db + ciktilar/adaylar.html
python -m unittest discover -s testler
```

GitHub her birleştirme isteğinde bunların hepsini çalıştırır; `main`'e birleştirince veritabanı
ve aday sayfası slaytlarla birlikte yayınlanır.

## Yol haritası

1. **Kavram etiketleme:** kartlara `kavramlar` alanı ve alanlar arası kavramlar (ör. bir kalıp
   kavramının ayet karşılıkları). Ekip yorumu olduğu için inceleme sürecinden geçer.
2. **Hadis kartları:** korpus ve atıf altyapısı kuruldu (K-024); seçilmiş hadislerin Türkçe çevirisi,
   şerh notları ve başka kartlarla bağlantısı için ayrı bir `hadis` kart türü (şema kararı gerekiyor).
3. **Sunum veritabanından okusun:** site (K-028) okuyor; slaytlar da `nizam.db`'den okumalı.
4. **Anlamsal yöntem:** sunucuda çok dilli gömme modeli; adaylar sunucuda üretilip depoya bir
   dosya olarak işlenir (yöntem ve model sürümüyle).
5. **Hakem uyumu:** bağlantılara iki hakemin bağımsız kararları; Cohen's kappa veritabanında
   bir görünüm olarak.
6. **Ölçek:** tek kişilik yazma yükü artarsa PostgreSQL ve bir web arayüzü. Şema buna göre
   kuruldu (kimlikler kararlı, tablolar ilişkisel); YAML + git akışı değişmeden kalabilir.

## Kararlar ve açık sorular

Kararlaştırıldı (2026-12-07): hadis kaynağı sunnah.com (K-024), Türkçe meal Diyanet (K-025),
ayet → hadis bağlantı türü `anlatir` (K-026; hedefi K-047'den beri hadis kartı).

Açık:

- **sunnah.com API anahtarı:** github.com/sunnah-com/api üzerinden "Request for API access" ile
  istenir. Gelince `SUNNAH_API_KEY` ortam değişkenine konur (depoya değil); `hadis_al.py` ve
  `korpus_indir.py` onu kullanır.
- **Mealin tamamının yayımı:** Tanzil çevirisi yayımlanmıyor; yayım gerekirse Diyanet'ten veya
  Tanzil'den izin.
