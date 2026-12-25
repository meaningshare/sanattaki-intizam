# Faz 2 hazırlık denetimi · 2026-12-25

Faz 2'de olgular bilimsel yasalara bağlanacak (K-040, K-049). Bu not, yapının buna ne kadar hazır olduğunu,
eksikleri ve karar bekleyenleri toplar. Sayıların güncel hâli Durum sayfasındadır.

## Hazır olanlar

- **Manevi kanat:** Sözler'in 35 çizgesi tamam; 126 olgunun hepsi bir kartta ya da çizgede anılıyor (1121 atıf).
- **Bağın taşıyıcısı:** olgu atıflarının 1092'sinde metnin vurguladığı özellik yazılı (K-051).
- **Kart–kart bağları:** geçici bir kopyada beş örnek bağla (yasa–yasa, ayet → yasa, yasa → ayet, hadis → yasa)
  denendi: doğrulayıcı, veritabanı, site, hakem sayımı ve keşif adayları doğru çalışıyor.

## Eksikler

**1. Olgu → yasa bağı henüz yazılamıyor.** `sema/baglanti.schema.json` uç olarak yalnız yasa, ayet ve hadis
kabul ediyor; `baglanti_turleri.yaml`'da olgudan yasaya bir tür yok. Olgular veritabanında düğüm olduğu için
değişiklik küçük: şema, tür, doğrulayıcı, Olgular sayfası (bugün sabit "Faz 2'de kurulacak" yazıyor) ve keşif
yöntemi (bugün yalnız kart çiftlerini öneriyor). Çizgeler ise düğüm tablosunda değil; çizgeden bağ kurulacaksa
onların da eklenmesi gerekir.

**2. Bilim kanadı olguların gerisinde.** 126 olgunun 46'sının alanında hiç yasa kartı yok.

| Alan | Olgu | Atıf | Yasa kartı |
|---|---:|---:|---:|
| biyoloji | 66 | 538 | 0 |
| yer ve uzay | 31 | 434 | 2 |
| optik ve dalgalar | 16 | 158 | 1 |
| mekanik | 20 | 127 | 8 |
| kimya | 19 | 100 | 1 |
| termodinamik | 12 | 85 | 4 |
| elektromanyetizma | 5 | 33 | 7 |
| bilgi ve sinyal | 4 | 24 | 0 |
| mühendislik | 3 | 16 | 1 |
| istatistiksel fizik | 1 | 4 | 3 |

(Bir olgu birden çok alanda sayılabilir.) MR'dan gelen yasalar olguların en az olduğu alanlarda toplanıyor.
En çok atıf karşılayacak kartlar, ekip önerisi olarak:

| Yasa kartı (öneri) | Karşılayacağı olgular | Atıf |
|---|---|---:|
| Dünya'nın dönmesi ve eksen eğikliği | mevsimler, gece-gündüz, yerkürenin hareketi, günün vakitleri | 106 |
| Genetik kod ve kalıtım (C7) | tohumun ağacı taşıması, canlı türleri, büyümede biçimlenme, insanın şekillenmesi, doğum ve nesil, sîmâların farklılığı | 99 |
| Yıldızların ışıması | Güneş, yıldızlar | 94 |
| Buharlaşma ve yoğuşma | bulut ve yağmur, ırmakların kaynağı, pınar, kar | 55 |
| Levha hareketleri | dağlar, sarsıntı, yer kabuğunun oluşumu | 34 |
| Yansıma yasası (C3, C4) | Güneş'in aksi, aynalarda aks | 32 |
| Fotosentez | topraktan bitkiler, ağacın meyveye yönelmesi | 28 |

**3. Birkaç eski çizgede olgu düğümü eksik.** 337 olgu düğümünün 31'i sözlükteki bir olguya bağlı değil (24'ü
Onuncu Söz'de; ötekiler Birinci, İkinci, Dokuzuncu Söz); 29 olgu atfında özellik boş (27'si Onuncu Söz'de, 2'si
İkinci Söz'de). Bunlar bağlanmadan Faz 2'de görünmez.

**4. Çizgede rol yok.** K-051 "önce dayanak olan olgular bağlanır" der; rol (`dayanak`, `ornek`) yalnız kart
atıflarında yazılı. Çizgede düğüm türünden okunabilir: `temsil` düğümü örnek, ötekiler dayanak.

**5. Onay akışı işlemiyor.** 168 kartın 1'i onaylı, 35 çizgenin hepsi taslak. Ayet kartlarındaki 158 açık notun
113'ü iş değil künye ("Kart Risale'nin açıkladığı ayet için açıldı"); aynı bilgi tefsir notunun cümle
kimliğinde var. Açık not kartın onaylanmasını engellediği için bu notlar 87 kartı gereksiz yere tutuyor. Dokuz not
da bitmiş taramayı bekliyor ("tarama oralara gelince notlar eklenecek").

## Karar bekleyenler (danışman)

1. **Bağ türü.** Öneri: `aciklar` (yasa → olgu: yasa, olgunun metinde vurgulanan özelliğini açıklar). Bağda özellik
   yazılır, `kuran: ekip_yorumu`. `ispatlar` ve `onceden_haber_verir` dışarıda kalır (K-003).
2. **Hakem.** Olgu → yasa bağı bütünüyle bilimsel bir iddiadır. Öneri: bilim alanından bir onay yetsin; K-006'nın iki
   hakemi yasayı ayet ya da hadise doğrudan bağlayan bağlarda kalsın.
3. **Rol.** Dördüncü eksikteki okuma kabul mü?
4. **Künye notları** kartlardan kaldırılsın mı?
5. **Önceki incelemeden kalanlar (K-037):** içerik isteklerinde ikinci göz şart mı; tekrar eden işler GitHub Issues'a
   taşınsın mı; ayet kartlarına ayrı sayfa yapılsın mı?

## Önerilen sıra

1. Eksik 3: Onuncu Söz ve üç eski çizgenin olgu düğümleri tamamlanır (danışman onayıyla).
2. Kararlar 1–3, ardından şema ve araçlar.
3. İlk bağlar yasası hazır olgulardan: yörüngeler, gezegenler, çekim kuvvetleri, gemilerin yüzmesi, suyun donarken
   genleşmesi. Küçük bir grup iki kişiyle gözden geçirilir, usul oturunca genişletilir.
4. Bu arada öğrenci yukarıdaki yedi yasa kartını açar.
5. `notlar/baglanti-onerileri.md` A ve B: ayet–yasa bağları.
