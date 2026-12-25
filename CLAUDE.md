# CLAUDE.md — Sanattaki İntizam

Bu dosya, bu depoda çalışan Claude oturumları için proje özetidir. Kullanıcıyla **Türkçe** konuş.

## Proje

Bir öğretim üyesi (danışman, Bilgisayar Mühendisliği, İnönü Üniversitesi) ve doktora öğrencisinin ortak çalışması. Amaç, Risale-i Nur'un (Sözler) anlattığı hakikatleri çizgelerle açmak, bilimsel yasaları özlü kartlarda toplamak ve ikisini birleştirmek.

Bu çalışma ileride bir doktora tezine zemin hazırlayacak. En olası tez yönü: bilimsel ve klasik metinlerden, dil modeli destekli ve uzman doğrulamalı, türü belli bağlantılara dayalı bir bilgi çizgesi inşası.

Danışman beyin MRI segmentasyonu ve registrasyonu üzerinde çalıştı; MR verisinin elde edilme süreci daha önce bir derste incelendi. MR fiziğinin temel kavramlarını uzun uzun açıklamaya gerek yok.

## Yapı (danışmanın kararı, K-008, K-076)

Kâinat ve Kur'an aynı Zât'ın eserleridir: kâinat kudretinin, Kur'an kelâmının eseri. Biri diğerini tefsir eder. Bilimsel yasalar "şeriat-ı fıtriye"nin (tekvinî şeriat) maddeleridir.

**Merkez Sözler'in çizgeleridir.** Risale'nin üslûbu, Kur'an ve esmâ ile bilim arasında köprüdür:

```
ayet ve isim (sol)  →  çizge (Risale-i Nur, köprü)  →  olgu  →  yasa (Faz 2)
```

- **Ayet ve isim** ayrı kart, dosya ya da sayfa değildir; çizge düğümünün alanıdır. Yalnız çizgenin hangi ayete ve isme bağlandığı tutulur; bir ayetin ya da ismin altına açıklama, meal, tefsir notu, Cevşen yeri gibi bilgi **yığılmaz**. Ayet ve hadis kartı açılmaz (K-076).
- **Çizge** bölümün öz mana, temsil ve olgularını metnin kendi düzeniyle taşır (K-072).
- **Olgu** çizgenin bilime açılan ucudur (K-049); yasaya bağı, metnin olguda vurguladığı **özellik** taşır (K-051).
- **Maksatlar** (K-067): Kur'an'ın dört asıl maksadı; çizge metnin andığı maksada bağlanır.

| Alan | Doğrulama ölçütü |
|---|---|
| Çizge | Metinsel tespit: her düğümde e-Risale cümle kimliği (K-043, K-072) |
| Ayet, isim | Metnin o düğümde kendisinin andığı; tahmin edilmez |
| Bilimsel yasa | Deney, matematik, orijinal kaynak |

**Çalışma sırası (K-040):** Faz 1 (şimdi): önce manevi kanat tamamlanır, sonra bilim kanadı. Faz 2: olgular yasalara bağlanır. `baglantilar/` dosyaları o güne kadar boştur; bağlantı ekleme ve önerme, gözüne çarpan bağı `notlar/baglanti-onerileri.md`'ye yaz. Kart ve çizge sayısını çoğaltmak amaç değildir.

**Kapsam:** Risale tarafı Sözler'le sınırlıdır; başka kitaba (Mektubat, Lem'alar…) geçilmez, Risale için kart açılmaz (K-073, K-074).

## Çizge (K-072)

Dosya `cizgeler/sozler/<no>.yaml`, şema `sema/cizge.schema.json`, şablon `sablonlar/yeni-cizge.yaml`.

- **Kalıp hazır konmaz:** kolları metin kendisi ilan eder, her kolda metnin akışı izlenir (hakikat → temsil → çözüm → olgu → netice / bize düşen); metinde olmayan halka çizilmez. Hâşiyeler de okunur.
- **İçerik metne bağlı, tertip ekibin:** her düğüm dayandığı cümlelerin kimliğini taşır (`metin_id`; tek, aralık ya da liste; bir cümle iki düğüme bölünmez). Etiket ekip sözüyle kısa özdür, alıntı değildir. Sıralama, gruplama, eşleştirme ve tertip ekibindir, ayrıca işaretlenmez.
- **Düğüm türleri kapalı:** hakikat, temsil, cozum, olgu, ister, eksik, netice, sahit, vazife, soru, not.
- **Sol taraf:** `ayet: ["Rûm 50", "Yâsîn 78-79"]` (okunur ad; sure adının yazımı `ortak.SURELER`, sayı doğrulayıcıda denetlenir) ve `esma: [Kadîr-i Zülcelâl]` (metnin o bağlamda andığı isim, metindeki yazımıyla; metin isim anmıyorsa yazılmaz, tahmin edilmez).
- **Maksat:** çizgenin `maksad` alanı (birebir ifade, cümle kimliği, ifade maksadın anış sözünü içerir) ya da `maksad_notu: maksat bağlamda anılmıyor`. Sözlük kapalı, en fazla iki kat, ikinci kat yalnız danışman kararıyla (namaz, K-068).
- **Olgu:** düğümde `ozellik` (metnin vurguladığı özellik, kısa, ekip sözüyle) ve `olgu` (sözlükteki kimlik; tek ya da liste). Altında düğüm olan olgu listeye toplanmaz, dalıyla çizilir.
- **`duzen`** yalnız gösterimi seçer: `sutunlar`, `secmeli`, `akis`, `karsilastirma` (iki nazar yan yana, ikiden çoğu tablo, satır sütununun adı `kisa`), `ic`.
- **Çalışma düzeni:** bölümü baştan sona oku; çizgeyi ya da içerik değişikliğini önce sohbette danışmana göster, onaydan sonra dosyaya yaz; kimlikleri eklentiyle denetle (`cite`).

**Esmâ listesi (`esmalar/esmalar.yaml`)** yalnız isim listesidir: `{id, ad, yazimlar}`. Çizgedeki yazımı isimlere çözer: "Sâni'-i Hakîm" → Sâni', Hakîm; Zülcelâl → Celîl, Zülcemâl → Cemîl. Şapka ayırt edicidir (Hakîm, Hâkim). Yeni isim çizgede geçiyorsa bir satır eklenir; isim olmayan unvanlar (Sultan, Nakkâş…) `unvanlar`dadır. Doğrulayıcı: çözülemeyen yazım hata, hiçbir çizgede geçmeyen isim uyarı.

**Olgu sözlüğü (`olgular/olgular.yaml`):** var olan olguyu kullan, aynısını yeniden açma. Yeni olgu: iki dilli ad, tek cümlelik tarafsız tanım (olgunun kendisi; bilimsel açıklaması yasa kartındadır), bilim kanadının `alan`ları, `durum: taslak`. Hârika hâdisede olgu, hâdisenin aştığı olağan işleyiştir. Hiçbir çizgede anılmayan olgu uyarıdır.

## Yasa kartı

- Dosya `kartlar/yasa/<ad>.yaml`, id `yasa.<ad>`; şablon `sablonlar/yeni-yasa.yaml`. id ve dosya adlarında yalnız küçük harf, rakam, `-`. Bütün dosyalar UTF-8.
- `ad` ve `oz` iki dilli: `tr` zorunlu, `en` yazılmalı. `oz` **tek cümle**. Durum: `taslak` → `incelemede` → `onayli`; açık `dogrulama_notlari` varken kart `onayli` olamaz.
- Yasalar arası ilişkiler kartta değil, `baglantilar/yasalar.yaml`'da (Faz 2).
- **Canlı görsel (K-030, K-036):** her yasanın `gorseller/canli/<dosya-adı>.js` görseli vardır (düz JavaScript, kütüphanesiz; ortak araçlar `ortak.js`, `window.Canli`). Sade olur: yasayı tek bir hareketli sahnede gösterir, tek cümlelik başlık, en fazla bir kaydırıcı ve tek satırlık okuma; kartın kendi değerlerini kullanır, abartılan ya da şematik olanı görselin altındaki notta söyler, `prefers-reduced-motion`'da durur.
- Bir bilimsel değeri yazdığında kaynağını `kaynaklar`a ekle; emin değilsen doğrulama notu düş.

## Depo yapısı

```
cizgeler/sozler/      # manevi kanadın kaydı: 35 çizge (<no>.yaml); K-072, K-076
esmalar/              # isim listesi (esmalar.yaml)
maksadlar/            # Kur'an'ın dört asıl maksadı (maksadlar.yaml); K-067
olgular/              # olgu sözlüğü (olgular.yaml): çizge ile yasa arasında köprü; K-049
kartlar/yasa/         # bilim kanadı: her yasa ayrı YAML
gorseller/canli/      # yasa sayfalarının canlı görselleri: <yasa-dosya-adı>.js + ortak.js (K-030)
kavramlar/            # yasaların matematiksel kalıpları (kaliplar.yaml); K-023
baglantilar/          # yasalar.yaml (yasa–yasa), kopruler.yaml (olgu–yasa); Faz 2'ye kadar boş (K-040)
adaylar/kararlar.yaml # keşif adaylarından reddedilen/ertelenenler; K-023
sema/                 # JSON şemaları + baglanti_turleri.yaml
sablonlar/            # yeni-cizge.yaml, yeni-yasa.yaml; slayt stili
kaynaklar/            # kaynakca.bib
araclar/              # ortak, dogrula, vt_derle (+ vt_sema.sql), site_uret, slayt_uret, cizge, kesif
testler/              # unittest; her gönderimde GitHub'da çalışır
notlar/               # karar-gunlugu.md, risale-taramasi.md (çizge kaydı), mimari.md, faz-2-hazirlik.md, baglanti-onerileri.md
ciktilar/             # üretilen dosyalar (git'e girmez): site ve nizam.db
```

## Komutlar

```bash
conda activate nizam
python araclar/dogrula.py              # her değişiklikten sonra çalıştır; hata varsa çıkış kodu 1
python araclar/vt_derle.py && python araclar/site_uret.py   # veritabanı ve site: ciktilar/
python -m unittest discover -s testler # araç testleri
python araclar/slayt_uret.py --mana    # yasa slaytları (yalnız yerelde): ciktilar/slaytlar.qmd
quarto render ciktilar/slaytlar.qmd --to revealjs
```

**Bir değişikliği bitmiş sayma koşulu:** `python araclar/dogrula.py` "✓ Hata yok." demeli; `araclar/`, `sema/`, `kavramlar/`, `olgular/`, `esmalar/` veya `maksadlar/` değiştiyse `python -m unittest discover -s testler` de geçmeli; `gorseller/canli/` değiştiyse `node --check` ve sayfayı tarayıcıda dar ve geniş ekranda açıp bakmak.

Doğruluğun kaynağı git'teki YAML dosyalarıdır; `ciktilar/nizam.db` bunlardan **derlenir**, elle değiştirilmez (K-021; ayrıntı `notlar/mimari.md`). Keşif adayları iddia değil öneridir (K-023): kabul edilen aday normal kurallarla bağlantı olur ve `aday: {kimlik, yontem, skor}` taşır, reddedilen `adaylar/kararlar.yaml`'a gerekçesiyle yazılır.

## Ekip ve iş bölümü

- **Öğrenci** (GitHub: `melikemervetemel`): bilimsel yasalar: `kartlar/yasa/`, yasa-yasa bağlantıları `baglantilar/yasalar.yaml`.
- **Danışman** (GitHub: `meaningshare`): ağırlıkla manevi kanat: `cizgeler/`, `esmalar/`, `maksadlar/`, olgu–yasa bağlantıları `baglantilar/kopruler.yaml`. Zaman zaman bilimsel kısımda da çalışır: yasa kartı yazar, yasa-yasa bağlantısı ekler veya öğrencinin kartlarını gözden geçirir (K-011).
- **Hakemler (K-041):** bilim alanında öğrenci; ilahiyat, Risale ve bilim alanlarında danışman. Kartların ve (Faz 2'de) bağlantıların hakem onayı bunlardan gelir.
- Kartın `sorumlu` alanı işi kimin yürüttüğünü gösterir: `doktora-ogrencisi` veya `danisman`. Yeni kartta kullanıcıya göre doldur (git kullanıcısı `meaningshare` ise `danisman`); yasa kartı olsa bile danışmanın yazdığı kart `danisman` olur.
- Danışman yasa alanında çalışırken öğrencinin üzerinde çalıştığı bir kartı doğrudan değiştirmek yerine önerisini birleştirme isteğinde yorum olarak bırakır; yeni bir yasa kartına başlamadan öğrencinin aynı yasaya başlamadığı kontrol edilir.
- Ortak depo: `github.com/meaningshare/sanattaki-intizam` (**herkese açık**, K-020). İçine giren her şey geçmişiyle birlikte görünür: telifli metin (tefsir veya kitap PDF'i, uzun alıntı), parola, kişisel veri depoya konmaz; Risale alıntıları kısa ve kaynaklı kalır. Herkes kendi bilgisayarında çalışır; sunucu yalnız ağır işler içindir.
- Ortak dosyalar (`kaynaklar/kaynakca.bib`, `notlar/karar-gunlugu.md`, `sema/`, `araclar/`) çakışmaya açıktır: kaynakçaya girdi, ilgili alanın bölümüne eklenir; şema ve araç değişikliği ayrı `sema/` veya `arac/` dalında, konuşularak yapılır.

## Web sitesi

- Adres: https://meaningshare.github.io/sanattaki-intizam/ (`main`'e her birleştirmede GitHub derleyip yayınlar; `.github/workflows/site.yml`). Kullanıcıya bağlantı verirken bu adresleri kullan; yapılan iş ancak `main`'e birleşince orada görünür. Birleştirme isteğinin önizlemesi: isteğin Checks → Site → Artifacts. Oturuma bağlı bir `localhost` önizlemesini kalıcı adres olarak önerme.
- Üst menü: Ana sayfa, Manevi, Olgular, Maddi, İlişki haritası, Durum, Veritabanı. Bütün sayfaları `araclar/site_uret.py` veritabanından üretir; yeni bir görünüm oraya eklenir.
  - **Ana sayfa:** Kur'an ve Esmâ ⟷ Risale-i Nur ⟷ Bilim.
  - **Manevi** `manevi.html`: solda bütün ayetler, isimler ve maksatlar; ortada Sözler'in çizgeleri kitap sırasıyla (K-063). Soldan seçilince ona bağlı çizgeler kalır. "Öz çizge" adı kullanılmaz (K-073).
  - **Çizge sayfası** `manevi/sozler-<no>.html`: solda çizgenin ayetleri ve isimleri, ortada çizge; başlıkta parantez içinde maksadı. Soldan seçilen ayet ya da ismin çizgede geçtiği yerler işaretlenir (adres `#b=<anahtar>`). Ayetin metni sitede tutulmaz, quran.com'a bağlanır.
  - **Olgular** `olgular.html`; **Maddi** `maddi/`: her yasa için canlı görselli sayfa, solda alan ağacı; **İlişki haritası** `harita.html`: ayet ve isim, Sözler, olgular, yasalar sütunları; **Durum** `durum.html`: ilerleme ve açık işler (sayılar için tek kaynak); `adaylar.html`, `veritabani.html`.
- Slaytlar siteye konmaz (K-030); `slayt_uret.py` yalnız yasa kartları için yerelde durur.
- **Basit güncelleme isteklerinde hızlı ol:** günlük dalda çalış, önizlemeyi güncelle, birleştirme isteği açma; yalnız isteneni değiştir; ekran görüntüsü veya ek sınama turu yapma (bunlar yalnız davranışı değiştiren/riskli değişikliklerde ya da istenince); istenmeyen ek değişiklik yapma, gerekirse tek satırla sor; kısa cevap ver.

## Bağlantı kuralları (Faz 2'de uygulanır)

- Türler `sema/baglanti_turleri.yaml` dosyasında: `ayni_kalip`, `turetilir` (yasa–yasa). Olgu–yasa bağının türü ve hakem kuralı karar bekliyor (`notlar/faz-2-hazirlik.md`).
- **`ispatlar` ve `onceden_haber_verir` türleri bilerek dışlandı (K-003).** Bunları ekleme, önerme, eşdeğerini başka adla kurma.
- Her bağlantıda `kuran` alanı ilişkiyi kimin kurduğunu söyler: `kaynak_metin` ya da `ekip_yorumu`. Kendi önerdiğin her bağlantı `ekip_yorumu`dur.
- Yasayı bir ayete ya da isme doğrudan bağlama; o bağ hep çizgeden ve olgudan geçer. Alanlar arası bağda iki hakem kuralı (K-006) danışman değiştirene kadar geçerlidir.
- Zayıf bir bağı silmek yerine `guven: dusuk` ile işaretle ve `not` alanına gerekçesini yaz.

## Doğruluk ilkeleri (en önemli bölüm)

Bu projenin değeri, her bilginin nereden geldiğinin belli olmasına dayanır. Bu yüzden:

- **Uydurma.** Risale'den alıntı, eser/bölüm bilgisi, ayet numarası, makale cilt/sayfa bilgisi **bilmiyorsan yazma**. Alanı boş bırak ve `dogrulama_notlari` listesine ne yapılması gerektiğini ekle.
- **Risale metni yalnız Risale-i Nur eklentisiyle (K-014).** Arama (`semantic_search` / `search`) → bağlamında okuma (`get_passage` / `read_section`; metin başka bir yere gönderiyorsa orası da okunur) → göstereceğin her alıntıyla `cite`. Alıntı birebir kopyalanır; kaynak "e-Risale" olarak anılır (kaynakça anahtarı `erisale`). Eklentinin araçları oturumda yoksa çizge içeriğine dokunma; doğrulama notu düş.
- **Arapça metin, meal ve hadis metni yazma.** Depoda ayet, meal ve hadis metni tutulmaz. Sohbette bir ayetin metni ya da meali gerekirse quran.ai eklentisinden al (`quran_ai:grounding-rules`), hafızadan yazma; kendi çevirini meal olarak yazma; hadis için sıhhat hükmü verme.
- **Çizgeyi ya da kartı `onayli` yapma.** Onay, hakem incelemesinden sonra kullanıcının kararıdır. Sen en fazla `incelemede` önerebilirsin.
- **`tefekkur_notu` yazarken** `durum: taslak` ve `yazan: ekip` kullan; mana katmanını bilim alanlarına karıştırma.

## Şema değişiklikleri

Şemayı değiştirmeden önce kullanıcıya sor. Değişiklik kabul edilirse sırayla:

1. `sema/` altındaki ilgili dosyayı güncelle,
2. şablonu ve etkilenen çizge ya da kartları uyarla,
3. `araclar/slayt_uret.py` içindeki `ETIKET` sözlüğüne (site de kullanır) yeni değerlerin okunur adlarını ekle,
4. `notlar/karar-gunlugu.md` dosyasına numaralı bir kayıt (K-0xx, tarih, karar, gerekçe, kim) ekle,
5. `python araclar/dogrula.py` temiz geçmeli.

## Ortam notları

- Günlük çalışma ekip üyelerinin **kendi Windows bilgisayarlarında**. Ağır işler (yerel dil modeli, anlamsal arama, animasyon) üniversitedeki **Windows Server 2022** sunucusunda yapılır; ortak ham veri `D:\nizam\veri` altında ve `NIZAM_VERI` ortam değişkeniyle bulunur.
- Python her yerde UTF-8 okumalı: kodda dosya açarken daima `encoding="utf-8"` kullan (sistemde `PYTHONUTF8=1` da ayarlı olmalı). Türkçe Windows'un varsayılan kod sayfası cp1254'tür.
- **YAML tuzakları:** `yes/no/on/off` evet/hayır olarak okunur. Tarihleri tırnak içinde yaz: `'2026-12-03'`. Ayet adları tırnaklı liste: `ayet: ["En'âm 59"]`.
- vLLM Windows'ta çalışmaz; yerel dil modelleri için Ollama kullanılıyor.
- **Bulut ortamı:** `veri/` ve `ciktilar/` git'e girmez; derleme için ham veri gerekmez. Siteyi GitHub derler ve yayınlar (`.github/workflows/site.yml`, K-020, K-030); yerelde `vt_derle.py` ve `site_uret.py` yeter. Slayt derlemek için Quarto gerekir.
- Git: `main` dalına doğrudan gönderim yapma. **Gün içindeki bütün güncellemeler tek bir günlük dalda toplanır** (`gunluk/YYYY-AA-GG`): her güncellemeden sonra o dala commit ve push, kullanıcıya önizleme artifact'i güncellenir; her güncelleme için ayrı birleştirme isteği açılmaz. Birleştirme isteği **yalnız kullanıcı söylediğinde** açılıp birleştirilir; kendiliğinden ya da zamanlanmış olarak birleştirme yapılmaz (danışmanın isteği, 2026-12-08). Büyük ve ayrı tutulması gereken işler (şema, araç) yine kendi dalında yapılabilir, ama birleştirme kullanıcının sözünü bekler.

## Mevcut durum ve sıradaki işler

Sayılar ve tam listeler Durum sayfasındadır; bu bölümde yalnız sıradaki işler değişir.

**Faz 1 (şimdi): önce manevi kanat.** Sözler'in 35 çizgesi tamam (33 Söz, Onuncu Söz'ün Zeyli, Birinci Söz'ün Lem'a kısmı: `cizge.sozler.01-makam-02`); kayıt `notlar/risale-taramasi.md`. Kalanlar:

- Onuncu Söz'ün çizgesi: gövdede anılan isimler düğümlerde yok; 24 olgu düğümünde özellik boş (İkinci Söz'de 2 düğüm daha); `h2-o7` (âsi kavimlere azap) bir olguya bağlanmadı, türü danışman kararı. Öneri önce sohbette, danışman onayından sonra dosyaya.
- Çizgelerin danışman okuması ve onayı (hepsi taslak).

**Sonra bilim kanadı.** 19 yasa kartı var (6'sı MR pilotu, 13'ünü danışman açtı; öğrenci gözden geçirecek). En çok olguyu karşılayacak yedi yeni kart ve MR listesinde kalanlar (süperiletkenlik, Biot-Savart, Fourier dönüşümü, Nyquist-Shannon, Fick ve Einstein bağıntısı): `notlar/faz-2-hazirlik.md`.

**Faz 2: olgu → yasa bağları.** Hazırlık denetimi, karar bekleyenler ve önerilen sıra `notlar/faz-2-hazirlik.md`; bağ önerileri `notlar/baglanti-onerileri.md`. Sonrası: bağlantıların iki hakemle doğrulanması ve hakemler arası uyumun ölçülmesi (Cohen's kappa), yayınlar.

Kudret sırları adlandırmasında "itaat" esas (K-015); eserler sırları farklı sayar: Yirmidokuzuncu Söz şeffafiyet, mukabele, muvazene, intizam, tecerrüd, itaat; Onuncu Söz Hâtimesi nurâniyet, şeffafiyet, intizam, imtisal, muvazene.

## Ayrıntı için

- `KURULUM.md`: kurulum (kendi bilgisayar, GitHub, sunucu)
- `notlar/karar-gunlugu.md`: bütün kararlar ve gerekçeleri
- `notlar/mimari.md`: veri mimarisi, kimlikler, veritabanı tabloları, keşif döngüsü
- `notlar/faz-2-hazirlik.md`: kalan işler, eksikler, karar bekleyenler
- `notlar/baglanti-onerileri.md`: Faz 2 için bağ önerileri
