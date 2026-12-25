# Karar günlüğü

Şema, sınıflandırma ve yöntemle ilgili her karar buraya, gerekçesiyle birlikte yazılır.
Biçim: numara, tarih, karar, gerekçe, kim.

Numaralar atlayabilir: kaldırılan yapılara ait kayıtlar günlükten çıkarılır (K-074, K-076). Ayet, hadis, meal, Cevşen
ve korpuslarla ilgili eski kayıtların son hâli `b45d40b` commit'indedir.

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

**K-005 · 2026-12-02 · Ad ve öz alanları iki dilli (tr zorunlu, en önerilir)**
Gerekçe: Uluslararası yayın için İngilizce gerekecek; sonradan eklemek çok zahmetli.
Kim: başlangıç paketi

**K-006 · 2026-12-02 · Yasa ile yasa dışı kart arasındaki bağlantıya iki hakem**
Gerekçe: Bu bağlantılar iki ayrı doğrulama dilini birleştirir; her iki alandan bir göz gerekir.
Kim: başlangıç paketi

**K-008 · 2026-12-03 · Birleştirici çerçeve: iki şeriat**
Kâinat kudretin, Kur'an kelâmın eseridir; ikisi aynı Zât'tandır, birbirini tefsir eder ve uyum içindedir. Bilimsel yasalar şeriat-ı fıtriyenin maddeleri olarak konumlanır (bkz. README, "Çerçeve").
Kim: danışman

**K-011 · 2026-12-04 · İş bölümü ve bağlantı dosyalarının ayrılması**
Öğrenci bilimsel yasaları (`kartlar/yasa/`) ve yasalar arası bağlantıları (`baglantilar/yasalar.yaml`) yürütür. Danışman ağırlıkla Kur'an, hadis ve Risale-i Nur kısmını ve alanlar arası bağlantıları (`baglantilar/pilot-mr.yaml`) yürütür; zaman zaman bilimsel kısımda da çalışır (yasa kartı, yasa-yasa bağlantısı, gözden geçirme). Kartın `sorumlu` alanı işi kimin yürüttüğünü gösterir. İki yasa-yasa bağlantısı `pilot-mr.yaml` dosyasından `yasalar.yaml` dosyasına taşındı; Mülk 3-4 kartının sorumlusu `danisman` yapıldı.
Gerekçe: Her dosyanın bir asıl sahibi olunca iki kişinin aynı dosyada çakışması azalır; danışmanın yasa alanına katkısı da `sorumlu` alanından izlenir.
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

**K-018 · 2026-12-06 · Slaytları GitHub derler**
`.github/workflows/slaytlar.yml`: her birleştirmede (main), her birleştirme isteğinde ve elle başlatıldığında kartlar denetlenir, slaytlar üretilir ve Quarto ile HTML'e derlenir. Çıktı, Actions sayfasında "slaytlar" adlı indirilebilir dosya olarak 30 gün saklanır. Depo özel kalır; ücretli plan gerekmez. Herkese açık bir web adresi (GitHub Pages) taslak içerik yüzünden şimdilik kullanılmıyor.
Gerekçe: Slaytların Quarto kurulu olmayan her bilgisayardan görülebilmesi.
Kim: danışman

**K-020 · 2026-12-06 · Depo herkese açık; slaytlar GitHub Pages'te yayınlanır**
Slaytlar `main`'e her birleştirmede derlenip `/nizam-atlasi/` adresinde yayınlanır (`.github/workflows/slaytlar.yml`). Birleştirme isteklerinde yalnız derlenir; önizleme indirilebilir dosya olarak kalır. Ücretsiz Pages için depo herkese açık yapıldı. Sunuma görünür bir "Kaynaklar" slaytı eklendi: Arapça metin quran.ai, Risale metinleri e-Risale, meallerin çalışma meali olduğu ve kartların taslak olduğu belirtilir. Depoya telifli metin, parola ve kişisel veri konmaz.
Gerekçe: Slaytların indirme gerektirmeden, her değişiklikten sonra bir web adresinden görülebilmesi.
Kim: danışman

**K-021 · 2026-12-06 · Veri mimarisi: git + YAML kaynak, derlenen veritabanı**
Proje dört katmana ayrıldı: kaynak (dış korpuslar), bilgi çizgesi (kartlar, kavramlar, bağlantılar), keşif (bağlantı adayları) ve sunum. Doğruluğun kaynağı git'teki YAML dosyalarıdır (birleştirme isteğiyle gözden geçirilir); `araclar/vt_derle.py` bunlardan ve korpuslardan her seferinde baştan bir SQLite veritabanı kurar (`ciktilar/nizam.db`, şema `araclar/vt_sema.sql`). Veritabanı elle değiştirilmez. GitHub her birleştirmede veritabanını derleyip slaytlarla birlikte yayınlar. Araçlara birim testleri eklendi (`testler/`, her istekte çalışır). Ayrıntı: `notlar/mimari.md`.
Gerekçe: Ayet, hadis ve bilimsel hakikat sayısı binlere çıkacak; ilişkilerin sorgulanabilmesi, aranabilmesi ve keşif yöntemlerinin ölçülebilmesi için ilişkisel bir yapı gerekiyor. YAML + git ise iki kişinin gözden geçirerek birlikte yazmasını ve her değişikliğin geçmişini korur.
Kim: danışman (Claude'un önerdiği seçeneklerden)

**K-023 · 2026-12-06 · Kavram katmanı ve keşif adayları**
Şemaya eklendi (isteğe bağlı alanlar, mevcut kartlar değişmedi): kartlara `kavramlar` (kavram kimlikleri), bağlantılara `aday` (bağlantı bir keşif adayından doğduysa kimliği, yöntemi, skoru). Yeni şemalar: `sema/kavram.schema.json` (`kavramlar/*.yaml`) ve `sema/aday_karari.schema.json` (`adaylar/kararlar.yaml`). Kavram sözlüğü mevcut etiketlerden tohumlandı: 13 bilimsel kalıp (yasa `kalip` değerleri) ve 15 ayet konusu (`konu` etiketleri; yazımı farklı aynı etiketler birleşti). Alanlar arası eşleme yapılmadı; o ekip yorumudur. Keşif yöntemleri (`araclar/kesif.py`) yalnız aralarında bağlantı türü tanımlı kart çiftleri için aday üretir, dışlanan türleri (K-003) hiçbir zaman önermez; her aday kanıtını taşır. Kabul edilen aday bağlantı dosyasına, reddedilen veya ertelenen aday `adaylar/kararlar.yaml`'a yazılır; yöntem başına isabet veritabanında ölçülür. İlk iki yöntem: `ortak_kavram` ve `metin_benzerligi`.
Gerekçe: Projenin amaçlarından biri, bilinen ilişkileri kaydetmenin yanında henüz bilinmeyenleri bulmak. Makinenin önerisi ile insanın kararı ayrı tutulursa hem keşif hızlanır hem de her bağlantının kim tarafından, hangi yöntemle önerildiği belli kalır; yöntemlerin isabeti tezde ölçülebilir bir sonuç olur.
Kim: danışman (Claude ile)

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

**K-036 · 2026-12-08 · Fiziğin temel yasaları ve sade canlı görseller**
Bilim (Maddi) bölümü fiziğin temel yasalarıyla genişletildi: Newton'un üç yasası, evrensel kütle çekimi, enerjinin korunumu (termodinamiğin birinci yasası), termodinamiğin ikinci yasası, Coulomb, Ohm, Snell, Hooke, Arşimet ve Kepler yasaları (12 kart). Kartları danışman açtı (`sorumlu: danisman`); öğrenci gözden geçirecek (K-011); açmadan önce öğrencinin aynı yasalar üzerinde açık bir çalışması olmadığı denetlendi. Kaynaklar orijinal eserlerdir (Newton 1687, Kepler 1609/1619, Coulomb 1785, Ohm 1827, Helmholtz 1847, Clausius 1865 …) ve genel başvuru olarak Feynman Lectures; kaynakçaya cilt/sayfasız eklendi, doğrulama notu düşüldü. Sayısal değerler CODATA'dandır (G, k). Her yasaya sade bir canlı görsel yazıldı: tek hareketli sahne, tek cümlelik başlık, en fazla bir kaydırıcı ve tek satırlık okuma; şematik olan her şey görselin altındaki notta. İki yasa-yasa bağlantısı eklendi (`turetilir`, ekip yorumu): Kepler ← kütle çekimi, Coulomb ← Maxwell. Kalıp etiketleri keşif katmanında yeni `ayni_kalip` adayları doğurur (ör. kütle çekimi ~ Coulomb: ters kare).
Gerekçe: Danışmanın isteği: önce bilim kartları genişletilsin, temel yasalar basit ve anlaşılır görsellerle anlatılsın; görseller sade, tek bakışta; hepsi bir seferde yayımlansın.
Kim: danışman

**K-037 · 2026-12-08 · Sistem incelemesi ve ilk iyileştirmeler**
Sistemin bütünü incelendi; kararı bekleyen konular `notlar/faz-2-hazirlik.md` içinde (K-075). Hemen yapılanlar: (1) Kanıtı ancak ekip yorumuna dayanak olabilen keşif yöntemleri (ortak kavram, metin benzerliği) yalnız metinle ya da tefsirle kurulabilen türleri (`anlatir`) artık önermiyor; aday tablosu bir türün ekip yorumuyla kurulup kurulamayacağını `kuran_izinli`yi de okuyarak gösteriyor (`ekip_yorumu_olur`). Bu, "canlılar" kavramından doğan 16 anlamsız ayet → mucize adayını kaldırdı. (2) `dogrula.py` görseli olmayan yasa kartını ve kartı olmayan görseli uyarıyor (K-030'un denetimi); GitHub görsellerin JavaScript sözdizimini her istekte sınıyor. (3) Maxwell denklemlerinin canlı görseli yazıldı. (4) Sitede **Durum** sayfası (`durum.html`): kart ve bağlantı sayıları, tekrar eden doğrulama işleri, hakem bekleyen bağlantılar, eksikler; kart sayıları için tek kaynak. (5) Mobil düzeltmeler: Manevi'de taşma; Maddi'de dar ekranda önce içerik; canlı görsellerde tuvale sığmayan yazı küçülür.
Gerekçe: Danışmanın isteği: sistemin tasarımsal ve organizasyonel eksikleri çıkarılsın, rapora dayanarak iyileştirmeler başlatılsın. Karar gerektiren öneriler (şema, süreç, iş bölümü) ayrıca soruldu.
Kim: danışman (Claude ile)

**K-040 · 2026-12-08 · Önce kartlar, sonra bağlantılar; bütün bağlantılar kaldırıldı**
Çalışma iki faza ayrıldı: Faz 1'de Maddi ve Manevi kartların inşası tamamlanır, Faz 2'de düğümler arasındaki bağlantılar kurulur. O güne kadar kurulmuş 23 bağlantı (yasalar.yaml'da 2 `turetilir`, pilot-mr.yaml'da 3, kopruler.yaml'da 16) silindi; dosyalar başlık yorumlarıyla boş duruyor. Doğrulayıcı yalnız yorumdan oluşan bağlantı dosyasını boş liste sayıyor; Durum sayfası bağlantı yokken aşamanın açılmadığını söylüyor. Bağlantı önerileri (`notlar/baglanti-onerileri.md`, A–D) ve keşif adayları Faz 2 için bekliyor.
Gerekçe: Danışmanın kararı: Maddi ve Manevi kartlar henüz yeterli düzeyde inşa olmadı; ilişkiler kısmına kartlar tamamlanınca geçilecek.
Kim: danışman

**K-041 · 2026-12-08 · Hakemler**
Bilim alanının hakemi öğrenci; ilahiyat, Risale ve bilim alanlarının hakemi danışman. Kart onayları ve Faz 2'deki bağlantı onayları (K-006) bunlardan gelir.
Gerekçe: Sistem incelemesinin (K-037) yedinci karar bekleyen konusu.
Kim: danışman

**K-043 · 2026-12-08 · Risale'de yer bilgisi: e-Risale cümle kimliği yeter**
Kartlarda Risale'nin yer bilgisi e-Risale cümle kimliğidir (`metin_id`); basılı sayfa ve baskı istenmez. Doğrulayıcı onay için baskı yerine cümle kimliği arıyor; kartlardaki "sayfa numarası basılı bir baskıyla eşleştirilecek" notları (25 kart) kapandı. `sayfa` alanı isteğe bağlı kaldı.
Gerekçe: Sistem incelemesinin (K-037) dördüncü karar bekleyen konusu; cümle kimliği değişmez ve yeniden doğrulanabilir (K-016).
Kim: danışman

**K-049 · 2026-12-08 · Olgu: Risale ile yasa arasında köprü düğümü**
Risale-i Nur'un vurguladığı maddi olgular, dayandıkları manevi hakikatlerle bilimsel yasalar arasında köprüdür. Olgu ayrı bir düğümdür: `olgular/olgular.yaml` sözlüğünde bir kez tanımlanır (kimlik, iki dilli ad, tek cümlelik tarafsız tanım, bilim kanadının alanları, durum; şema `sema/olgu.schema.json`); çizgelerin olgu düğümleri ona atıf yapar. Hârika hâdiselerde olgu, hâdisenin aştığı olağan işleyiştir (ör. su kaynaktan akar). Faz 2'de olgudan yasaya bağ kurulur. Olgu adları, tanımları ve eşlemeler ekip okumasıdır (durum taslak).
Gerekçe: Danışmanın kararı: maddi olgular, dayandıkları manevi hakikatlerle bilimsel maddi yasalar arasında bir köprü olacak.
Kim: danışman (metin K-076 ile kısaltıldı)

**K-051 · 2026-12-08 · Bağı olgunun özelliği taşır**
Faz 2'de olgudan yasaya bağ, olgunun adıyla değil, metnin olguda vurguladığı özellikle kurulur. Bu yüzden olgu düğümüne `ozellik` yazılır: kısa, ekip sözüyle, metnin vurgusu.
Gerekçe: Danışmanın kararı: manevi tarafta birikenlerin ileride maddi yasalarla münasebetleri aranacak; bağın taşıyıcısı olgunun vurgulanan özelliğidir.
Kim: danışman (metin K-076 ile kısaltıldı; `rol` alanı kartlarla birlikte kalktı)

**K-052 · 2026-12-08 · Ana sayfada Çizge ve keşif kaldırıldı**
Ana sayfadaki "Çizge ve keşif" kutuları (Kavramlar, Bağlantılar, Keşif adayı ve Tanzil sayısı) Faz 1 boyunca kaldırıldı; İlişki haritası, Durum ve Veritabanı sayfaları duruyor, kavram sözlüğü ve keşif araçları değişmedi.
Gerekçe: Danışmanın kararı: şu anda manevi kısmın inşasına odaklanılıyor; bağlantı ve keşif Faz 2'nin işi.
Kim: danışman

**K-053 · 2026-12-08 · Esmâ temel katman**
Risale'ye göre herbir şeyin hakikati bir isme ya da çok isme dayanır (Otuzikinci Söz, Üçüncü Mevkıf). Çizgenin düğümüne, metnin **o bağlamda kendisinin andığı** isim metindeki yazımıyla yazılır; metin isim anmıyorsa isim tahminle yazılmaz. Türevle anılan isim kökle eşlenir (Rahmâniye → Rahmân, Zülcelâl → Celîl, Zülcemâl → Cemîl); eşleme ekip okumasıdır.
Gerekçe: Danışmanın kararı.
Kim: danışman (metin K-076 ile kısaltıldı)

**K-063 · 2026-12-10 · Risale-i Nur Külliyat sırasıyla dizilir**
Çizgeler kitaptaki yerlerine göre dizilir; sıra çizge kimliğinin sırasıdır (01, 01-makam-02, 02 … 10, 10-zeyl …).
Gerekçe: Danışmanın isteği: risonurdaki sıraya uygun dizilsin.
Kim: danışman

**K-067 · 2026-12-10 · Manevi çekirdekler: dört maksat**
Manevi çizgenin çekirdekleri, Risale'nin kendi sayışıyla Kur'an'ın dört asıl maksadıdır: Tevhid, Nübüvvet, Haşir, Adâlet ile İbâdet (İşârâtü'l-İ'câz, Sûre-i Fâtiha; Türkçesi tercüme). Kapalı sözlük `maksadlar/maksadlar.yaml` (şema `sema/maksad.schema.json`): her maksadın metindeki yeri ve anış sözleri (tevhid: tevhid, vahd, vâhid, ehadiyet, ehad-i; nübüvvet: nübüvvet, risalet, peygamber, resûl; haşir: haşir, haşr, âhiret, kıyamet; adâlet ile ibâdet: adâlet, ibâdet, ubûdiyet, namaz, kulluk). Risale'nin bölümü maksada metnin andığı birebir ifade ve cümle kimliğiyle bağlanır ya da `maksad_notu: maksat bağlamda anılmıyor` yazılır; ifade maksadın anış sözlerinden biriyle başlayan bir kelime içermeli (doğrulayıcı). Maksat bağlamdan okunur: cümle, paragraf, bölüm. Sözlük iki kattan fazla olmaz; ikinci kat (`ust`, ör. namaz → adâlet ile ibâdet) yalnız birkaç bölüm ihtiyaç duyunca ve danışman kararıyla açılır; bölümün kendi kavramları maksat olmaz. Veritabanında `maksad.<kimlik>` düğümleri ve `maksad_ust`; sitede Maksatlar sayfası, ana sayfada Esmâ'nın yanında "Maksatlar · çekirdek", ilişki haritasında altıgen düğümler. Olgu manevi kaydın şartı değil, bilime köprüsüdür. Akli köprüler (Üçüncü Söz'ün ihtimal hesabı, Dördüncü Söz'ün piyango karşılaştırması) Faz 2 notlarında.
Gerekçe: Danışmanın gözlemi: saf maddi olgu aranırsa esere haksızlık edilir; asıl kıymetli çıkarımlar manevidir, ama her manevi bilgi düğüm olursa çizge yönetilemez. Kur'an eserlerden ve fiillerden Esmâ'yı çıkarır ya da haşir ve tevhid gibi bir maksad-ı asliyeyi ispat eder (Sözler, Yirmibeşinci Söz, İkinci Şu'le, İkinci Nur); proje bu iki çıkışı Esmâ katmanı ve maksad sözlüğüyle kurar. Çekirdekleri metnin kendi sayışından almak yapıyı keyfî büyümeye kapatır.
Kim: danışman, uygulama Claude; anış sözleri danışman incelemesini bekliyor

**K-068 · 2026-12-10 · Maksad sözlüğünün ikinci katı: namaz**
"Adâlet ile İbâdet" maksadının altına ikinci kat düğümü olarak namaz açıldı (`maksadlar/maksadlar.yaml`, `ust: adalet-ibadet`, anış sözü "namaz"). Dayanak: Dokuzuncu Söz, Üçüncü Nükte (namaz bütün ibadet çeşitlerini içine alan nurlu bir fihristtir). Sitede ikinci kat, bağlı olduğu maksadın ardından içeri girintili gösterilir; ilişki haritasında üst maksada bağlanır.
Gerekçe: Namaz birçok bölümde (Dördüncü, Beşinci, Dokuzuncu Söz ve Onbeşinci Şuâ) maksat olarak anılıyor; K-067'nin ikinci kat şartı sağlandı.
Kim: danışman (karar), uygulama Claude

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

**K-076 · 2026-12-25 · Merkez Sözler'in çizgeleri; ayet ve isim çizgenin sol tarafında birer bağ**
Manevi kanadın tek kaydı çizgelerdir. Ayet ve hadis kartları kaldırıldı; ayet ve isim ayrı bir yapı değil, çizge düğümünün alanıdır (`ayet: ["Rûm 50"]`, `esma: [Kadîr-i Zülcelâl]`). Yapı: **ayet ve isim → çizge → olgu → yasa (Faz 2)**.

1. **Denetim.** Kaldırmadan önce kartların taşıdığı her bağ çizgelerle karşılaştırıldı. 135 ayet kartından yalnız 8'inin ayeti hiçbir çizgede yok; bunların Risale'deki yeri Sözler dışındadır: Asr 1-3, Bürûc 1-4, Fecr 1-5, Gâşiye 17-20, Leyl 1-4, Rahmân 7-9, Tekvîr 15-19, Vâkıa 75-77. 126 olgunun 123'ü çizgelerde; yalnız kartlarda geçen üçü (deve, maddenin miktarı, tatlı ve tuzlu su) sözlükten çıktı. Kartta olup çizgede olmayan bağlar çizgeye taşındı: Birinci Söz ve Lem'a kısmında Besmele (Fâtiha 1), Yirminci Söz'ün beş mucize düğümünde "Cenâb-ı Hak", Rûm 22 düğümünde gök ve yer olguları.
2. **Ayet.** Düğümde okunur adıyla liste; sure adının yazımı ve ayet numarası doğrulayıcıda denetlenir (`ortak.SURELER`). Ayetin metni ve meali depoda ve sitede tutulmaz; site quran.com'a bağlar.
3. **Esmâ.** `esmalar/esmalar.yaml` yalnız isim listesidir: isim ve metindeki öteki yazımları. Çizgede "Sâni'-i Hakîm" yazar, liste onu Sâni' ve Hakîm'e çözer; şapka ayırt edicidir (Hakîm, Hâkim). Çizgelerdeki bütün isim yazımları çözüldü. Cevşen yerleri ve fenler kaldırıldı; Risale'nin fen–isim eşlemesi zaten Onüçüncü, Yirminci ve Otuzikinci Söz'ün çizgelerindedir.
4. **Site.** Çizge sayfasında solda çizgenin ayetleri ve isimleri, ortada çizge; soldan seçilince çizgede geçtiği yerler işaretlenir. Manevi sayfasında solda bütün ayetler, isimler ve maksatlar, ortada Sözler; seçilince ona bağlı Sözler kalır. Esmâ ve Maksatlar ayrı sayfa değildir. İlişki haritası sütunludur: ayet ve isim, Sözler, olgular, yasalar.
5. **Kaldırılanlar.** Ayet (135) ve hadis (14) kartları, şemaları, şablonları; Arapça metin, meal ve hadis önbellekleri; korpus kaydı ve indirme araçları; ayet ve hadis uçlu bağlantı türleri; ayet konuları sözlüğü; slaytlarda ayet ve hadis bölümleri. Hepsinin son hâli `b45d40b` commit'inde.

Gerekçe: Danışman: merkezde Risale (Sözler) olmalı; kartlı yapıya gerek yok, çizgeler ayet ve esmâyı yeterince işaret ediyor. Risale'nin üslûbu, Kur'an ve esmâ ile bilim arasında köprüdür; ayet ve esmâ kapsamlı açılmaz, yalnız çizgenin hangi ayet ve isme bağlandığı tutulur.
Kim: danışman (karar), uygulama Claude

<!-- Yeni kayıtları buraya ekleyin -->
