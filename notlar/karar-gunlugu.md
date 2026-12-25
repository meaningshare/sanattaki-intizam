# Karar günlüğü

Şema, sınıflandırma ve yöntemle ilgili her karar buraya, gerekçesiyle birlikte yazılır.
Biçim: numara, tarih, karar, gerekçe, kim.

---

**K-001 · 2026-12-02 · Her kart ayrı bir dosya**
Gerekçe: İki kişi aynı anda çalışırken çakışma olmaz; git geçmişi kart bazında okunur.
Kim: başlangıç paketi

**K-002 · 2026-12-02 · İlişkiler kartlarda değil `baglantilar/` altında**
Gerekçe: Her ilişkinin tek bir kaydı olur; kimin kurduğu, güven düzeyi ve hakem onayları ilişkinin kendisine yazılır.
Kim: başlangıç paketi

**K-003 · 2026-12-02 · `ispatlar` ve `onceden_haber_verir` bağlantı türleri dışlandı**
Gerekçe: Bilimsel bulgu metafizik iddiayı ispatlamaz; ayeti dönemin kuramına bağlamak, kuram değişince ayeti zan altında bırakır. Bağlantı türü neyin iddia edildiğini açıkça göstermeli.
Kim: başlangıç paketi

**K-004 · 2026-12-02 · Arapça metin kartlara elle yazılmaz**
Gerekçe: Yazım hatası riskini ortadan kaldırmak ve Tanzil lisansına (metin değiştirilmeden kullanılır) uymak. Metin slayt üretiminde Tanzil dosyasından çekilir.
Kim: başlangıç paketi

**K-005 · 2026-12-02 · Ad ve öz alanları iki dilli (tr zorunlu, en önerilir)**
Gerekçe: Uluslararası yayın için İngilizce gerekecek; sonradan eklemek çok zahmetli.
Kim: başlangıç paketi

**K-006 · 2026-12-02 · Yasa ile yasa dışı kart arasındaki bağlantıya iki hakem**
Gerekçe: Bu bağlantılar iki ayrı doğrulama dilini birleştirir; her iki alandan bir göz gerekir.
Kim: başlangıç paketi

**K-007 · 2026-12-02 · Ayet kartında sure numarası alanının adı `numara`**
Gerekçe: `no` anahtarı YAML'da "hayır" (false) olarak okunuyor.
Kim: başlangıç paketi

**K-008 · 2026-12-03 · Birleştirici çerçeve: iki şeriat**
Kâinat kudretin, Kur'an kelâmın eseridir; ikisi aynı Zât'tandır, birbirini tefsir eder ve uyum içindedir. Bilimsel yasalar şeriat-ı fıtriyenin maddeleri olarak konumlanır (bkz. README, "Çerçeve").
Kim: danışman

**K-009 · 2026-12-03 · Mucizelerde esas kaynaklar: Kur'an, 19. Mektup, 20. Söz İkinci Makam**
Mucize kartı bunlardan en az birine dayanır; doğrulayıcı denetler. 19. Mektup'un andığı rivayetler kartta kaydedilir. Sıhhat bilgisi onayı engellemez, uyarı olarak raporlanır.
Kim: danışman

**K-010 · 2026-12-03 · Her mucize bir teknoloji ufku olarak okunur**
Mucize şemasına zorunlu `ufuk` alanı eklendi (alan, açıklama, dayanak, alıntı). Dayanak ayrımı korunur: Risale'nin kendisinin kurduğu ufuk `kaynak_metin`, ilkenin ekipçe uygulandığı ufuk `ekip_yorumu`. Gerekçe: okuyucu ve hakem, hangi ufkun metnin tespiti, hangisinin ekibin genişletmesi olduğunu görebilmeli.
Kim: danışman

**K-011 · 2026-12-04 · İş bölümü ve bağlantı dosyalarının ayrılması**
Öğrenci bilimsel yasaları (`kartlar/yasa/`) ve yasalar arası bağlantıları (`baglantilar/yasalar.yaml`) yürütür. Danışman ağırlıkla Kur'an, hadis ve Risale-i Nur kısmını ve alanlar arası bağlantıları (`baglantilar/pilot-mr.yaml`) yürütür; zaman zaman bilimsel kısımda da çalışır (yasa kartı, yasa-yasa bağlantısı, gözden geçirme). Kartın `sorumlu` alanı işi kimin yürüttüğünü gösterir. İki yasa-yasa bağlantısı `pilot-mr.yaml` dosyasından `yasalar.yaml` dosyasına taşındı; Mülk 3-4 kartının sorumlusu `danisman` yapıldı.
Gerekçe: Her dosyanın bir asıl sahibi olunca iki kişinin aynı dosyada çakışması azalır; danışmanın yasa alanına katkısı da `sorumlu` alanından izlenir.
Kim: danışman

**K-012 · 2026-12-04 · Ayet derlemesi: davet ve yemin grupları**
"Hiç düşünmez / akletmez / bakmaz mısınız" soruları ile yemin ayetleri Tanzil metni üzerinde `araclar/ayet_tara.py` ile tarandı; 104 adaydan 95'i 65 yeni karta girdi. Kurallar:

- Ayet kartının grubu `konu` etiketinden belirlenir: `tefekkür`, `akıl`, `nazar`, `kasem` (çakışırsa öncelik kasem > tefekkür > akıl > nazar). Slaytta kartlar grup sırasıyla, grup içinde mushaf sırasıyla dizilir.
- Yemin kartlarında `anahtar_kelimeler` yalnız yemin edilen şeyleri içerir; yemin edilenin kategorisi ek `konu` etiketiyle verilir (gök ve gök cisimleri, zaman, insan ve nefs...).
- Alınan: Allah'ın yemini ve Peygamber'e "de ki" diye emredilen yemin. Dışlanan: kıssada aktarılan kişilerin yeminleri (sınır vakası olan Hz. İbrahim'in Enbiyâ 57'deki yemini de danışmanın kararıyla dışarıda) ve soruyu Firavun'un sorduğu Zuhruf 51.
- Besmele ayet metninden ayrılıp slaytta ayrı gösterilir; Tanzil metni değiştirilmez.

Gerekçe: Seçim ölçütü açık olsun; hangi ayetin neden alındığı veya alınmadığı hakemce denetlenebilsin.
Kim: danışman

**K-013 · 2026-12-05 · Ayet kartına `vurgu` alanı: mealde renklendirilen ifadeler**
Ayet şemasına isteğe bağlı `vurgu` listesi eklendi: mealde yemin edilen veya bakılması istenen şeyleri gösteren ifadeler. Slaytta her ifade sırasıyla ayrı renk alır (8 renk). İfade mealde kelime sınırında aynen geçmeli; geçmiyorsa veya başka bir vurgunun içinde kalıyorsa `dogrula.py` hata verir. 28 ayet kartının vurguları dolduruldu (ekip yorumu; tefsirle karşılaştırılırken gözden geçirilecek).
Gerekçe: Yemin edilen ve nazar çekilen şeyler slaytta bir bakışta görünsün. Arapça kelime ile meal arasındaki eşleştirme (kelime sırası) şimdilik yapılmadı.
Kim: danışman

**K-014 · 2026-12-06 · Risale içeriği Risale-i Nur eklentisiyle aranır ve alıntılanır**
Risale'den alıntı ve yer bilgisi hafızadan değil, Risale-i Nur eklentisiyle (Claude bağlayıcısı) bulunur: arama → bağlamında okuma → kaynak doğrulama aracıyla birebir kontrol. Kaynak "e-Risale" olarak anılır (eklentinin izin şartı; kaynakça anahtarı `erisale`). Eklentinin değişmeyen cümle kimlikleri için `metin_id` alanı: K-016.
Gerekçe: Alıntı ve yer bilgisinin her zaman yeniden doğrulanabilmesi; projenin doğruluk ilkesi.
Kim: danışman

**K-015 · 2026-12-06 · Sırrın adı: "itaat"**
Kudret sırlarından altıncısı projede "itaat sırrı" olarak adlandırılır; Yirmi Dokuzuncu Lem'a ona "imtisal" der.
Gerekçe: Sırrın temsille işlendiği Yirmidokuzuncu Söz ve okuru oraya gönderen Yirminci Mektup "İtâat sırrı" diyor.
Kim: danışman

**K-016 · 2026-12-06 · `metin_id` alanı: Risale alıntılarının cümle kimliği**
Risale-i Nur eklentisinin değişmeyen cümle kimlikleri (veya `ilk..son` aralıkları) için şemaya `metin_id` alanı eklendi: kartlarda Risale'deki yer ve alıntı, bağlantılarda bağlantının kendisi. Biçimi şemada denetlenir. Onaylı kartta, metne dayanan her alıntı ve yer için zorunludur; Risale metnine dayanan bağlantıda eksikse uyarı, hakem onayı almışsa hata verilir. K-014'te YAML yorumu olarak tutulan kimlikler alanlara taşındı.
Gerekçe: Her alıntının ve yer bilgisinin, baskı ve sayfa farklarından bağımsız olarak her zaman yeniden doğrulanabilmesi.
Kim: danışman

**K-017 · 2026-12-06 · Kur'an metni, meal ve tefsir için quran.ai bağlayıcısı**
Ayet kartlarının Arapça metni artık Tanzil dosyasından değil, Claude'un Kur'an bağlayıcısından (quran.ai, `fetch_quran`, `ar-uthmani-hafs`) gelir. Bağlayıcı yalnız Claude oturumunda çalıştığı için metin depodaki `kaynaklar/kuran-metni.yaml` önbelleğine olduğu gibi aktarılır; slaytlar ve GitHub'daki otomatik derleme oradan okur. İlk aktarımda 28 kartın 115 ayeti alındı; en uzun 12 ayet ikinci bir alımla karşılaştırıldı ve birebir aynı çıktı. `dogrula.py` önbelleği denetler (geçersiz ayet, Arapça dışı karakter → hata) ve eksik ayetleri fetch_quran'a verilecek biçimde listeler; onaylı kartta eksik ayet hatadır. Tanzil yalnız Kur'an'ı baştan sona tarayan `ayet_tara.py` için isteğe bağlı kalır. Tefsir notları ve hazır mealler için de quran.ai kullanılır (`fetch_tafsir`, `fetch_translation`); notta eser ve baskı kimliği yazılır.
Gerekçe: Arapça metnin her ortamda (bulut, GitHub) aynı ve kaynağı belli olması; Tanzil dosyasını her bilgisayara indirme zorunluluğunun kalkması.
Kim: danışman

**K-018 · 2026-12-06 · Slaytları GitHub derler**
`.github/workflows/slaytlar.yml`: her birleştirmede (main), her birleştirme isteğinde ve elle başlatıldığında kartlar denetlenir, slaytlar üretilir ve Quarto ile HTML'e derlenir. Çıktı, Actions sayfasında "slaytlar" adlı indirilebilir dosya olarak 30 gün saklanır. Depo özel kalır; ücretli plan gerekmez. Herkese açık bir web adresi (GitHub Pages) taslak içerik yüzünden şimdilik kullanılmıyor.
Gerekçe: Slaytların Quarto kurulu olmayan her bilgisayardan görülebilmesi.
Kim: danışman

**K-019 · 2026-12-06 · Tanzil projeden çıkarıldı; Arapça metnin tek kaynağı quran.ai**
Tanzil metnine bağlı her şey depodan kaldırıldı: Tanzil metnini tarayan `araclar/ayet_tara.py`; `araclar/ortak.py` içindeki `tanzil_yolu`, `tanzil_yukle` ve yalnız Tanzil metni için gereken `arapca_sade`, `besmeleyi_ayir` (quran.ai metninde 1. ayete besmele eklenmez); kaynakçadaki `tanzil` girdisi (yerine `quran_ai`); kartlarda, şablonda, şemada ve belgelerde Tanzil'e yapılan atıflar. Ayetlerin Arapça metninin tek kaynağı quran.ai'dır (`fetch_quran`, `ar-uthmani-hafs`; önbellek `kaynaklar/kuran-metni.yaml`, K-017). Ayet taraması Claude oturumunda quran.ai'ın `search_quran` ve `fetch_word_concordance` araçlarıyla yapılır. `AYET_SAYILARI` tablosu quran.ai'ın sure bilgisiyle (114 sure, toplam 6236) karşılaştırıldı; fark yok.
Gerekçe: Tek kaynak; Arapça metin her ortamda (kendi bilgisayar, bulut, GitHub) aynı ve kaynağı belli.
Kim: danışman

**K-020 · 2026-12-06 · Depo herkese açık; slaytlar GitHub Pages'te yayınlanır**
Slaytlar `main`'e her birleştirmede derlenip `/nizam-atlasi/` adresinde yayınlanır (`.github/workflows/slaytlar.yml`). Birleştirme isteklerinde yalnız derlenir; önizleme indirilebilir dosya olarak kalır. Ücretsiz Pages için depo herkese açık yapıldı. Sunuma görünür bir "Kaynaklar" slaytı eklendi: Arapça metin quran.ai, Risale metinleri e-Risale, meallerin çalışma meali olduğu ve kartların taslak olduğu belirtilir. Depoya telifli metin, parola ve kişisel veri konmaz.
Gerekçe: Slaytların indirme gerektirmeden, her değişiklikten sonra bir web adresinden görülebilmesi.
Kim: danışman

**K-021 · 2026-12-06 · Veri mimarisi: git + YAML kaynak, derlenen veritabanı**
Proje dört katmana ayrıldı: kaynak (dış korpuslar), bilgi çizgesi (kartlar, kavramlar, bağlantılar), keşif (bağlantı adayları) ve sunum. Doğruluğun kaynağı git'teki YAML dosyalarıdır (birleştirme isteğiyle gözden geçirilir); `araclar/vt_derle.py` bunlardan ve korpuslardan her seferinde baştan bir SQLite veritabanı kurar (`ciktilar/nizam.db`, şema `araclar/vt_sema.sql`). Veritabanı elle değiştirilmez. GitHub her birleştirmede veritabanını derleyip slaytlarla birlikte yayınlar. Araçlara birim testleri eklendi (`testler/`, her istekte çalışır). Ayrıntı: `notlar/mimari.md`.
Gerekçe: Ayet, hadis ve bilimsel hakikat sayısı binlere çıkacak; ilişkilerin sorgulanabilmesi, aranabilmesi ve keşif yöntemlerinin ölçülebilmesi için ilişkisel bir yapı gerekiyor. YAML + git ise iki kişinin gözden geçirerek birlikte yazmasını ve her değişikliğin geçmişini korur.
Kim: danışman (Claude'un önerdiği seçeneklerden)

**K-022 · 2026-12-06 · Korpuslar resmi açık kaynaklardan; Tanzil tam metin olarak döndü**
Dış kaynaklar `kaynaklar/korpuslar.yaml` kaydında tutulur: adres, edinim yolu, lisans, atıf, yayımlanıp yayımlanamayacağı ve sabitlenmiş sha256 özeti. `araclar/korpus_indir.py` bunları `veri/korpus/` altına (sunucuda `D:\nizam\veri\korpus\`) indirir, biçimini denetler ve özet tutmazsa durur. İlk korpuslar: Tanzil Osmanlı imlası (otomatik, CC BY 3.0, birebir), quran.ai önbelleği (depoda) ve Quranic Arabic Corpus 0.4 (e-posta formuyla indirildiği için elle; yayımlanmaz). K-019 kısmen değişti: slaytlardaki Arapça metin yine quran.ai önbelleğinden gelir (K-017), ama Tanzil'in tam metni veritabanına girer (arama, keşif) ve önbellekteki her ayet onunla harf iskeletinde karşılaştırılır (`capraz_denetim` tablosu; fark GitHub'da uyarı olarak görünür). Risale metni korpus olarak alınmaz (açık lisanslı toplu kaynak yok); kısa alıntı ve `metin_id` ile kalır. Hadis ve meal korpusları kaynak kararından sonra eklenecek.
Gerekçe: Danışmanın kararı: veri resmi açık kaynaklardan, otomatik ve tekrarlanabilir biçimde gelsin. İki bağımsız kaynağın karşılaştırılması, Arapça metnin önbelleğe aktarımını sürekli denetler.
Kim: danışman

**K-023 · 2026-12-06 · Kavram katmanı ve keşif adayları**
Şemaya eklendi (isteğe bağlı alanlar, mevcut kartlar değişmedi): kartlara `kavramlar` (kavram kimlikleri), bağlantılara `aday` (bağlantı bir keşif adayından doğduysa kimliği, yöntemi, skoru). Yeni şemalar: `sema/kavram.schema.json` (`kavramlar/*.yaml`) ve `sema/aday_karari.schema.json` (`adaylar/kararlar.yaml`). Kavram sözlüğü mevcut etiketlerden tohumlandı: 13 bilimsel kalıp (yasa `kalip` değerleri) ve 15 ayet konusu (`konu` etiketleri; yazımı farklı aynı etiketler birleşti). Alanlar arası eşleme yapılmadı; o ekip yorumudur. Keşif yöntemleri (`araclar/kesif.py`) yalnız aralarında bağlantı türü tanımlı kart çiftleri için aday üretir, dışlanan türleri (K-003) hiçbir zaman önermez; her aday kanıtını taşır. Kabul edilen aday bağlantı dosyasına, reddedilen veya ertelenen aday `adaylar/kararlar.yaml`'a yazılır; yöntem başına isabet veritabanında ölçülür. İlk iki yöntem: `ortak_kavram` ve `metin_benzerligi`.
Gerekçe: Projenin amaçlarından biri, bilinen ilişkileri kaydetmenin yanında henüz bilinmeyenleri bulmak. Makinenin önerisi ile insanın kararı ayrı tutulursa hem keşif hızlanır hem de her bağlantının kim tarafından, hangi yöntemle önerildiği belli kalır; yöntemlerin isabeti tezde ölçülebilir bir sonuç olur.
Kim: danışman (Claude ile)

**K-024 · 2026-12-07 · Hadis kaynağı: sunnah.com**
Hadislerin kaynağı sunnah.com'dur. Kimlik sunnah.com'un `koleksiyon:numara` biçimidir (ör. `bukhari:3583`; bağlantı `https://sunnah.com/bukhari:3583`). Mucize kartının `rivayetler` listesine isteğe bağlı `sunnah` alanı eklendi (şema). Hadisin Arapça ve İngilizce metni, babı ve dereceleri (derecelendirenin adıyla) sunnah.com API'sinden `araclar/hadis_al.py` ile `kaynaklar/hadis-metni.yaml` önbelleğine olduğu gibi aktarılır; elle yazılmaz. sunnah.com toplu kopyalamayı ve bütün kitapların başka sitelerde yayımını yasaklar, tek tek hadislerin öğretim ve sunum amacıyla alıntılanmasına izin verir: depoya ve yayınlanan veritabanına yalnız kartların andığı hadisler girer; dokuz koleksiyonun tamamı (`sunnah-com` korpusu, `korpus_indir.py`) yalnız yerelde ve sunucuda durur (`yayin: hayir`). API anahtarı github.com/sunnah-com/api üzerinden istenir, `SUNNAH_API_KEY` ortam değişkeninde tutulur ve depoya yazılmaz. sunnah.com'da Türkçe çeviri yok. Veritabanında `hadis`, `hadis_ara` ve `dugum_hadis` tabloları; doğrulayıcı bilinmeyen koleksiyonu hata, önbellekte olmayan hadisi uyarı (onaylı kartta hata) sayar.
Gerekçe: Danışmanın kararı. sunnah.com'un numaralandırması yaygın atıf biçimidir ve API'si derecelendireni belli derecelerle yapılandırılmış veri verir.
Kim: danışman

**K-025 · 2026-12-07 · Türkçe meal: Diyanet İşleri Başkanlığı**
Projenin Türkçe meali Diyanet İşleri Başkanlığı'nın Kur'an-ı Kerim Meâli'dir. Kart ayetlerinin meali quran.ai'dan (`fetch_translation`, baskı `tr-diyanet`) Claude oturumunda alınıp `kaynaklar/meal-diyanet.yaml` önbelleğine olduğu gibi aktarıldı (115 ayet; en uzun 12 ayet ikinci bir alımla karşılaştırıldı, birebir aynı). Bu baskı birbirine bağlı ayetleri tek cümleyle çevirip cümleyi gruptaki her ayete yazar (ör. Saffât 1-4, Zâriyât 1-6, Tûr 1-8, Mürselât 1-7); aralık gösterilirken art arda gelen aynı metin bir kez yazılır (`ortak.aralik_metni`). Mealin tamamı Tanzil'den (`tr.diyanet`) indirilir ama yalnız ticari olmayan kullanıma açık olduğu için yayımlanmaz (`yayin: hayir`); yerelde ve sunucuda Türkçe tam metin arama ve keşif için kullanılır ve quran.ai seçkisiyle karşılaştırılır (aynı baskı mı?). Doğrulayıcı, kartlarda olup önbellekte olmayan ayetleri fetch_translation biçiminde listeler. Slaytlardaki meal şimdilik çalışma meali olarak kaldı.
Gerekçe: Danışmanın kararı. Diyanet meali Türkiye'de başvuru meali; çalışma meallerinin karşılaştırılacağı ortak ölçü.
Kim: danışman

**K-026 · 2026-12-07 · Yeni bağlantı türü: `anlatir` (ayet → mucize)**
Ayet kartından mucize kartına `anlatir` türü eklendi: ayet, mucizeyi anlatır ya da ona işaret eder. Yalnız `kaynak_metin` (ayet mucizeyi açıkça anlatıyor) veya `klasik_tefsir` (ayetin o mucizeye işaret ettiğini tefsir söylüyor; dayanakta eser ve baskı kimliği) ile kurulabilir; ekip yorumuyla kurulamaz. Bunun için bağlantı türlerine `kuran_izinli` (izinli dayanaklar listesi) eklendi. Bağlantı, mucize kartının `kuran_atiflari` alanıyla tutarlı olmalı; ayetler atıflarda yoksa doğrulayıcı uyarır. Keşif katmanına `ortak_ayet` yöntemi eklendi: aynı ayetleri anan kartları önerir; ayet ile mucize çiftinde `anlatir` önerir.
Gerekçe: Danışmanın kararı. Mucizelerin esas kaynaklarından biri Kur'an'dır (K-009); ayet kartı ile mucize kartı arasındaki ilişki çizgede görünmeliydi. Kur'an'la mucize arasındaki bağı ekip yorumuyla kurmak tefsir iddiası olacağı için metin veya tefsir dayanağı şart koşuldu.
Kim: danışman

**K-027 · 2026-12-07 · Tek meal: Diyanet; vurgular Arapçada da aynı renkte**
Projede tek meal vardır: Diyanet İşleri Başkanlığı'nın Kur'an-ı Kerim Meâli (K-025). 28 ayet kartının çalışma meali kaldırıldı. Ayet kartının `meal` alanı artık yalnız `kaynak: tr-diyanet` taşır; metin karta yazılmaz, `kaynaklar/meal-diyanet.yaml` önbelleğinden gelir (şema başka bir kaynağı kabul etmez). Vurgular Diyanet mealine göre yeniden yapıldı ve her vurguya Arapça karşılığı eklendi: `vurgu: [{meal: 'İncir', arapca: ['95:1:1']}]`. Arapça kelime kimliği `sure:ayet:kelime` (veya `ilk-son`); kelime sırası quran.ai metninde, durak işaretleri sayılmadan. Türkçe ifade ile Arapça kelimeler slaytta ve sitede aynı rengi alır. Doğrulayıcı: ifade mealde aynen geçmeli; Arapça kelimeler kartın ayetlerinde ve ayetin kelime sayısı içinde olmalı; bir kelime iki vurguda olamaz. Kartlardaki "çalışma meali Diyanet'le karşılaştırılacak" notları kapatıldı; kaynakçaya `diyanet_meali` eklendi. Arapça–Türkçe eşleme ekip eşlemesidir (Claude, 2026-12-07); kelime kelime meal ve tefsirle gözden geçirilecek.
Gerekçe: Danışmanın kararı: iki meal olmasın. Yemin edilen ve bakılması istenen şeylerin Arapça metindeki yeri de bir bakışta görünsün.
Kim: danışman

**K-028 · 2026-12-07 · Web sitesi yeniden düzenlendi**
https://meaningshare.github.io/sanattaki-intizam/ artık slaytlarla açılmıyor; bir ana sayfa var: proje, sayılar ve bütün bölümlere bağlantılar. Sayfalar `araclar/site_uret.py` ile veritabanından (`nizam.db`) üretilir: `index.html` (ana sayfa), `slaytlar.html` (Quarto slaytları; sağ üstte ana sayfaya dönüş), `katalog.html` (bütün kartlar; ayetler renkli Arapça ve Diyanet mealiyle; türe göre süzme ve arama), `harita.html` (kartlar, kavramlar, bağlantılar ve keşif adayları etkileşimli çizgede), `adaylar.html` (+ `adaylar.csv`), `veritabani.html` (indirme, korpuslar ve lisansları, tablolar, örnek sorgular). Aday sayfası `vt_derle.py`'den `site_uret.py`'ye taşındı. GitHub her birleştirmede veritabanını, siteyi ve slaytları derleyip yayınlar.
Gerekçe: Danışman yapılan işleri web'de göremiyordu; veritabanı, keşif adayları ve kartlar tek bir giriş sayfasından gezilebilmeli. Sunum katmanının veritabanından okuması mimarinin (K-021) gereği.
Kim: danışman

**K-029 · 2026-12-07 · Deponun adı: `sanattaki-intizam`**
GitHub deposu `nizam-atlasi` adından `sanattaki-intizam` adına taşındı (bilerek; danışmanın kararı). Web adresi artık https://meaningshare.github.io/sanattaki-intizam/ (eski `/nizam-atlasi/` adresi çalışmaz; GitHub depo bağlantılarını yönlendirir, Pages adresini yönlendirmez). Belgelerdeki adresler ve araçlardaki depo adı güncellendi; site üreticisi GitHub'da deponun güncel adını ortamdan alır. Kendi bilgisayarınızdaki kopyada: `git remote set-url origin https://github.com/meaningshare/sanattaki-intizam`. K-020'deki eski adres tarihî kayıt olarak bırakıldı. Projenin görünen adı da "Nizam Atlası"ndan "Sanattaki İntizam"a değişti: site, slaytlar, README ve araçların çıktıları (önceki kayıtlardaki eski ad tarihî olarak kalır).
Kim: danışman

---

**K-030 · 2026-12-07 · Slaytlar siteden kalktı; her yasa için canlı görselli bir Bilim sayfası**
Slaytlar artık sitede yayımlanmıyor (`slaytlar.html` yok; iş akışının adı `Site` oldu, `.github/workflows/site.yml`). `slayt_uret.py` yerel kullanım için kalıyor; doğrulama iş akışı her istekte yalnız slayt kaynağını üretip çalıştığını sınar. Yasa kartları katalogdan ayrıldı: `bilim/index.html` (bütün yasalar) ve her yasa kartı için `bilim/<dosya-adı>.html`. Sayfanın solunda alanlara (kartın ilk `alan` etiketi) göre açılıp kapanan, aramalı bir ağaç var; her yasaya tek tıkla gidilir. Yasa sayfasında önce canlı görsel, sonra denklem, nasıl çalışır, nerede kullanılır, sınırları, keşif, bağlantılar, kavramlar; tefekkür notu ayrı bir "mana katmanı" kutusunda (ekip notu, taslak). Canlı görseller `gorseller/canli/` altında kütüphanesiz JavaScript'tir (ortak araçlar `ortak.js`): Larmor (B₀ ile frekans, gradyanla faz ayrışması), Boltzmann (iki düzey, sıcaklıkla doluluk), manyetik rezonans (dönen çerçevede Bloch küresi, Rabi eğrisi), Bloch denklemleri (90° darbeden sonra T1/T2 sarmalı), Faraday (dönen mıknatıslanma, bobinde FID), suyun donarken genleşmesi (sıvı ↔ altıgen buz kafesi, yoğunluk). Görseller kartlardaki değerleri kullanır; abartılan ve şematik olan her şey görselin altındaki notta yazılıdır. Katalog, harita ve adaylar sayfaları yasa kartları için bu sayfalara bağlanır.
Gerekçe: Danışmanın kararı: eski slayt sayfası kalkmalı; bilimsel hakikat hareketli görsellerle hızlıca anlaşılmalı ve her yasaya ağaçtan hemen erişilmeli.
Kim: danışman

**K-031 · 2026-12-07 · Bölüm adları: Manevi ve Maddi**
Sitenin iki ana bölümünün adı değişti: "Katalog" artık **Manevi** (`manevi.html`), "Bilim" artık **Maddi** (`maddi/index.html` ve her yasa için `maddi/<dosya-adı>.html`). Menü, ana sayfa, sayfa başlıkları ve adresler buna göre güncellendi; eski adresler (`katalog.html`, `bilim/`) artık üretilmiyor. Kart türlerinin adları (Kur'an, Mucizeler, Risale-i Nur, Bilim) ve haritadaki tür adları değişmedi.
Gerekçe: Danışmanın kararı.
Kim: danışman

**K-033 · 2026-12-08 · 19. Mektup'tan mucize kartları; `risale_metni` ve `ravi`**
Mu'cizât-ı Ahmediye'deki (Ondokuzuncu Mektup) mucizeler, her Misal/Hâdise bir kart olacak şekilde Mucizeler bölümüne aktarılır; İşâret İşâret ilerlenir, pilot Dokuzuncu İşâret'tir (ağaçların emre itaati, 8 kart). Mucize şemasına isteğe bağlı `risale_metni` listesi eklendi: Risale'nin mucizeyi anlatan cümleleri birebir (`metin` + `metin_id`); misalin tamamı `risale_yeri.metin_id`'dedir. Depo herkese açık ve Risale alıntıları kısa kalmalı olduğundan misalin tamamı değil, mucizeyi anlatan cümleler taşınır; Arapça hadis lafzı içeren cümleler alınmaz (K-024) ve doğrulama notunda yeri gösterilir. `rivayetler` öğelerine `ravi` (Risale'nin andığı râvi) eklendi; eser Risale'nin andığı, yer yayıncının dipnotundaki gösterimdir ("yayıncı dipnotu, e-Risale"); sıhhat `belirlenmedi`, sunnah.com kimliği doğrulanmadan yazılmaz. Teknoloji ufku her kartta ekip önerisidir (`ekip_yorumu`). Sitede mucize kartında Risale metni, rivayetler ve tevatür gösterilir; slaytlarda Risale metni konuşmacı notundadır.
Gerekçe: Danışmanın kararı: hadislerle anlatılan mucizeler kart olarak aktarılsın; her misal ayrı kart, önce bir İşâret'le biçim görülsün; teknoloji ufku için ekip önerisi; Risale metninden mucizeyi anlatan cümleler.
Kim: danışman

**K-034 · 2026-12-08 · Mucize kartı sadeleşti: rivayet, tevatür ve Risale metni yok**
Danışman kartlara bakıp şöyle karar verdi: başlık ve tek cümlelik öz uygun; 19. Mektup'taki orijinal ifadenin karta taşınması özü tekrar ediyor, gerek yok, yalnız yeri özün sonunda gösterilsin; teknoloji ufku uygun; rivayetler ve tevatür bilgisine gerek yok, çünkü Risale-i Nur güvenilir bir kaynaktır. Buna göre: K-033'te eklenen `risale_metni` alanı şemadan kaldırıldı; `tevatur` artık zorunlu değil; Risale-i Nur'a dayanan mucizede `rivayetler` ve `tevatur` yazılmaz (alanlar şemada isteğe bağlı kalır); 19. Mektup kartları için rivayet uyarısı kalktı. Sitede mucize kartında başlık, öz (sonunda Risale'deki yeri) ve teknoloji ufku gösterilir; slaytlarda rivayet tablosu ve tevatür yok. Dokuzuncu İşâret'in sekiz kartı buna göre sadeleştirildi.
Gerekçe: Danışmanın kararı (yukarıda).
Kim: danışman

**K-036 · 2026-12-08 · Fiziğin temel yasaları ve sade canlı görseller**
Bilim (Maddi) bölümü fiziğin temel yasalarıyla genişletildi: Newton'un üç yasası, evrensel kütle çekimi, enerjinin korunumu (termodinamiğin birinci yasası), termodinamiğin ikinci yasası, Coulomb, Ohm, Snell, Hooke, Arşimet ve Kepler yasaları (12 kart). Kartları danışman açtı (`sorumlu: danisman`); öğrenci gözden geçirecek (K-011); açmadan önce öğrencinin aynı yasalar üzerinde açık bir çalışması olmadığı denetlendi. Kaynaklar orijinal eserlerdir (Newton 1687, Kepler 1609/1619, Coulomb 1785, Ohm 1827, Helmholtz 1847, Clausius 1865 …) ve genel başvuru olarak Feynman Lectures; kaynakçaya cilt/sayfasız eklendi, doğrulama notu düşüldü. Sayısal değerler CODATA'dandır (G, k). Her yasaya sade bir canlı görsel yazıldı: tek hareketli sahne, tek cümlelik başlık, en fazla bir kaydırıcı ve tek satırlık okuma; şematik olan her şey görselin altındaki notta. İki yasa-yasa bağlantısı eklendi (`turetilir`, ekip yorumu): Kepler ← kütle çekimi, Coulomb ← Maxwell. Kalıp etiketleri keşif katmanında yeni `ayni_kalip` adayları doğurur (ör. kütle çekimi ~ Coulomb: ters kare).
Gerekçe: Danışmanın isteği: önce bilim kartları genişletilsin, temel yasalar basit ve anlaşılır görsellerle anlatılsın; görseller sade, tek bakışta; hepsi bir seferde yayımlansın.
Kim: danışman

**K-037 · 2026-12-08 · Sistem incelemesi ve ilk iyileştirmeler**
Sistemin bütünü incelendi; kararı bekleyen konular `notlar/faz-2-hazirlik.md` içinde (K-075). Hemen yapılanlar: (1) Kanıtı ancak ekip yorumuna dayanak olabilen keşif yöntemleri (ortak kavram, metin benzerliği) yalnız metinle ya da tefsirle kurulabilen türleri (`anlatir`) artık önermiyor; aday tablosu bir türün ekip yorumuyla kurulup kurulamayacağını `kuran_izinli`yi de okuyarak gösteriyor (`ekip_yorumu_olur`). Bu, "canlılar" kavramından doğan 16 anlamsız ayet → mucize adayını kaldırdı. (2) `dogrula.py` görseli olmayan yasa kartını ve kartı olmayan görseli uyarıyor (K-030'un denetimi); GitHub görsellerin JavaScript sözdizimini her istekte sınıyor. (3) Maxwell denklemlerinin canlı görseli yazıldı. (4) Sitede **Durum** sayfası (`durum.html`): kart ve bağlantı sayıları, tekrar eden doğrulama işleri, hakem bekleyen bağlantılar, eksikler; kart sayıları için tek kaynak. (5) Mobil düzeltmeler: Manevi'de taşma; Maddi'de dar ekranda önce içerik; canlı görsellerde tuvale sığmayan yazı küçülür.
Gerekçe: Danışmanın isteği: sistemin tasarımsal ve organizasyonel eksikleri çıkarılsın, rapora dayanarak iyileştirmeler başlatılsın. Karar gerektiren öneriler (şema, süreç, iş bölümü) ayrıca soruldu.
Kim: danışman (Claude ile)

**K-038 · 2026-12-08 · Mucize kartları temaya göre gruplanır; çeşitler veçhe olur**
19. Mektup'taki mucizeler artık her misal ayrı kart olarak değil, temasına göre tek kartta toplanır (K-033'ün "her Misal bir kart" kuralının yerine). Kartın `vecheler` alanı mucizenin çeşitlerini taşır: her veçhede kısa ad, tek cümlelik öz, Risale'deki yerler (`yerler`: bölüm ve cümle kimliği) ve isteğe bağlı kendi teknoloji ufku. Bir misal birden çok veçheye girebilir. İlk uygulama: Dokuzuncu İşâret'in sekiz kartı `mucize.agac-mucizeleri` kartında dört veçhede toplandı (yerinden çıkıp gelmesi, konuşması, birleşip perde ve duvar olması, yol vermesi); eski sekiz kart silindi, ufukları ilgili veçhelere taşındı. Şemaya `vecheler` eklendi (`sema/mucize.schema.json`), şablon, doğrulayıcı, site ve slayt buna göre güncellendi. Aynı gün ana sayfanın çerçeve kutularında "Risale kanunu" adı "Risale" oldu ve "Bilimsel yasa" kutusu en sona alındı.
Gerekçe: Danışmanın isteği: ağaçla ilgili hadisler tek kartta toplansın, ağacın yerinden çıkıp yürümesi, konuşması gibi veçhelere ayrılsın.
Kim: danışman

**K-039 · 2026-12-08 · Mu'cizât-ı Ahmediye'nin tamamı tema kartlarına aktarıldı**
Ağaç kartında "yerinden çıkıp gelmesi", "birleşip perde ve duvar olması" ve "yol vermesi" tek veçhede ("Emre uyup hareket etmesi") birleşti; Onuncu İşâret'in kuru direği (hanîn-i cizi') metnin kendisi onu ağaç mucizesine bağladığı için ("o da ağaçtır; cinsi birdir") aynı karta üçüncü veçhe oldu. Mucize anlatan öteki İşâretler on yeni kartta: bereket (Yedinci Nükteli), su (Sekizinci), taş ve dağ (Onbirinci ve Onikinci), şifa (Onüçüncü), duâ (Ondördüncü), hayvanlar; ölüler, cinler ve melekler; korunma (Onbeşinci'nin üç şûbesi), gaybî haberler (Dördüncü–Altıncı Nükteli), irhâsât (Onaltıncı). Kart dışı kalanlar: Birinci–Üçüncü Nükteli (giriş ve mucizelerin türleri), Dördüncü Nükteli'nin esasları (gaybî haberlerin usulü), Yedinci'nin "Nükte-i Mühimme"si, Onyedinci (Zât'ın kendisi; danışman kararıyla kart yapılmadı), Onsekizinci (Kur'an; Yirmibeşinci Söz'e havale ediyor), Ondokuzuncu Nükteli (risaletin hülâsa delili). Öz, veçhe özü ve ufuk açıklaması tek kısa cümle; yerler sitede ve slaytta kısaltılır ("Misâl 1–3, 5"). Ölüler/cinler/melekler ile irhâsât kartlarının ufku zayıf, doğrulama notu düşüldü.
Gerekçe: Danışmanın isteği: üç veçheyi birleştir, izahı uzatma, çok özlü yap; Mu'cizât-ı Ahmediye'deki diğer mucizeleri de bu minvalde kartlara dönüştür.
Kim: danışman

**K-040 · 2026-12-08 · Önce kartlar, sonra bağlantılar; bütün bağlantılar kaldırıldı**
Çalışma iki faza ayrıldı: Faz 1'de Maddi ve Manevi kartların inşası tamamlanır, Faz 2'de düğümler arasındaki bağlantılar kurulur. O güne kadar kurulmuş 23 bağlantı (yasalar.yaml'da 2 `turetilir`, pilot-mr.yaml'da 3, kopruler.yaml'da 16) silindi; dosyalar başlık yorumlarıyla boş duruyor. Doğrulayıcı yalnız yorumdan oluşan bağlantı dosyasını boş liste sayıyor; Durum sayfası bağlantı yokken aşamanın açılmadığını söylüyor. Bağlantı önerileri (`notlar/baglanti-onerileri.md`, A–D) ve keşif adayları Faz 2 için bekliyor.
Gerekçe: Danışmanın kararı: Maddi ve Manevi kartlar henüz yeterli düzeyde inşa olmadı; ilişkiler kısmına kartlar tamamlanınca geçilecek.
Kim: danışman

**K-041 · 2026-12-08 · Hakemler**
Bilim alanının hakemi öğrenci; ilahiyat, Risale ve bilim alanlarının hakemi danışman. Kart onayları ve Faz 2'deki bağlantı onayları (K-006) bunlardan gelir.
Gerekçe: Sistem incelemesinin (K-037) yedinci karar bekleyen konusu.
Kim: danışman

**K-042 · 2026-12-08 · Tefsir eserleri: Risale-i Nur ve Râzî**
Ayet kartındaki "en az iki tefsir" için temel tefsir Risale-i Nur'dur (eklentide `find_ayah`, bağlamında okuma, `cite`; Risale ayete değinmiyorsa not bunu söyler), ikincisi Fahreddin er-Râzî, Mefâtîhu'l-gayb (quran.ai `ar-alrazi`). 31 ayet kartındaki boş tefsir yer tutucuları (Taberî, Râzî, Elmalılı) bu ikisiyle değişti; şablon da öyle. Risale notunda cümle kimliğini taşıyacak alan notlar yazılmaya başlarken konuşulacak (şema).
Gerekçe: Danışmanın kararı; projenin çerçevesi (K-008) Risale-i Nur'u Kur'an'ın kâinatla ilişkisini açan tefsir olarak alıyor.
Kim: danışman

**K-043 · 2026-12-08 · Risale'de yer bilgisi: e-Risale cümle kimliği yeter**
Kartlarda Risale'nin yer bilgisi e-Risale cümle kimliğidir (`metin_id`); basılı sayfa ve baskı istenmez. Doğrulayıcı onay için baskı yerine cümle kimliği arıyor; kartlardaki "sayfa numarası basılı bir baskıyla eşleştirilecek" notları (25 kart) kapandı. `sayfa` alanı isteğe bağlı kaldı.
Gerekçe: Sistem incelemesinin (K-037) dördüncü karar bekleyen konusu; cümle kimliği değişmez ve yeniden doğrulanabilir (K-016).
Kim: danışman

**K-044 · 2026-12-08 · Tefsir yalnız Risale-i Nur**
Ayet kartlarında tefsir yalnız Risale-i Nur'dur; K-042'deki Râzî kaldırıldı. Kart incelemeye gitmeden en az bir Risale tefsir notu dolu olmalı (doğrulayıcı); not, Risale'nin ayeti anlattığı yerin kısa ve sadık özeti ve o yerin cümle kimliğidir (`tefsir_notlari[].metin_id`, ayet şemasına eklendi). Ayeti birkaç yerde anlatıyorsa her yer ayrı not olur; değinmiyorsa not bunu söyler. 31 ayet kartının yer tutucuları ve "tefsirlerle karşılaştırılacak" doğrulama notları buna göre değişti.
Gerekçe: Danışmanın kararı: Külliyat zaten çok geniş; onu başka tefsirlerle daha da genişletmeye gerek yok.
Kim: danışman

**K-046 · 2026-12-08 · Hadis kart türü**
Yeni kart türü `hadis` (`sema/hadis.schema.json`, `sablonlar/yeni-hadis.yaml`, `kartlar/hadis/`): Risale'nin açıkladığı hadis. Kartta kısa ad, tek cümlelik öz (Risale'nin açıklaması), Risale'deki yeri, e-Risale dipnotundaki kaynak gösterimi ve varsa sunnah.com kimliği bulunur; hadis metni yazılmaz, sıhhat hükmü verilmez (K-024). Site (Manevi'de "Hadisler" bölümü, ana sayfada düğme), slaytlar, keşif ve veritabanı yeni türü tanıyor. Slaytlarda mucize bölümünün başlığı "Hadisler"den "Mucizeler"e döndü; "Hadisler" artık hadis kartlarının bölümüdür.
Gerekçe: Danışmanın onayladığı plan: Risale'de ele alınan ayetler ve hadisler kartlara dönüştürülecek.
Kim: danışman

**K-047 · 2026-12-08 · Ayrı mucize türü kalktı: rivayetler Hadisler'de, Kur'an'dakiler "Mucizeler" kartında**
Mucize kart türü kaldırıldı (şema, şablon, doğrulayıcı, site, slaytlar, keşif, veritabanı). Ondokuzuncu Mektûb'un on bir tema kartı `kartlar/hadis/` altına taşındı (`hadis.agaclar`, `hadis.su`...; adlar kısa konu adı oldu); hadis şemasına `vecheler` ve `kuran_atiflari` eklendi. Kur'an'ın andığı peygamber mucizeleri Ayetler altında tek bir derleme kartında toplanır: `ayet.mucizeler` ("Mucizeler"); her veçhe kendi ayetleri (`ayet_yerleri`) ve Risale tefsir notuyla. Ayet şeması derleme kartına izin veriyor (kendi `sure`/`ayetler`/`yapi` alanı olmaz). İlk veçhe Hz. Süleyman'ın rüzgârla yolculuğu (Sebe 12; Yirminci Söz'ün İkinci Makamı); Enbiyâ 81 Risale'de geçmediği için alınmadı. Teknoloji ufku alanı kaldırıldı; `ufuk_gosterir` bağlantı türü de kalktı, `anlatir` artık ayet → hadis, `adeti_asar` hadis ya da ayet → yasa. Slaytlardan mucize bölümü ve ufuk bandı çıktı; slayt sistemi duruyor. "Mucize" kelimesi etkin dosyalardan çıkarıldı; yalnız "Mucizeler" kartının kendisi, Risale'nin kendi başlıkları (Mu'cizât-ı Ahmediye) ve bu günlüğün eski kayıtları kaldı.
Gerekçe: Danışmanın kararı: 19. Mektup'taki rivayetlerin tamamı hadis olduğu için Hadis başlığında toplanmalı; Kur'an'da anılan mucizeler ayet olarak Ayetler altında bir kartta durmalı.
Kim: danışman

**K-048 · 2026-12-08 · Kart ölçütü: maddi dayanak**
Manevi kanatta yalnız maddi dayanağı olan bilgi kart olur: ayet ve hadislerin vurguladığı fiziksel olgular, müşahhas örnekler ve maddi temsillerin dayandığı hakikatler. Maddi bir dayanağı olmayan manevi ayet ya da hadis bilgisi kart yapılmaz. Buna göre silinenler: ayet kartları Fâtiha 5, Bakara 3, Bakara 21, Nahl 128; hadis kartları `rahman-suretinde-insan`, `namaz-dinin-diregi` (silinen ayetlerin önbellekteki Arapça metni ve meali de çıkarıldı). Manevi'deki "Diğer" ayet grubunun adı "RisoNur" oldu: Risale'de tefsir edilen ayetler. Fâtiha 1 (Besmele) ayet kartı onaylandı.
Gerekçe: Danışmanın kararı: amaç, ayet, hadis ve Risalelerde vurgu yapılan fiziksel olguları, müşahhas örnekleri ve maddi temsillerin dayandığı hakikatleri düğümlerde toplamak.
Kim: danışman

**K-049 · 2026-12-08 · Olgu: hakikat ile yasa arasında köprü düğümü**
Kur'an, hadis ve Risale-i Nur'da yer alan maddi olgular, dayandıkları manevi hakikatlerle bilimsel yasalar arasında köprüdür. Olgu ayrı bir düğümdür: `olgular/olgular.yaml` sözlüğünde bir kez tanımlanır (kimlik, iki dilli ad, tek cümlelik tarafsız tanım, bilim kanadının alanları, durum; şema `sema/olgu.schema.json`). Ayet ve hadis kartları `olgular` alanıyla olguya atıf yapar: ayette Arapça kelimeler (`arapca`, vurgu biçiminde), hadiste cümle kimliği (`metin_id`); hadis tema kartında ve derleme ayet kartında atıf veçhede de durabilir. Hadislerdeki hârika hâdiselerde olgu, hâdisenin aştığı olağan işleyiştir (ör. su kaynaktan akar). Sitede yeni **Olgular** sayfası (her olgu, onu anan kartlar, Faz 2'de yasası), kartlarda "Olgular" satırı, ilişki haritasında olgu düğümleri; veritabanında `olgu` düğümleri ve `dugum_olgu` tablosu. Faz 2'de olgudan yasaya bağ kurulur (tür adı o zaman kararlaştırılacak). Olgu adları, tanımları ve eşlemeler ekip okumasıdır (durum taslak).
Gerekçe: Danışmanın kararı: maddi olgular, dayandıkları manevi hakikatlerle bilimsel maddi yasalar arasında bir köprü olacak.
Kim: danışman

**K-050 · 2026-12-08 · Maddi olgusu olmayan kartlar silindi**
K-048 ve K-049'a göre olgu atfı olmayan kartlar silindi: ayet Kalem 1-2, Lokmân 28, Mürselât 1-7, Nâziât 1-5, Sâffât 1-4 (önbellekteki Arapça metin ve meal de çıkarıldı); hadis Gaybî haberler, Ölüler-cinler-melekler. Risale'nin itaat sırrında andığı, donarken demiri parçalayan su (Yirmidokuzuncu Söz, Altıncı Temsîl) olgu sözlüğüne eklendi (`suyun-donarken-genlesmesi`). Bilim kanadındaki `yasa.suyun-donarken-genlesmesi` kartı Faz 2'de bu olgunun yasa ucudur.
Gerekçe: Danışmanın kararı: maddi dayanağı olmayan kart tutulmaz.
Kim: danışman

**K-051 · 2026-12-08 · Olgunun özelliği ve rolü**
Faz 2'de olgudan yasaya bağ, olgunun adıyla değil, metnin olguda vurguladığı özellikle kurulur. Bu yüzden her olgu atfına `ozellik` (metnin olguda vurguladığı özellik, kısa, ekip sözüyle) ve `rol` alanı eklendi; `rol: dayanak` hakikatin olgunun işleyişine dayandığını (ör. donan suyun demiri parçalaması, Güneş'in her damlada görünmesi), `rol: ornek` olgunun benzetme ya da örnek olarak geçtiğini söyler. Şema: `ortak.schema.json` (`olgu_ozelligi`, `olgu_rolu`); veritabanında `dugum_olgu`'ya `ozellik` ve `rol` sütunları; Olgular sayfası her yerin özelliğini ve rolünü gösterir.
Gerekçe: Danışmanın kararı: manevi tarafta birikenlerin ileride maddi yasalarla münasebetleri aranacak; bağın taşıyıcısı olgunun vurgulanan özelliğidir.
Kim: danışman

**K-052 · 2026-12-08 · Ana sayfada Çizge ve keşif kaldırıldı**
Ana sayfadaki "Çizge ve keşif" kutuları (Kavramlar, Bağlantılar, Keşif adayı ve Tanzil sayısı) Faz 1 boyunca kaldırıldı; İlişki haritası, Durum ve Veritabanı sayfaları duruyor, kavram sözlüğü ve keşif araçları değişmedi.
Gerekçe: Danışmanın kararı: şu anda manevi kısmın inşasına odaklanılıyor; bağlantı ve keşif Faz 2'nin işi.
Kim: danışman

**K-053 · 2026-12-08 · Esmâ temel katman: her olgu bir isme dayanır**
Kâinattaki her olgu bir isme dayanır; Risale bunu açıkça söyler: herbir şeyin hakikati bir isme ya da çok isme dayanır (Otuzikinci Söz, Üçüncü Mevkıf). Esmâ projenin en temel katmanıdır: **Esmâ → olgu**, sonra **manevi hakikat ← olgu → bilimsel yasa**. (1) Yeni isim sözlüğü `esmalar/esmalar.yaml` (şema `sema/esma.schema.json`): kimlik, iki dilli ad, durum; Risale'nin bir fenni o isme dayandırdığı yerler `fen` alanında (Hakîm → hikmet, Şâfî → tıp, Mukaddir ve Adl → hendese; Yirminci Söz'ün İkinci Makamı, Otuzikinci Söz). (2) Her olgu atfına metnin **o bağlamda kendisinin andığı** isim yazılır: `esma: [{isimler: [...], ifade, metin_id}]` (ifade metinden birebir) ya da `{isimler, meal, arapca}` (ayet; meal sözü kartın Diyanet mealinde, kelimeler kartın ayet aralığında); bağlam önce cümle, sonra paragraf, sonra bölümdür (ör. Yirmidokuzuncu Söz Üçüncü Esâs'taki "bir Kadîr ki" o esâsın temsillerini kuşatır). İsim türevle anılıyorsa (Rahmâniye, Ehadiyet, Rubûbiyet, İlâhî) kökü yazılır; Zülcelâl → Celîl, Zülcemâl → Cemîl; isimlere bölüş ekip okumasıdır. (3) Metin o bağlamda bir isim anmıyorsa isim tahminle yazılmaz: `esma_notu: isim bağlamda anılmıyor`. Özellikler de bağlamdan yeniden okundu ve dayandığı ismi yansıtacak biçimde yazıldı; her atfa `rol` yazıldı. Bütün Risale ifadeleri eklentinin `cite` aracıyla doğrulandı. Veritabanında `esma.<kimlik>` düğümleri, `esma_atif` (isim, olgu, kart, ifade, kaynak) ve `esma_fen` tabloları; sitede yeni **Esmâ** sayfası (her isim, Risale'nin ona dayandırdığı fen ve ona dayanan olgular), ana sayfada köprünün üstünde "Esmâ · temel" kutusu, Olgular sayfasında her yerin yanında ismi, ilişki haritasında isim düğümleri (yıldız) ve isim → olgu kenarları; Durum sayfası Esmâ'sı işlenmemiş atıfları sayar.
Gerekçe: Danışmanın kararı: kâinattaki her olgu, her görünen hakikat temelde bir Esmâ'ül-Hüsnâ'ya dayanır; en doğru ve sarsılmaz hakikatler Esmâ'dır; bağlamı gözetmeyen olgu çıkarımı sağlıklı değildir.
Kim: danışman

**K-054 · 2026-12-08 · Esmâ Cevşenü'l-Kebîr'den öğrenilir**
İsim katmanının kaynağı Cevşenü'l-Kebîr'dir. Risale bu münâcâtı binbir isimle Hâlık'ı emsalsiz bir tarzda tavsif ve tarif eden dua olarak anar (Şuâlar, Onbeşinci Şuâ) ve müellifin onu kendine üstad edip her gün okuduğunu söyler (Sikke-i Tasdîk-i Gaybî). Cevşen eklentide var (Hizbü Envâri'l-Hakāik › Cevşenü'l-Kebîr; metin risaleoku.com); 100 babın tamamı okundu. (1) İsim sözlüğündeki her isim Cevşen'deki yerine dayanır: `cevsen: {bab, metin_id, ifade}`; ifade ismin geçtiği yerdir, Cevşen ismi yalnız fiille anıyorsa o fiilin geçtiği yer (Mürsil: rüzgârları gönderen; Müsahhir: Güneş'i ve Ay'ı musahhar kılan). Yalın geçmeyen isimler `not`ta söylenir (Hak: "yâ Ehakk"; Adl: "Âdil"). Kadîr'in yeri "yâ Kadîr" (68. bab). (2) Cevşen bir olguyu ya da öznesini kendi kelimesiyle anıyorsa bu ifade olgu sözlüğünde olgunun `cevsen` listesine yazılır: `{isimler, bab, metin_id, ifade}` (ör. tohumun filizlenmesi: "yâ Fâlika'l-habb", 20. bab; yer, dağlar, Güneş, Ay: "yâ men ceale…", 67. bab; gece-gündüz: "yâ men yukallibu'l-leyle ve'n-nehâr", 61. bab). İfade fiil kalıbındaysa isim o fiilin ism-i fâilidir (ceale → Câil); eşleme ekip okumasıdır. 32 olguya 40 ifade yazıldı; Cevşen'de olgunun kendi kelimesi geçmeyen olgulara ifade yazılmadı (tahmin edilmedi). 17 yeni isim sözlüğe eklendi (Bedî', Râfi', Câil, Mukallib, Münşi', Münzil, Fâlik, Musavvir, Mülevvin, Mükevvir, Muhavvil, Hayy, Hamîd, Münevvir, Mürsil, Müsahhir, Muhyî); sözlükte 43 isim, hepsinin Cevşen yeri var. Bağlam katmanı (K-053) değişmedi: metnin o yerde andığı isim yine atıfta durur; "isim bağlamda anılmıyor" notu da kalır, olgunun ismi artık Cevşen satırından görünür. Bütün Arapça ifadeler eklentiden birebir alındı ve `cite` ile doğrulandı. Doğrulayıcı bab numarasını cümle kimliğinden hesaplayıp denetler (`ortak.cevsen_babi`); veritabanında `esma_cevsen` tablosu; Esmâ sayfasında her ismin Cevşen yeri ve Cevşen'de birlikte anıldığı olgular, Olgular sayfasında her olgunun Cevşen satırı, haritada bu kenarlar; Durum sayfası hiçbir katmanda ismi yazılmamış olguları sayar (5: tatlı ve acı su, kuru toprağın suyla canlanması, gemilerin yüzmesi, süt, deve).
Gerekçe: Danışmanın sözü: Esmâ'ül-Hüsnâ en iyi Cevşenü'l-Kebîr'den öğrenilir.
Kim: danışman

**K-055 · 2026-12-08 · Cevşen eşlemesinin ölçütü: olguda görünen iş**
K-054'te Cevşen ifadesi yalnız olgunun kelimesi Cevşen'de geçiyorsa yazılmıştı; bu ölçüt dardı: bahardaki canlanma Muhyî'ye bağlanmış, kuru toprağın suyla canlanması bağlanmamıştı. Ölçüt: Cevşen olguyu **ya da olguda görünen işi (fiili)** anıyorsa o ifade ve çağırdığı isim yazılır (canlanma → ihyâ → Muhyî, Hayy). Bu ölçütle yedi olguya dokuz ifade eklendi: kuru toprağın suyla canlanması (90. babda yan yana: yağmuru yalnız O indirir, ölüyü yalnız O diriltir → Münzil, Muhyî; 69. bab: ölüleri dirilten Hayy), donarken genleşen su (her şey kudretine teslim → Kadîr), Yerküre'nin hareketi (yeri karargâh kılan → Câil), hayvan davranışı (takdir edip yol gösteren → Mukaddir, Hâdî), annelerin şefkati (şefkatlisi olmayanın Şefîk'i), güneşin aksi ve aynalarda aks (nuru nurlandıran → Münevvir). İki yeni isim: Hâdî, Şefîk (sözlükte 45 isim). Hiçbir katmanda ismi yazılmamış 4 olgu kaldı (tatlı ve acı su, gemilerin yüzmesi, süt, deve). Danışman K-054'ün gözden geçirilecek okumalarını uygun buldu: fiil kalıbında ism-i fâil (Câil, Mürsil, Müsahhir), Hak → "yâ Ehakk", Adl → "Âdil", ses → Hamîd, terazi ve denge → "her şeye bir kadr kılan", renk olguları → Mülevvin, Cevşen metninin kaynağı risaleoku.com.
Gerekçe: Danışmanın düzeltmesi: kuru toprağın suyla canlanması Muhyî ve Hayy isimlerine dayanır; eşleme kelimeye değil olgudaki işe bakmalı.
Kim: danışman

**K-056 · 2026-12-08 · İsmi kalmamış dört olgunun ismi**
Hiçbir katmanda ismi yazılmamış dört olgunun ismini danışman okudu: devenin yaratılması → Hâlık; süt → Rezzâk; gemilerin yüzmesi → Kadîr (her şeye gücü yeten); tatlı ve tuzlu su → Hâlık. Her biri olgu sözlüğünde, Cevşen'in o ismi "her şey" üzerinden andığı ifadeyle yazıldı: "yâ men hüve hâlıku külli şey'" (16. bab), "yâ râzıka külli merzûk" (10. bab), "yâ men hüve alâ külli şey'in kadîr" (78. bab); satırın yanında "isim danışmanın okuması" notu var. Artık 57 olgunun hepsi en az bir isme dayanıyor.
Gerekçe: Danışmanın okuması; her olgu bir isme dayanır (K-053).
Kim: danışman

**K-057 · 2026-12-08 · Özellik, rol ve isim zorunlu**
Bütün olgu atıflarında özellik, rol ve Esmâ dolduğu için şemada zorunlu oldu: kart atfında `ozellik` ve `rol` gerekli; Esmâ'dan ya isim (`esma`) ya da `esma_notu: isim bağlamda anılmıyor` yazılır, ikisinden tam olarak biri (`sema/ortak.schema.json`, `olgu_atiflari`). Doğrulayıcının bu iki uyarısı şema hatasına dönüştü ("'esma' ya da 'esma_notu' alanlarından tam olarak biri yazılmalı"). Esmâ sayfasında her ismin durumu (taslak, onaylı) görünür.
Gerekçe: Danışmanın kararı; köprünün taşıyıcısı olan alanlar eksik kalmasın.
Kim: danışman

**K-058 · 2026-12-08 · Cevşen ifadesi ismin manasını çağrıştırmalı; "Câil" kaldırıldı**
Esmâ sayfasında bazı isimlerin "Cevşen'de olguyla birlikte" ifadeleri ismin manasını çağrıştırmıyordu. Sebep: K-054'te "yâ men ceale…" ("…kılan") kalıbındaki dokuz ifadeye fiilin ism-i fâili olarak "Câil" yazılmıştı; "ceale" genel bir fiildir, ifadenin manası fiilde değil, kılınan şeydedir. Kural: isim, ifadede manayı taşıyan kelimeden okunur ve ifade o ismin manasını çağrıştırmalıdır; "ceale" (kılmak) gibi genel fiilden isim türetilmez. Manayı taşıyan fiil (yukallibu, yürsilu, yünezzilu, yuhyî, sahhara) ism-i fâile dönüşür (Mukallib, Mürsil, Münzil, Muhyî, Müsahhir). Uygulama: "Güneş'i kandil kılan" ve "Ay'ı nur kılan" → Münevvir; "her şeye bir kadr (ölçü) kılan" → Mukaddir. Yer, Yerküre'nin hareketi, dağlar, yıldızlar, erkek ve dişi, doğum ve nesil olgularındaki "ceale" ifadeleri çıkarıldı; yer ve Yerküre'nin hareketi bağlamdaki isimleriyle kaldı. "Câil" sözlükten çıkarıldı (44 isim). İsmi kalmayan dört olgu (dağlar, yıldızlar, erkek ve dişi, doğum ve nesil) danışmanın okumasını bekliyor.
Gerekçe: Danışmanın tespiti: bazı Cevşen ifadeleri altında yazıldıkları ismin manasını çağrıştırmıyor.
Kim: danışman

**K-059 · 2026-12-08 · "Kılan" ifadelerinin isimleri**
K-058 ile ismi kalmayan dört olgunun Cevşen ifadesindeki ismi danışman okudu: dağları kazık kılan (67. bab) → Kayyûm; gökte burçlar kılan (83. bab) → Bedî'; eşyayı çift kılan (67. bab) → Bârî; sudan beşer kılan (83. bab) → Hâlık. Bârî sözlüğe Cevşen'deki yeriyle girdi: "yâ Bârie'z-zerri ve'n-neseme" (79. bab); sözlükte 45 isim. Satırların yanında "isim danışmanın okuması" notu var. 57 olgunun hepsi yine en az bir isme dayanıyor.
Gerekçe: Danışmanın okuması (K-058'in istediği karar).
Kim: danışman

**K-060 · 2026-12-08 · İsim sözlüğü onaylı**
Danışman (ilahiyat ve Risale hakemi, K-041) isim sözlüğündeki 45 ismin tamamını onayladı: adları, İngilizce karşılıkları, Cevşen'deki yerleri ve notları (`esmalar/esmalar.yaml`, `durum: onayli`). Olgu atıflarının ve olgu sözlüğünün durumu ayrıdır; onlar taslak kalır.
Gerekçe: Danışmanın onayı.
Kim: danışman

**K-061 · 2026-12-09 · Bilim alanları Risale'nin adını andığı fenlerle eşlendi**
Olguların sekiz bilim alanı yalnız Risale'nin adını andığı fenlerle eşlendi. Fenler isim sözlüğünün sonundaki `fenler` bölümünde (`esmalar/esmalar.yaml`): her fen için metnin o fenni bir isme dayandırdığı ya da o fennin bir ismi tanıttırdığı yerler (isimler, birebir ifade, cümle kimliği; `cite` ile doğrulandı) ve karşılık geldiği bilim alanları. İsimlerdeki eski `fen` alanı buraya taşındı. Fen-isim bağı metnindir; fen-alan eşlemesi ekip okumasıdır.
- Biyoloji → fenn-i tıb (Şâfî: Yirminci Söz, Otuzikinci Söz; Hakîm-i Zülcelâl: Onüçüncü Söz, Meyve'den Altıncı Mes'ele; Hakem: Otuzuncu Lem'a) ve fenn-i nebâtât ile fenn-i hayvanat (Vâhid, Ehad, Kadîr: Âyetü'l-Kübrâ).
- Yer ve uzay → kozmoğrafya (Hakîm-i Zülcelâl: Otuzuncu Lem'a; Kadîr-i Zülcelâl ve Rubûbiyet: Otuzüçüncü Söz, Altıncı Pencere).
- Mekanik ve mühendislik → fenn-i makine (Hakem: Otuzuncu Lem'a; "makine-i Rabbâniye": Onüçüncü Söz).
- Kimya → fenn-i kimya (Hakem: Otuzuncu Lem'a).
- Optik ve dalgalar, termodinamik, bilgi ve sinyal: Risale'de adı anılan bir fen bulunamadı; eşlenmedi.
Hikmet (Hakîm) ve hendese (Adl, Mukaddir) fen olarak kayıtlı, sekiz alandan birine eşlenmedi. Yeni isim: Hakem (Cevşen'de fiille: "yâ men hakeme bi-tedbîrih", 81. bab); danışman onayladı (2026-12-09), sözlükteki 46 ismin hepsi onaylı. Veritabanında `fen_alan` tablosu; Maddi sayfasında "Bilim alanları ve Risale'nin fenleri" listesi, Esmâ sayfasında her ismin fenleri ve alanları.
Gerekçe: Danışmanın isteği; isim → olgu → yasa → fen → isim halkasının Risale'deki dayanağı.
Kim: danışman

**K-062 · 2026-12-09 · sunnah.com kimlikleri anahtarı beklemez; tema kartında misâl başına yazılır**
Tema kartlarında (K-038, K-047) sunnah.com kimliği misâl yerine yazılır: `vecheler[].yerler[]: {bolum, metin_id, sunnah: [bukhari:3572, muslim:2279c]}`. Kimlik API anahtarı olmadan bulunur: sunnah.com sayfası açılır, ravi ve hâdise (yer, kişi sayısı, olay) Risale'nin misâliyle karşılaştırılır; numara sayfanın "Reference" satırından harf ekiyle alınır (ör. `muslim:2279c`). Uyuşmayan ya da kimlik biçimi belirsiz kayıt (birleşik "Sahih Muslim 3006-3014", Muvatta'nın "Book 9, Hadith 2" gibi) yazılmaz, doğrulama notu düşülür. Metin, bab ve dereceler yine yalnız `hadis_al.py` ile gelir (K-024); sıhhat hükmü verilmez. İlk kart Su oldu (13 kimlik); danışman yöntemi uygun buldu (2026-12-09) ve dokuz tema kartının hepsi dolduruldu: 66 tekil kimlik (Buhârî, Müslim, Tirmizî, Ebû Dâvûd, İbn Mâce). Mişkâtü'l-Mesâbîh gibi sonraki derlemelerin kimlikleri yazılmaz; yalnız oradan bulunan rivayet kimliksiz kalır (danışman, 2026-12-09). Kimlik yazılmayan misâller ve uyuşmayan ayrıntılar her kartın doğrulama notlarında.
Gerekçe: Danışmanın isteği ("Kimlikler anahtarı beklemesin"); misâl başına kimlik, hangi rivayetin hangi misâli taşıdığını gösterir.
Kim: danışman

**K-063 · 2026-12-10 · Risale-i Nur Külliyat sırasıyla dizilir**
Manevi sayfasının Risale-i Nur bölümü eser başlıkları altında, Külliyat'taki yerlerine göre dizilir: önce eser (Sözler, Mektubat, Lem'alar, Şualar, Mesnevî-i Nuriye, İşaratü'l-İ'caz, Lâhikalar, Tarihçe…), sonra bölümler kitap sırasıyla (`ortak.risale_sirasi`).
Gerekçe: Danışmanın isteği: risonurdaki sıraya uygun dizilsin.
Kim: danışman

**K-064 · 2026-12-10 · Risale-i Nur merkezde: ayet ve hadiste Esmâ ve olgu Risale'den okunur**
Ayet ve hadis kartlarında olgu atıflarının ismi ve özelliği, Risale'nin o ayeti ya da hadisi anlattığı yerden okunur (`find_ayah` → bağlamında okuma → `cite`): isim Risale'deki birebir ifade ve cümle kimliğiyle yazılır (`{isimler, ifade, metin_id}`); ayetin meal sözünden okunan isimler bunlarla değiştirilir. Risale'nin ayeti anlattığı yer tefsir notu olarak da yazılır (K-044). Risale ayeti yalnız anıyor ve bir isim anmıyorsa bağlam kuralı (cümle → paragraf → bölüm) uygulanır; Risale ayete hiç değinmiyorsa not bunu söyler ve `esma_notu` kalır. Uygulama: 17 ayet kartına Risale tefsir notu yazıldı (Risale'nin anlattığı yeri yazılı kart 4'ten 21'e çıktı); 9 kartta Risale ayeti anmıyor (yalnız Hizbü'l-Kur'ân'da ya da hiç), not bunu söylüyor. Meal sözünden okunan bütün isimler kaldırıldı; bu yüzden yalnız Yâsîn 38'in mealinden gelen Azîz sözlükten çıktı (Risale bu ayeti anlattığı yerlerde Azîz demiyor). Asr ve Bürûc'u Risale cifirle bu asra bakan işaret olarak okuyor, maddi olguyu açıklamıyor; kartların kalması danışmanın kararına bırakıldı. Şems'in isimleri Onbirinci Söz taranınca yazılacak. Hadis tema kartlarında İşâret girişleri isim anmadığı için değişiklik yok. Aynı gün: Hafîz (Onuncu Söz, Cevşen bab 72) onaylandı; "îkazât-ı Sübhâniye"deki "Sübhâniye" isim olarak alınmaz.
Gerekçe: Danışmanın isteği ("Risale-i Nur'u merkeze almalısın; buna göre manevi esmaları ve maddi olguları belirlemelisin"; "Hafîz ok. Sübhâniye no.").
Kim: danışman

**K-067 · 2026-12-10 · Manevi çekirdekler: dört maksat**
Manevi çizgenin çekirdekleri, Risale'nin kendi sayışıyla Kur'an'ın dört asıl maksadıdır: Tevhid, Nübüvvet, Haşir, Adâlet ile İbâdet (İşârâtü'l-İ'câz, Sûre-i Fâtiha; Türkçesi tercüme). Kapalı sözlük `maksadlar/maksadlar.yaml` (şema `sema/maksad.schema.json`): her maksadın metindeki yeri ve anış sözleri (tevhid: tevhid, vahd, vâhid, ehadiyet, ehad-i; nübüvvet: nübüvvet, risalet, peygamber, resûl; haşir: haşir, haşr, âhiret, kıyamet; adâlet ile ibâdet: adâlet, ibâdet, ubûdiyet, namaz, kulluk). Risale'nin bölümü maksada metnin andığı birebir ifade ve cümle kimliğiyle bağlanır ya da `maksad_notu: maksat bağlamda anılmıyor` yazılır; ifade maksadın anış sözlerinden biriyle başlayan bir kelime içermeli (doğrulayıcı). Maksat bağlamdan okunur: cümle, paragraf, bölüm. Sözlük iki kattan fazla olmaz; ikinci kat (`ust`, ör. namaz → adâlet ile ibâdet) yalnız birkaç bölüm ihtiyaç duyunca ve danışman kararıyla açılır; bölümün kendi kavramları maksat olmaz. Veritabanında `maksad.<kimlik>` düğümleri ve `maksad_ust`; sitede Maksatlar sayfası, ana sayfada Esmâ'nın yanında "Maksatlar · çekirdek", ilişki haritasında altıgen düğümler. Olgu manevi kaydın şartı değil, bilime köprüsüdür. Akli köprüler (Üçüncü Söz'ün ihtimal hesabı, Dördüncü Söz'ün piyango karşılaştırması) Faz 2 notlarında.
Gerekçe: Danışmanın gözlemi: saf maddi olgu aranırsa esere haksızlık edilir; asıl kıymetli çıkarımlar manevidir, ama her manevi bilgi düğüm olursa çizge yönetilemez. Kur'an eserlerden ve fiillerden Esmâ'yı çıkarır ya da haşir ve tevhid gibi bir maksad-ı asliyeyi ispat eder (Sözler, Yirmibeşinci Söz, İkinci Şu'le, İkinci Nur); proje bu iki çıkışı Esmâ katmanı ve maksad sözlüğüyle kurar. Çekirdekleri metnin kendi sayışından almak yapıyı keyfî büyümeye kapatır.
Kim: danışman, uygulama Claude; anış sözleri danışman incelemesini bekliyor

**K-068 · 2026-12-10 · Maksad sözlüğünün ikinci katı: namaz**
"Adâlet ile İbâdet" maksadının altına ikinci kat düğümü olarak namaz açıldı (`maksadlar/maksadlar.yaml`, `ust: adalet-ibadet`, anış sözü "namaz"). Dayanak: Dokuzuncu Söz, Üçüncü Nükte (namaz bütün ibadet çeşitlerini içine alan nurlu bir fihristtir). Sitede ikinci kat, bağlı olduğu maksadın ardından içeri girintili gösterilir; ilişki haritasında üst maksada bağlanır.
Gerekçe: Namaz birçok bölümde (Dördüncü, Beşinci, Dokuzuncu Söz ve Onbeşinci Şuâ) maksat olarak anılıyor; K-067'nin ikinci kat şartı sağlandı.
Kim: danışman (karar), uygulama Claude

**K-069 · 2026-12-10 · Ayet ve hadis kartı Risale merkezli (K-048'in yerine); kalıp taraması bırakıldı**
K-048'in ayet ve hadis için "maddi dayanak" ölçütü kaldırıldı. Yeni ölçüt: ayet ya da hadis kartı yalnız Risale-i Nur'un kendisinin açıkladığı (tefsir ettiği, anlattığı) ayet ya da hadis için açılır; Risale'nin geçerken andığı ayet ve hadis için kart açılmaz. Olgu kartın şartı değil, köprüsüdür (K-067 ile aynı). Ayet kartını ayrıca anlamlı kılan iki şey: Arapça kelime düzeyinde olgu vurgusu (Faz 2'de ayet → olgu → yasa bağının en ince yolu) ve Risale'nin aynı ayeti birkaç yerde açıklaması (kart o yerlerin buluştuğu düğüm). Hadiste Mu'cizât-ı Ahmediye tema kartları zaten Risale merkezlidir, kalır. Kalıp taraması (tefekkür, akıl, nazar, kasem; tezekkür, tedebbür, "e lem yerav" gibi toplanmayan kalıplar; Quranic Arabic Corpus ile denetim) bırakıldı; mevcut ayet kartlarının `konu` etiketleri gruplama için kalır. Risale'nin anmadığı dokuz ayet kartı `ayet_cikar.py` ile çıkarıldı: Âdiyât 1-6, Beled 1-4, Duhâ 1-3, İnşikâk 16-19, Müddessir 32-35, Secde 27, Târık 1-4, Târık 11-14, Zâriyât 7-9 (ayet kartı 31'den 22'ye); yalnız bu kartlarda anılan iki olgu (kıvılcım saçılması, kuru toprağın suyla canlanması) sözlükten çıktı (70'ten 68'e; Cevşen isimleri başka olgularda anıldığı için isim sözlüğü değişmedi). Asr ve Bürûc'u Risale açıklıyor; yeni ölçütle kart olarak kalırlar (maddi dayanaklarının olmaması artık çıkarma gerekçesi değildir).
Gerekçe: Danışmanın kararı: her şey Risale merkezli ele alınır; ayet ya da hadis kartı yalnız Risale'nin açıkladığı yerde anlam taşır.
Kim: danışman (karar), uygulama Claude

**K-070 · 2026-12-10 · Hafif ayet kartı ve kısa kayıt**
1. **Hafif ayet kartı.** Ayet kartı yalnız Risale'nin bir bölümü o ayetle açıldığında ya da ayeti açıkça tefsir ettiğinde açılır; bir suâlin ya da delilin içinde geçen ayet için açılmaz. Kartta tefsir notu ve vurgu olur; olgular Risale'nin o yerinin çizgesindedir, ayet kartında tekrar edilmez. Site, tefsir notunun cümle aralığıyla örtüşen çizgeyi gösterir (`ortak.araliklar_ortusur`; saklanan bir bağlantı değil, her derlemede cümle kimliklerinden çıkarılır). Bu ölçütle `ayet.nahl.77` çıkarıldı (Onuncu Söz'ün Zeyli, Üçüncü Parça'nın suâlinde geçiyor).
2. **Kısa kayıt.** CLAUDE.md'deki "Mevcut durum" sayıları her değişiklikte güncellenmez; sayıların tek kaynağı Durum sayfasıdır.
Gerekçe: Danışmanın gözlemi: çalışma çok ayrıntılı gidiyor, azıcık hızlanmalı; ayet kartında olguların tekrarı ve kayıt işi zaman alıyordu.
Kim: danışman, uygulama Claude

**K-072 · 2026-12-20 · Çizge: her bölüm, metnin kendi düzeniyle bir çizge**
Risale kanadının asıl kaydı bölüm başına bir **çizge** olur: bölümün aktarmak istediği öz mana, öz temsil ve öz olgular bir düğüm ağacında (`cizgeler/<eser>/<no>.yaml`, şema `sema/cizge.schema.json`, şablon `sablonlar/yeni-cizge.yaml`). İlk üç çizge: Birinci, İkinci ve Onuncu Söz (`cizgeler/sozler/01.yaml`, `02.yaml`, `10.yaml`).
1. **Kalıp hazır konmaz.** Kolları metin kendisi ilan eder (Birinci Söz: "tükenmez bir kuvvet, bitmez bir bereket"; Onuncu Söz: On iki Sûret'e karşılık On iki Hakikat ve Mukaddime); her kolda metnin akışı izlenir. Metinde olmayan halka çizilmez.
2. **İçerik metne bağlı, tertip ekibin.** Her düğüm dayandığı cümlelerin kimliğini taşır (`metin_id`, tek kimlik, aralık ya da liste); bir cümle iki düğüme bölünmez. Etiketler ekip sözüyle kısa özdür, alıntı değildir. Sıralama, gruplama, eşleştirme ve tertip ekibindir ve ayrıca işaretlenmez (danışman: "Fiat sırası"nı başta–ortada–sonda dizmek metne sadakattir).
3. **Kapalı düğüm türleri:** hakikat, temsil, çözüm, olgu, ister (sıfatın gerektirdiği), eksik (dünyada tamamlanmayış), netice, şahit, vazife, soru, not. Esmâ metindeki adıyla düğümün `esma` alanında; maksat çizgenin `maksad` alanında (birebir ifade, anış sözü, K-067) ve gösterileceği düğümle. Tevhidin anış sözlerine Ehad ismi için "ehad" eklendi (Birinci Söz, "Ehad, Samed’in").
4. **Olgu Faz 2'nin kapısıdır.** Olgu düğümü metnin vurguladığı özelliği (`ozellik`, K-051) ve varsa olgu sözlüğündeki kimliği (`olgu`) taşır; yasaya bağ olgu düğümünden kurulacak. Hâşiyeler de okunur: Onuncu Söz'de rızık, şefkat, diken, elma ve harâret olguları hâşiyelerden geldi.
5. **Gösterim:** `duzen` yalnız gösterimi seçer: `sutunlar` (yan yana kollar), `secmeli` (iki katlı: düğmeyle açılan kapılar), `akis` (yatay akış; `konum: alt` olanlar altta), `karsilastirma` (aynı olgunun nazarlara göre okunuşu; İkinci Söz), `ic` (kutunun içinde satırlar). `karsilik` bir düğümün metindeki karşılığını ve eşlemeyi kimin kurduğunu tutar (Onuncu Söz'de Sûret 5 ve 12 metnin kendisi, 7, 9, 10 hâşiye, ötekiler ekip); sitede yalnız ad görünür.
6. **Çalışma düzeni:** bölüm baştan sona okunur; çizge önce danışmana gösterilir, onaydan sonra dosyaya yazılır; bütün kimlikler eklentiyle denetlenir (ilk üç çizgede 220 kimlik, hepsi bulundu).
Doğrulayıcı: şema; dosya adı = kimlik; düğüm kimlikleri tekil; üst, girdi, grup, nazar ve olgu tanımlı; ağaçta döngü yok; bütün cümle kimlikleri çizgenin bölümünde; maksat ifadesi anış sözünü içerir. Veritabanı ve site: K-073.
Gerekçe: Danışmanın gözlemi: öz mana dağılmamalı; tekrar ve gereksiz büyüme güzelliği kaybettirir. Metnin kendi düzeniyle çizilen çizge sezgisel algıyı daha iyi kuruyor ("Çizge hakika olmuş"). Faz 2'de olgu düğümlerinden yasalara bağ kurulacak.
Kim: danışman (karar, okuma ölçüleri, üç çizgenin onayı), okuma ve uygulama Claude

**K-073 · 2026-12-20 · Sitede Risale-i Nur çizgelerle**
1. **Ayrı sekme yok, adı "çizge".** Çizgeler Manevi'nin Risale-i Nur bölümünde, eser başlığı altında Külliyat sırasıyla listelenir; Birinci Söz'e tıklayınca doğrudan çizgesi açılır (`manevi/sozler-01.html`; menüde Manevi seçili, başlıkta parantez içinde maksadı). "Öz çizge" adı kullanılmaz. Ana sayfada RisoNur sayısı çizge sayısıdır.
2. **Olgular, Esmâ ve Maksatlar sayfaları** Risale-i Nur'u çizgelerden okur (`cizge_olgu`, `cizge_esma`, `cizge_maksad`). Ayet kartında tefsir notunun cümle aralığıyla örtüşen "Çizgesi" gösterilir. Durum sayfası Sözler'in ilerlemesini (çizgesi olan Söz / 33) ve her çizgenin notlarını gösterir.
3. **Kapsam:** yalnız Sözler çizgeye çevrilir.
Veritabanında `cizge`, `cizge_dugum`, `cizge_olgu`, `cizge_esma`, `cizge_maksad`; `iliski` görünümü çizgenin maksat, olgu ve isim bağlarını da verir.
Gerekçe: Danışman: iki yapının yan yana görünmesi zihin karışıklığı oluşturur, arka tarafta dosya karmaşası olmamalı.
Kim: danışman (karar), uygulama Claude

**K-074 · 2026-12-24 · Risale-i Nur'da tek yapı çizge; eski kart sistemi kaldırıldı**
Sözler'in çizgeleri tamamlandı (33 Söz, Onuncu Söz'ün Zeyli, Birinci Söz'ün Lem'a kısmı). K-073'te kararlaştırıldığı gibi Risale-i Nur'un çizgelerden önceki kart sistemi bütünüyle kaldırıldı: kart dosyaları, şeması, şablonu, doğrulayıcı, veritabanı, site, slayt ve test kodları, olgu sözlüğündeki `yerler` alanı, notlardaki kayıtları. Kart türleri artık yasa, ayet ve hadistir. Yalnız o karttan kurulabilen iki bağlantı türü (`temsil_olarak_kullanir`, `tefsir_eder`) de kalktı; çizgeden kurulacak bağların türü Faz 2'de kararlaştırılır. Bu günlükte yalnız o kartlara ait kayıtlar silindi (K-032, K-035, K-045, K-065, K-066, K-071), ötekilerin kart kısımları çıkarıldı; numaralar yeniden kullanılmaz. Çizgeleme Sözler'le sınırlıdır: başka kitaba (Mektubat, Lem'alar…) geçilmez.
Gerekçe: Danışmanın isteği: Risale-i Nur'un tek kaydı çizge olsun, eski yapıdan iz kalmasın.
Kim: danışman (karar), uygulama Claude

**K-075 · 2026-12-25 · Yapı denetimi: gereksiz dosyalar kaldırıldı, Faz 2 hazırlığı ölçüldü**
Kaldırılanlar: (1) `notlar/ayet-derlemesi.md` (kalıp taraması K-069 ile bırakılmıştı; kalan kurallar K-012'de). (2) `notlar/sistem-incelemesi.md` (2026-12-08 tarihli; kararı bekleyen maddeleri `notlar/faz-2-hazirlik.md`'ye taşındı). (3) `baglantilar/pilot-mr.yaml` (pilot bitti; alanlar arası bütün bağlantılar `kopruler.yaml`'da). (4) `kaynaklar/erisale-adresleri.yaml` ve kodu (hiçbir sayfa kullanmıyordu). (5) `sablonlar/ana-sayfa.html` (slaytlardan siteye dönüş düğmesi; slaytlar K-030'dan beri sitede değil). (6) Kuran metni ve meal önbelleğinde kartı kalmayan 34 ayet. (7) Kullanılmayan kod ve stiller. Silinen notların son hâli `edc5a87` commit'inde duruyor. Faz 2 hazırlık denetimi, eksikler ve karar bekleyenler `notlar/faz-2-hazirlik.md` içinde.
Gerekçe: Danışmanın isteği: yapı denetlensin, gereksiz dosyalar silinsin, sonraki faza hazırlık yeniden kontrol edilsin.
Kim: danışman (istek), uygulama Claude

<!-- Yeni kayıtları buraya ekleyin -->
