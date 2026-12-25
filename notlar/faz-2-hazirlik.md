# Faz 2 hazırlık denetimi · 2026-12-25

Faz 2'de olgular bilimsel yasalara bağlanacak (K-040, K-049). Bu not, yapının buna ne kadar hazır olduğunu, eksikleri ve
karar bekleyenleri toplar. Sayıların güncel hâli Durum sayfasındadır.

## Hazır olanlar

- **Manevi kanat tek yapıda (K-076):** Sözler'in 35 çizgesi; her düğüm andığı ayet, isim ve olguyu kendinde taşır. Bir
  olgudan yasaya bağ kurulunca, o olguyu anan düğümlerin ayet ve isimleri bağın öbür ucunda hazırdır.
- **Olgular:** sözlükteki 124 olgunun hepsi en az bir çizgede anılıyor (1090 atıf); 1061'inde metnin vurguladığı özellik
  yazılı (K-051).
- **İlişki haritası:** ayet ve isim, Sözler, olgular ve yasalar sütunları hazır; bağ kurulunca son sütun kendiliğinden
  bağlanır.

## Manevi kanatta kalanlar

**1. Olgu düğümleri.** 337 olgu düğümünün 336'sı sözlükteki bir olguya bağlı. Kalan biri Onuncu Söz'de âsi kavimlere gelen
azaplar (`h2-o7`): metin orada tabiî bir hâdise anmıyor, türü (olgu mu, şahit mi) danışman kararı. Daha önce bağlanmış 26
düğümde (29 atıf; 24'ü Onuncu, 2'si İkinci Söz) özellik boş; Faz 2'de yasaya bağı özellik taşıdığı için yazılmalı.

**2. Onuncu Söz'de isimler yalnız kapı düzeyinde.** Öteki çizgelerde metnin gövdesindeki isimler de düğümlerde yazılı;
Onuncu Söz'de kapıların unvanındaki isimler var, gövdede anılanlar (ör. Dokuzuncu Hakikat'in başındaki Kadîr-i Rahîm,
Alîm-i Hakîm) yok.

**3. Onay.** 35 çizgenin hepsi taslak.

## Bilim kanadında kalanlar

**4. Olgudan yasaya bağ türü yok.** `sema/baglanti.schema.json` uç olarak yalnız yasa kabul ediyor. Değişiklik küçük: şema,
tür, doğrulayıcı ve keşif yöntemi; Olgular sayfası ve harita bağı okumaya hazır.

**5. Bilim kanadı olguların gerisinde.** 124 olgunun 46'sının alanında hiç yasa kartı yok.

| Alan | Olgu | Atıf | Yasa kartı |
|---|---:|---:|---:|
| biyoloji | 66 | 547 | 0 |
| yer ve uzay | 31 | 413 | 2 |
| mekanik | 19 | 114 | 8 |
| kimya | 17 | 96 | 1 |
| optik ve dalgalar | 16 | 148 | 1 |
| termodinamik | 12 | 82 | 4 |
| elektromanyetizma | 5 | 31 | 7 |
| bilgi ve sinyal | 4 | 23 | 0 |
| mühendislik | 3 | 14 | 1 |
| istatistiksel fizik | 1 | 4 | 3 |

(Bir olgu birden çok alanda sayılabilir.) En çok atıf karşılayacak kartlar, ekip önerisi olarak:

| Yasa kartı (öneri) | Karşılayacağı olgular | Atıf |
|---|---|---:|
| Genetik kod ve kalıtım | tohumun ağacı taşıması, canlı türleri, büyümede biçimlenme, insanın şekillenmesi, doğum ve nesil, sîmâların farklılığı | 106 |
| Dünya'nın dönmesi ve eksen eğikliği | mevsimler, gece-gündüz, yerkürenin hareketi, günün vakitleri | 102 |
| Yıldızların ışıması | Güneş, yıldızlar | 92 |
| Buharlaşma ve yoğuşma | bulut ve yağmur, ırmakların kaynağı, pınar, kar | 49 |
| Levha hareketleri | dağlar, sarsıntı, yer kabuğunun oluşumu | 32 |
| Yansıma yasası | Güneş'in aksi, aynalarda aks | 30 |
| Fotosentez | topraktan bitkiler, ağacın meyveye yönelmesi | 30 |

MR listesinden kalan kartlar (öğrenci): süperiletkenlik, Biot-Savart, Fourier dönüşümü, Nyquist-Shannon, Fick yasası ve
Einstein difüzyon bağıntısı. Kudret sırlarının temsilleri için kaldıraç (`notlar/baglanti-onerileri.md` C).

## Karar bekleyenler (danışman)

1. **Bağ türü.** Öneri: `aciklar` (yasa → olgu: yasa, olgunun metinde vurgulanan özelliğini açıklar). Bağda özellik yazılır,
   `kuran: ekip_yorumu`. `ispatlar` ve `onceden_haber_verir` dışarıda kalır (K-003).
2. **Hakem.** Olgu → yasa bağı bütünüyle bilimsel bir iddiadır. Öneri: bilim alanından bir onay yetsin; yasayı doğrudan
   ayete ya da isme bağlayan bir bağ kurulmaz, o bağ hep çizgeden geçer.
3. **Rol.** Olgu bir hakikatin dayanağı da olabilir, yalnız bir benzetmesi de. Öneri: çizgede `temsil` düğümündeki olgu
   örnek, ötekiler dayanak sayılsın; önce dayanaklar bağlansın.

## Önerilen sıra

1. Manevi kanatta kalan 1 ve 2: Onuncu Söz'ün özellikleri ve isimleri tamamlanır (öneri sohbette, danışman onayından sonra dosyaya).
2. Çizgelerin danışman okuması ve onayı.
3. Bilim kanadı: yukarıdaki yedi yasa kartı (öğrenci).
4. Kararlar 1–3, ardından şema ve araçlar.
5. İlk bağlar yasası hazır olgulardan: `notlar/baglanti-onerileri.md` A. Küçük bir grup iki kişiyle gözden geçirilir, usul
   oturunca genişletilir.
