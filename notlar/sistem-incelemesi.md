# Sistem incelemesi · 2026-12-08

Danışmanın isteğiyle sistemin bütünü tarandı: veri ve şema, araçlar, keşif katmanı, site, belgeler,
iş akışı ve iş bölümü. Bu not bulguları, önerileri ve bu incelemeyle birlikte yapılan iyileştirmeleri
(K-037) toplar. Karar gerektiren öneriler en sonda ayrıca listelenmiştir.

## Kısaca

Altyapı sağlam: kaynakların izi sürülebiliyor, kurallar doğrulayıcıyla ve testlerle korunuyor, site
her birleştirmede kendiliğinden yayımlanıyor. Zayıf olan üç yer var:

1. **Alanlar arası köprü yok.** Kart sayısı hızla arttı (65), bağlantı sayısı artmadı (7; alanlar
   arası 3). Yasaların kavramları matematiksel kalıplar (ters kare, rezonans), Manevi kartların
   kavramları konular (gök, canlılar, nizam): iki sözlük hiç kesişmiyor. Bu yüzden keşif katmanı
   Maddi ile Manevi arasında tek bir anlamlı aday üretemiyor.
2. **İnceleme akışı hiç işlemedi.** 65 kartın hepsi `taslak`; 7 bağlantının hiçbirinde hakem kaydı
   yok; hakemler belirlenmemiş. Açık doğrulama notu 166, ama bunların çoğu birkaç tekrar eden iş.
3. **İş bölümü kâğıtta kaldı.** Yasa alanı öğrencinin, ama 19 yasa kartının 13'ünü danışman açtı.
   Depodaki 53 kaydın 1'i öğrenciden; 21 birleştirme isteğinin hepsi danışmandan ve hepsi ikinci bir
   göz olmadan birleştirildi.

## Durum (2026-12-08)

| | Yasa | Ayet | Hadis* |
|---|---|---|---|
| Kart | 19 | 28 | 9 |
| Açık doğrulama notu | 48 | 74 | 18 |

\* O tarihte ayrı bir türdeki 19. Mektup tema kartları; K-047 ile hadis kartlarına katıldı.

- Bağlantılar: 7 (yasa–yasa 4, alanlar arası 3). Hakem kaydı olan: 0.
- Keşif adayları: 99 (ortak kavram 62, metin benzerliği 37). Karara bağlanan: 0.
- Ayet kartlarının hiçbirinde tefsir notu yok (28/28); bu, `incelemede`ye geçişin ön şartı.

Tekrar eden doğrulama notları (sayılar kart başına):

| İş | Kart | Nasıl kapanır |
|---|---|---|
| En az iki tefsir notu | 28 ayet | quran.ai `fetch_tafsir` ile, eser seçimi kararından sonra |
| Yemin edilenlerin anlamları (tefsir farkları) | 22 ayet | aynı tefsir çalışmasıyla |
| Sayfa numarasını basılı bir baskıyla eşleştirme | 8 hadis* | karar 4'e bağlı |
| Kaynakçadaki cilt/sayfa bilgisi | 12 yasa | öğrenci, orijinal eserlerden |
| Danışmanın açtığı kartı öğrencinin gözden geçirmesi | 12 yasa | öğrenci |

## Bulgular ve öneriler

### A. Tasarım: veri, şema, araçlar

**A1. Maddi ile Manevi arasında köprü kavram yok.** `kavramlar/kaliplar.yaml` yasaları, 
`kavramlar/ayet-konulari.yaml` ayetleri topluyor; ortak kimlik yok. Öneri: üçüncü bir
sözlük, *köprü kavramlar* (ör. denge/mîzân, ölçü/kader, ışık/nur, yansıma/şeffafiyet, itaat/kanun):
her birine iki taraftan kart bağlanır. Bağlamak ekip yorumudur; gerekçesi birleştirme isteğine yazılır.
Bağlantı incelemesinde (adım 2) ilk köprüler önerildi: `notlar/baglanti-onerileri.md`.

**A2. Keşif katmanı gürültü üretiyordu.** `ortak_kavram` yöntemi, yalnız metin ya da tefsirle
kurulabilen türleri de öneriyordu: ör. "canlılar" kavramı yüzünden Leyl 1-4 ve Âdiyât 1-6 ile sekiz
ağaç kartı arasında 16 `anlatir` adayı. `anlatir` yalnız `kaynak_metin` ya da `klasik_tefsir` ile
kurulabildiği hâlde aday tablosu bunu "ekip yorumuyla kurulabilir" gösteriyordu (`kuran_izinli`
okunmuyordu). **Düzeltildi** (aşağıda).

**A4. Bazı kurallar araçla denetlenmiyordu.** K-030 "yeni yasa kartının görseli de yazılır" diyor;
Maxwell kartının görseli yoktu ve hiçbir denetim bunu söylemedi. Görsellerin JavaScript'i de CI'da
hiç sınanmıyordu. **Düzeltildi.**

**A5. Doğrulama notları serbest metin.** Kimin, ne zamana kadar, hangi işi yapacağı belli değil;
166 notun büyük kısmı aynı işin tekrarı. Kısa vadede **Durum sayfası** bunları iş başına gruplar
(yapıldı). Uzun vadede iki yol var: notları yapılandırmak (`{is, sorumlu}`; şema kararı) ya da
tekrar eden işleri GitHub Issues'a taşımak (karar 5).

**A6. Manevi tek sayfa.** 46 kart bugün 80 KB; yüzlerce kartta ağırlaşır, kartların kalıcı ve
paylaşılabilir adresi yok (`manevi.html#kimlik`). Öneri: Maddi gibi kart başına sayfa (ör.
`manevi/mulk.3-4.html`), Manevi dizini süzgeçli kalır. Bağlantılar çoğaldıkça gerekecek (karar 6).

**A7. Mobil görünüm.** Manevi'de kaynak satırı (`.ref`) ekranı taşırıyordu; Maddi'de yasa ağacı
içeriğin önüne geçip ilk ekranı dolduruyordu. **Düzeltildi.**

**A8. Belgelerde kayma.** Kurallar dört yerde (CLAUDE.md, README, mimari.md, karar günlüğü); README
hâlâ "katalog" diyordu, CLAUDE.md'deki kart sayıları elle tutuluyor ve geride kalıyor. Öneri:
CLAUDE.md kurallar, karar günlüğü gerekçeler, **Durum sayfası** durum için tek kaynak olsun.
README düzeltildi; CLAUDE.md Durum sayfasına yönlendiriyor.

### B. Organizasyon: süreç ve iş bölümü

**B1. İnceleme akışı başlamadı.** `taslak → incelemede → onayli` akışı ve K-006 (iki hakem) tanımlı,
ama hakem yok. Öneri: (a) hakemleri adlandırın (bilim: öğrenci ve danışman; ilahiyat/Risale: en az bir
dış hakem); (b) git kullanmayan hakem için Durum sayfasındaki bekleyen bağlantılar listesi ve kartın
sayfası yeterli, kararı ekip YAML'a işler; (c) ilk hedef küçük olsun: MR pilotunun 6 yasa kartı ve
3 alanlar arası bağlantı `incelemede`ye.

**B2. Öğrenci depoda görünmüyor.** Öneri: öğrenciyi yasa kartları ve `baglantilar/yasalar.yaml` için
gözden geçiren olarak atayın (GitHub'da `CODEOWNERS` ile otomatik inceleme isteği), danışmanın açtığı
12 kartın gözden geçirmesini ilk iş olarak verin, planlanan ilk bağımsız teknik görevi (QAC ile ayet
taramasının denetimi) bir iş kaydına (issue) dönüştürün.

**B3. İkinci göz yok.** Araç değişikliklerinde CI yeterli; ama içerik değişikliklerinde (kart, bağlantı)
birleştirmeden önce diğer üyenin onayı istenmeli. Şimdiye dek hepsini ben birleştirdim. Öneri: içerik
birleştirme isteklerinde öğrencinin (yasa) ya da danışmanın (Manevi) onayı (karar 3).

**B4. Kural değişim hızı yüksek.** Bir haftada 36 karar. Öğrencinin takip etmesi zor. Öneri: haftada
bir kısa "ne değişti" özeti (karar günlüğünden) ve yeni kurallarda önce doğrulayıcıya denetim eklemek;
bilinmesi gereken kural, hata mesajıyla öğrenilir.

**B5. İş takibi yok.** Issue sayısı 0; yol haritası CLAUDE.md'de düzyazı. Öneri: GitHub Issues
(etiketler: `yasa`, `ayet`, `hadis`, `risale`, `arac`, `hakem`) ve bir proje panosu (karar 5).

**B6. Bağlantı/kart oranı düşük.** Projenin değeri bağlantılarda. Öneri: her yeni kart birleştirme
isteğinde en az bir bağlantı adayı değerlendirilsin (kabul ya da gerekçeli ret, `adaylar/kararlar.yaml`).

**B7. Tefsir notları.** 28 ayetin hepsinde boş ve `incelemede`ye geçişi tıkıyor. Claude oturumunda
quran.ai `fetch_tafsir` ile doldurulabilir; önce hangi eserlerin esas alınacağı kararlaştırılmalı
(karar 1).

## Bu incelemeyle yapılanlar (K-037)

- **Keşif:** kavram ve metin benzerliği yöntemleri artık yalnız metinle ya da tefsirle kurulabilen
  türleri (`anlatir`) önermiyor; bunlar kendi kanıtına
  dayanan yöntemlerle gelir (`ortak_ayet`, ileride `risale_atfi`). Aday tablosu bir türün ekip
  yorumuyla kurulup kurulamayacağını `kuran_izinli`yi de okuyarak gösteriyor.
- **Doğrulayıcı:** canlı görseli olmayan yasa kartı ve kartı olmayan görsel dosyası uyarı veriyor.
- **CI:** görsellerin JavaScript sözdizimi her birleştirme isteğinde sınanıyor.
- **Maxwell denklemleri** için canlı görsel (ilerleyen elektromanyetik dalga).
- **Durum sayfası** (`durum.html`): kart ve bağlantı sayıları, tekrar eden doğrulama işleri, hakem
  bekleyen bağlantılar, görseli ya da kavramı eksik kartlar, karar bekleyen adaylar.
- **Mobil:** Manevi'de taşma giderildi; Maddi'de dar ekranda önce içerik, sonra ağaç.
- README ve CLAUDE.md güncellendi.

## Karar bekleyenler

1. ✓ **Tefsir eserleri** (K-042; K-044 ile yalnız Risale-i Nur): ayet kartlarındaki "en az iki tefsir" için hangi eserler esas alınsın
   (quran.ai'da bulunanlar arasından; ör. Taberî, Râzî, İbn Kesîr)? Karar verilince Claude oturumu
   28 kartı doldurabilir.
3. **İkinci göz kuralı:** içerik birleştirme isteklerinde diğer üyenin onayı şart olsun mu?
   `CODEOWNERS` eklensin mi?
4. ✓ **Risale'de yer bilgisi** (K-043: cümle kimliği yeter): e-Risale cümle kimliği (`metin_id`) esas yer bilgisi sayılsın, basılı
   sayfa isteğe bağlı olsun mu? Kabul edilirse 8 doğrulama notu kapanır.
5. **İş takibi:** tekrar eden doğrulama işleri GitHub Issues'a taşınsın mı?
6. **Manevi kart sayfaları:** Maddi'deki gibi kart başına sayfa yapılsın mı?
7. ✓ **Hakemler** (K-041: bilimde öğrenci; ilahiyat, Risale ve bilimde danışman): bilim ve ilahiyat/Risale hakemleri kimler olacak?
