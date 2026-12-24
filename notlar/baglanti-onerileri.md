# Bağlantı önerileri: Kur'an, hadis, Risale ve yasalar · 2026-12-08

Sistem incelemesinin (K-037) ikinci adımı; Faz 2'nin girdisidir (K-040). Ayet kartlarındaki ayetlerin Risale-i
Nur'da nerede anıldığı eklentiyle tarandı (`find_ayah`); bulunan yerler bağlamında okundu ve aşağıdaki
her alıntı eklentinin `cite` aracıyla birebir denetlendi. Yasa ile yasa dışı kart arasındaki her
bağlantı iki hakem onayı bekler (K-006).

Risale ucu metindeki yeriyle yazılır; Sözler'deki yerlerin karşılığı o Söz'ün çizgesidir. Çizgeden kurulacak
bağların türü Faz 2'de kararlaştırılır (K-074).

- **Metnin kendisinin kurduğu** (`kaynak_metin`): Risale metni ilişkiyi açıkça söylüyor; okundu.
- **Ekip yorumu** (`ekip_yorumu`): ilişkiyi biz öneriyoruz; gerekçesi yazılı.
- Dışlanan türler (`ispatlar`, `onceden_haber_verir`, K-003) önerilmedi; ayet → yasa bağlarının hepsi
  `dikkat_ceker`: ayet olguya dikkat çeker, olguyu yasa anlatır.

## En önemli bulgu: köprüyü metin kendisi kuruyor

Keşif aracı Maddi ile Manevi arasında öneri üretemiyordu; oysa Risale bu köprüleri birçok yerde
kendisi kuruyor. Beş örnek:

**1. Kudret sırlarının ayeti Lokmân 28'dir.** Kudret sırlarının anlatıldığı Yirmidokuzuncu Söz Üçüncü
Esâs, bütün insanların yaratılıp diriltilmesinin bir tek kişininki gibi olduğunu bildiren Lokmân 28'i
anar ve sırları o ayetin açıklaması olarak sunar:

> "Şu âyetin hakikatini Onuncu Söz’ün Hâtimesi’nde icmâlen ve Nokta Risalesi’nde ve Yirminci Mektûb’da izâhen beyân etmişiz." [1]

Nurâniyet sırrının geçtiği Onuncu Söz Hâtimesi de aynı ayetle başlar ve onu şöyle açar:

> "“Bütün insanların halkolunması ve haşredilmesi, kudret‑i İlâhiye’ye nisbeten, bir tek insanın halkı ve haşri gibi âsândır.”" [2]

Yani kudret sırlarının anlatıldığı yerler aslında tek bir ayetin tefsiridir.

**2. Risale kütle çekimini "kanun-u İlâhî" diye anıyor.** Otuzüçüncü Söz'ün Yirmibirinci Penceresi
Yâsîn 38 ile açılır ve güneş sistemini anlatırken gezegenlerin

> "Güneş ile, câzibe kanunu tâbir edilen bir kanun-u İlâhî ile bağlanmaları" [4]

der. Yirmibeşinci Söz de Yâsîn 38'deki "li-müstekarrin" ifadesini açarken aynı kanunu adıyla anar:

> "câzibe-i umumiye nâmında bir kanun-u İlâhî’siyle sapan taşları gibi seyyâreleri Güneş’le bağlamış" [5]

Bu, K-008 çerçevesinin ("bilimsel yasalar şeriat-ı fıtriyenin maddeleridir") metindeki doğrudan
karşılığı ve `yasa.evrensel-kutle-cekimi` için şimdiye dek bulunan en güçlü dayanak.
*Dikkat:* aynı yerde metin, câzibenin doğmasına Güneş'in kendi ekseni etrafındaki hareketini "zâhirî
bir sebeb" olarak gösterir [5]. Bugünkü fizikte kütle çekimi kütleden doğar. Önerilen bağlantı yalnız
metnin câzibeyi kanun-u İlâhî diye anmasına dayanır; bu mekanizma iddiası bağlantıya taşınmaz.

**3. Kâf 6'nın Risale'deki tefsiri göğün düzenini ve hareketini anlatıyor.** Otuzikinci Söz, Birinci
Mevkıfın Zeyli Kâf 6 ile açılır (eklentinin hakem kaydında "güçlü"):

> "Yani; âyet‑i kerîme, nazar-ı dikkati, semânın zînetli ve güzel yüzüne çeviriyor." [6]

Ardından yıldızların itaatini ve hareketlerindeki ölçüyü anlatır:

> "nücûmun O’na derece-i inkıyad ve itâatini anla" [7]

> "zerre mikdar ve bir sâniyecik kadar hududlarından tecâvüz etmemeleri" [8]

**4. Tekvîr 15-16'yı Risale gezegenler diye okuyor.** Üçüncü Mektûb bu yemini

> "seyyâr yıldızlara ve istitar ve intişarlarına işâret eden şu âyet" [9]

diye açıklar ve gezegenlerin Güneş'in çevresinde görünüp kaybolmasını anlatır. Bu, `ayet.tekvir.15-19`
kartındaki "hunnes ve kunnes" doğrulama notuna da bir Risale okuması getirir.

**5. Rahmân 7-9'daki mîzan ile muvâzene sırrı aynı kavram.** Otuzuncu Lem'a, İkinci Nükte:

> "Ve ism‑i Adl’in cilve-i a'zamından gelen kâinâttaki adâlet-i tâmme, umum eşyanın muvâzenelerini idare ediyor." [10]

Ayetteki dört mîzanı "kâinâtta mîzanın derece-i azametini" gösteren dört mertebe olarak okur.

## A. Metnin kendisinin kurduğu bağlar (`kaynak_metin`)

| # | Risale'deki yer | Bağlanacağı kart | Güven | Dayanak |
|---|---|---|---|---|
| A1 | Yirmidokuzuncu Söz, Üçüncü Esâs (`cizge.sozler.29`) | `ayet.lokman.28` | yüksek | [1]: ayeti tefsir eder |
| A2 | Onuncu Söz, Hâtime (`cizge.sozler.10`) | `ayet.lokman.28` | yüksek | [2]: ayeti tefsir eder |
| A3 | Otuzüçüncü Söz, Yirmibirinci Pencere (`cizge.sozler.33`) | `yasa.evrensel-kutle-cekimi` | yüksek | [4], [5]: câzibe kanununu adıyla anar |
| A4 | Otuzüçüncü Söz, Yirmibirinci Pencere (`cizge.sozler.33`) | `ayet.yasin.38` | yüksek | [5]; pencere ayetle açılır |
| A5 | Otuzikinci Söz, Birinci Mevkıfın Zeyli (`cizge.sozler.32`) | `ayet.kaf.6` | yüksek | [6]: ayeti tefsir eder |
| A6 | Üçüncü Mektûb | `ayet.tekvir.15-19` | yüksek | [9]: ayeti tefsir eder |
| A7 | Otuzuncu Lem'a, İkinci Nükte | `ayet.rahman.7-9` | yüksek | [10]: ayeti tefsir eder |
| A8 | Otuzüçüncü Söz, Üçüncü Pencere (`cizge.sozler.33`) | `ayet.mulk.3-4` | orta | [11]: Mülk 3'ü "sırrı ile" uygular, ayrıntılı açıklama değil |

## B. Ekip yorumları (`ekip_yorumu`)

| # | Uçlar | Güven | Gerekçe |
|---|---|---|---|
| B1 | `ayet.tekvir.15-19` → `yasa.kepler-yasalari` (`dikkat_ceker`) | orta | Risale ayeti gezegenler diye okur [9]; gezegen hareketini Kepler yasaları anlatır. |
| B2 | `ayet.kaf.6` → `yasa.kepler-yasalari` (`dikkat_ceker`) | orta | Risale ayetin göğün düzenli hareketine dikkat çektiğini söyler [6], [8]. |
| B4 | `yasa.evrensel-kutle-cekimi` ile Yirmidokuzuncu Söz, Üçüncü Esâs | orta | Kudretin nisbeti kanunîdir, cüz' külle müsâvî gelir: tek bir kanun elmaya da Ay'a da aynı uyar. |
| B5 | `yasa.kepler-yasalari` ile itaat sırrı (Yirmidokuzuncu Söz) | orta | Risale yıldızların "inkıyad ve itâat"ini anar [7]; gezegenler aynı kanuna saniyesi şaşmadan uyar [8]. |
| B6 | `yasa.hooke-yasasi` ile itaat sırrı (Yirmidokuzuncu Söz) | düşük | Nokta-i kemâle meyil, katlandıkça ihtiyaç, iştiyak, incizab. Yay dengeden uzaklaştıkça artan geri çağırma kuvveti; benzetme. |
| B7 | `yasa.enerjinin-korunumu` ile Otuzuncu Lem'a, İkinci Nükte | orta | Metin "hiçbir şeyde isrâf olmadığı" ve muvâzeneyi anlatır [10]; korunum yasası hiçbir enerjinin kaybolmadığını söyler. |
| B8 | `yasa.snell-yasasi` ile Otuzuncu Lem'a, İkinci Nükte | orta | Snell, ışığın en kısa sürede giden yolu seçmesinden (Fermat ilkesi) türer; metin kâinâtın "iktisad ve isrâfsızlık" üzerinde hareket ettiğini söyler [10]. |

## C. Yeni yasa kartıyla kurulacaklar

Kudret sırlarının temsilleri (Yirmidokuzuncu Söz, Üçüncü Esâs; Onuncu Söz, Hâtime) fiziksel olgular; ama tam
karşılıkları olan yasaların kartı yok. Temsili metnin kendisi kurar.

| # | Temsil | Gereken yasa kartı | Güven | Gerekçe |
|---|---|---|---|---|
| C1 | muvâzene sırrı: terazi | kaldıraç (moment dengesi) | yüksek | Hassas bir terazide iki göz dengedeyse en küçük kuvvet bile birini kaldırır. |
| C2 | intizam sırrı: gemi | kaldıraç | orta | Çocuk parmağıyla dev bir gemiyi çevirir: düzenli bir mekanizmanın mekanik üstünlüğü. |
| C3 | şeffâfiyet sırrı: güneşin aksi | yansıma yasası | yüksek | Güneşin aksi her damlada ve her cam parçasında tam olarak görünür. Aynı temsil `yasa.snell-yasasi` ile de bağlanabilir (orta). |
| C4 | mukàbele sırrı: mum ve aynalar | yansıma yasası | yüksek | Merkezdeki mum, çevredeki her aynada eksiksiz görünür. |
| C5 | nurâniyet sırrı: güneş ışığı | `yasa.maxwell-denklemleri` (var) | orta | Işığın yasası Maxwell denklemleri. Daha dar bir hedef (ışığın yayılması) kartı açılırsa ona bağlanmalı. |
| C7 | tohum ve çekirdekler (Onbeşinci Şuâ) | genetik kod | orta | Metin tohumları canlıların "programlarının kutucukları" diye anıyor. |

## D. Yasa–yasa (öğrencinin gözden geçirmesi için)

| # | Bağlantı | Tür | Güven | Not |
|---|---|---|---|---|
| D1 | Coulomb ~ evrensel kütle çekimi | `ayni_kalip` | yüksek | ters kare; keşif adayı |
| D2 | Faraday indüksiyonu → Maxwell | `turetilir` | yüksek | Faraday yasası Maxwell'in dört denkleminden biri |
| D3 | Snell → Maxwell | `turetilir` | yüksek | sınır koşullarından |
| D4 | Larmor ~ manyetik rezonans | `ayni_kalip` | orta | rezonans; keşif adayı |
| D5 | Faraday ~ Newton'un birinci yasası | `ayni_kalip` | orta | değişime direnç: Lenz ve eylemsizlik; keşif adayı |
| D6 | Newton'un üçüncü yasası ~ enerjinin korunumu | `ayni_kalip` | orta | simetri → korunum; keşif adayı |
| D7 | Hooke ~ Arşimet | `ayni_kalip` | orta | dengeye geri çağırma; keşif adayı |
| D8 | Boltzmann ~ termodinamiğin ikinci yasası | `ayni_kalip` | orta | istatistiksel; keşif adayı |

## E. Akli (riyazî) köprüler (K-067; Faz 2'de, `ekip_yorumu`)

Bazı beşerî temsiller fiziksel bir olguya değil, matematik bir akıl yürütmeye dayanıyor; bilime köprüleri olgu
sözlüğünden değil, yasa (kuram) kartından geçer:

- Üçüncü Söz (`cizge.sozler.03`, c054–c056): zararsız yol, on ihtimalde bir ihtimalle bile olsa zararlı
  yola tercih edilir → karar kuramı (beklenen fayda), olasılık.
- Dördüncü Söz (`cizge.sozler.04`, c039–c040): kazanma ihtimali binde bir olan piyangoya yarım malı vermek
  ile yüzde doksan dokuz ihtimalli hazineye yirmi dörtte birini vermemek → beklenen değer karşılaştırması.

Tür adı ve kurulma biçimi Faz 2'de kararlaştırılır; yasa kartları (olasılık, karar kuramı) öğrenciyle açılır.

## Köprü kavramlar (kavram sözlüğüne önerilenler)

Alanlar arası keşfin çalışması için gereken ortak düğümler. Kartlara bağlamak ekip yorumudur;
`melekût` dışındakiler yeni kavramdır.

| Kavram | Manevi taraf | Maddi taraf |
|---|---|---|
| mîzan / denge | muvâzene sırrı, Rahmân 7-9, kâinattaki mîzan | Hooke, Arşimet, enerjinin korunumu, kaldıraç |
| itaat / kanuna uyma | itaat sırrı, intizam sırrı ("kavânîn-i âdetullâha mutî'"), Kâf 6 tefsiri | Larmor, Kepler, kütle çekimi |
| nur ve aks | nurâniyet, şeffâfiyet, mukàbele sırları; Şems 1-10 | Maxwell, Snell, yansıma |
| melekût (sözlükte var) | A'râf 185; Yirmidokuzuncu Söz, Üçüncü Esâs, İkinci Mes'ele; şeffâfiyet, mukàbele ve tecerrüd sırlarının hakikat cümleleri. Metin kâinâtın aynaya benzeyen iki yüzünü, mülk ve melekûtu ayırır [3]. | — |

## Önermediklerim

- **Ağaçlar (hadis kartı) ↔ yasalar.** Karşılık gelen temel bir yasa kartı yok; hepsini `adeti_asar` ile
  eylemsizliğe bağlamak bilgi katmaz.
- **Lem'alar'daki esîr (ether) pasajı.** Dönemin fiziğidir; yasa kartına bağlanmadı.
- **`yasa.larmor` → `ayet.mulk.3-4` (düşük güven).** A8 ile Mülk 3-4'e metnin kendi köprüsü kurulursa bu bağ
  ikincil kalır.

## Faz 2'de sıradaki iş

1. Yasa kartları (öğrenciyle): kaldıraç, yansıma, genetik kod; her birine sade görsel.
2. Bağlantılar ve köprü kavramlar; A ve C'deki her bağlantıda `metin_id`.

## Kaynaklar

[1] Sözler › Yirmidokuzuncu Söz › İkinci Maksad › Üçüncü Esâs › “Şu Kadîr’in kemâl‑i kudretini…” ile başlayan 2 cümle (e-Risale)
[2] Sözler › Onuncu Söz › Hâtime › “مَا خَلْقُكُمْ وَلَا بَعْثُكُمْ…” ile başlayan 6 cümle (e-Risale)
[3] Sözler › Yirmidokuzuncu Söz › İkinci Maksad › Üçüncü Esâs › İkinci Mes'ele Ki › “Evet, kâinâtın âyine gibi…” ile başlayan 3 cümle (e-Risale)
[4] Sözler › Otuzüçüncü Söz › Yirmibirinci Pencere › “Evet manzûme‑i şemsiye denilen…” (e-Risale)
[5] Sözler › Yirmibeşinci Söz › Birinci Şu'le › İkinci Şuâ › Birinci Lem'a › “Ve dikkatli bir hakîme…” ile başlayan 3 cümle (e-Risale)
[6] Sözler › Otuzikinci Söz › Birinci Mevkıf › Birinci Mevkıfın Küçük Bir Zeyli › “Bu âyetin bir nev'i…” ile başlayan 2 cümle (e-Risale)
[7] Sözler › Otuzikinci Söz › Birinci Mevkıf › Birinci Mevkıfın Küçük Bir Zeyli › “İşte sükûnet içindeki sükût‑u…” (e-Risale)
[8] Sözler › Otuzikinci Söz › Birinci Mevkıf › Birinci Mevkıfın Küçük Bir Zeyli › “Evet, muhtelif ve küçük…” (e-Risale)
[9] Mektubat › Üçüncü Mektûb › “Bir gece, yüz tabakalık…” ile başlayan 2 cümle (e-Risale)
[10] Lem'alar › Otuzuncu Lem'a › Otuzuncu Lem'anın İkinci Nüktesi › “Evet, ism‑i Hakîm’in cilve-i…” ile başlayan 5 cümle (e-Risale)
[11] Sözler › Otuzüçüncü Söz › Üçüncü Pencere › “Zeminin yüzünde dört yüz…” (e-Risale)

Ayetlerin Risale'de anıldığı yerler: Risale-i Nur eklentisi (`find_ayah`); ayet mealleri metinde yalnız
anlam olarak anıldı, kartlarda quran.ai'dan alınacak.
