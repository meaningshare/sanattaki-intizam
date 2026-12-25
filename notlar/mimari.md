# Veri mimarisi

Kayıtlar: K-021 (mimari), K-023 (kavram ve keşif), K-049 (olgu), K-072 ve K-073 (çizgeler), K-076 (ayet ve isim çizgenin
sol tarafında).

## Yapı

```
  Kur'an ve Esmâ            Risale-i Nur (köprü)                 Bilim
  ayet ──┐          ┌── çizge düğümü ──► olgu ── (Faz 2) ──► yasa
  isim ──┴──────────┘   hakikat, temsil, çözüm, netice…
```

Merkez Sözler'in çizgeleridir. Düğüm, metnin o yerde andığı ayeti, ismi ve olguyu kendinde taşır; ayet ve isim için ayrı
kart ya da dosya yoktur. Bir ayetin ya da ismin nerede geçtiği düğümlerden derlenir.

## İlkeler

1. **Her bilginin nereden geldiği bellidir.** Çizgenin her düğümü e-Risale cümle kimliği taşır; yasa kartının her değeri
   kaynakçaya, her bağlantı kimin kurduğuna bağlıdır.
2. **Doğruluğun tek kaynağı git'tir.** İnsanın yazdığı her şey YAML dosyasıdır. Veritabanı ve site bunlardan **derlenir**;
   elle değiştirilmez.
3. **Metin depoda tutulmaz.** Risale metni eklentiyle okunur ve doğrulanır, depoda ekip sözüyle öz ve cümle kimliği durur;
   ayetin metni ve meali için site quran.com'a bağlar.
4. **Makine önerir, insan karar verir.** Keşif yöntemlerinin önerdiği her ilişki bir *aday*dır; incelenmeden bağlantı olmaz.

## Dosyalar

| Yer | İçerik | Kim |
|---|---|---|
| `cizgeler/sozler/<no>.yaml` | Çizgeler (K-072): bölümün mana, temsil ve olguları; her düğümde cümle kimliği, varsa ayet, isim ve olgu | danışman |
| `esmalar/esmalar.yaml` | İsim listesi: ad ve metindeki öteki yazımları (K-076) | danışman |
| `maksadlar/maksadlar.yaml` | Kur'an'ın dört asıl maksadı (K-067) | danışman |
| `olgular/olgular.yaml` | Olgu sözlüğü (K-049): ad, tek cümlelik tanım, bilim alanları | ikisi |
| `kartlar/yasa/` | Yasa kartları, her biri ayrı YAML | öğrenci |
| `kavramlar/kaliplar.yaml` | Yasaların matematiksel kalıpları (K-023) | öğrenci |
| `baglantilar/*.yaml` | İncelenmiş bağlantılar; Faz 2'ye kadar boş (K-040) | ikisi |
| `adaylar/kararlar.yaml` | Reddedilen ve ertelenen keşif adayları | inceleyen |

## Kimlikler

| Ne | Kimlik | Örnek |
|---|---|---|
| Çizge | `cizge.<eser>.<no>`; düğüm çizge içinde tekil | `cizge.sozler.10`, düğüm `h9-o1` |
| Risale cümlesi | e-Risale cümle kimliği (`metin_id`, K-016) | `sozler/29/.../c011` |
| Ayet | sure adı ve ayet; veritabanında sure ve ayet numarası | `Rûm 17-18` → 30, 17, 18 |
| İsim | metindeki yazım; listede kimlik | `Sâni'-i Hakîm` → `esma.sani`, `esma.hakim` |
| Olgu, maksat, kavram | `olgu.<kimlik>`, `maksad.<kimlik>`, `kavram.<kimlik>` | `olgu.gunes` |
| Yasa kartı | `yasa.<ad>` | `yasa.larmor` |
| Keşif adayı | `yontem:kart1~kart2` (alfabetik) | `ortak_kavram:yasa.larmor~yasa.manyetik-rezonans` |

İsim yazımı kelime kelime çözülür: izafet eki atılır (`Kadîr-i` → Kadîr), isim olmayan sözler (`Zât-ı`, `Mutlak`) atlanır,
şapka korunur (Hakîm ile Hâkim ayrıdır). Hiçbir isme çözülemeyen yazım, listenin `unvanlar` alanında değilse hatadır.

## Veritabanı (derlenen)

`python araclar/vt_derle.py` → `ciktilar/nizam.db` (SQLite; şema `araclar/vt_sema.sql`). Site sayfalarını
`araclar/site_uret.py` buradan üretir; GitHub `main`'e her birleştirmede ikisini de derleyip yayınlar.

| Tablo / görünüm | Ne tutar |
|---|---|
| `cizge`, `cizge_dugum` | Çizge başına bir satır (tamamı JSON), düğüm başına bir satır (üst, sıra, tür, etiket, özellik, cümle kimlikleri) |
| `cizge_ayet`, `cizge_esma` | Çizgenin sol tarafı: düğümün andığı ayetler (sure, ilk, son, ad) ve isimler (kimlik ve metindeki yazım) |
| `cizge_olgu`, `cizge_maksad` | Düğümün olguları (özelliğiyle) ve çizgenin maksatları (birebir ifade, cümle kimliği) |
| `dugum`, `dugum_ara` | Yasa kartları, kavramlar, olgular, isimler, maksatlar; tam metin arama |
| `dugum_kavram`, `kavram_ust`, `maksad_ust` | Yasanın kavram bağı; sözlüklerin üst bağları |
| `kenar`, `baglanti_turu` | İncelenmiş bağlantılar ve türleri |
| `aday`, `yontem_basarisi` | Keşif adayları ve yöntem başına isabet |
| `iliski` | Bütün ilişkiler tek görünümde |

Bakmak için: Windows'ta **DB Browser for SQLite**, ya da `pip install datasette` ve `datasette ciktilar/nizam.db`.

## Keşif döngüsü (K-023)

```
 yasa kartları + kavramlar
            │  araclar/kesif.py (her derlemede)
            ▼
    aday  ──(insan inceler)──►  kabul  → baglantilar/*.yaml  (aday: {kimlik, yontem, skor})
            │                   ret / erteleme → adaylar/kararlar.yaml
            ▼
   yontem_basarisi: isabet = kabul / (kabul + ret)
```

Yalnız aralarında tanımlı bir bağlantı türü olan çiftler önerilir; dışlanan türler (K-003) hiçbir zaman önerilmez. Kanıtı
ancak ekip yorumuna dayanak olabilen yöntemler yalnız metinle kurulabilen türleri önermez (K-037).

| Yöntem | Ne yapar | Durum |
|---|---|---|
| `ortak_kavram` | Aynı kavrama bağlı yasalar; aynı kalıbı paylaşıyorlarsa `ayni_kalip` önerir | çalışıyor |
| `metin_benzerligi` | Yasa kartlarının Türkçe metinlerinde TF-IDF benzerliği | çalışıyor |
| `anlamsal` | Olgu (özelliğiyle) ile yasa arasında çok dilli gömme modeliyle anlam benzerliği | Faz 2'de, sunucuda |

## Yol haritası

1. **Faz 2 bağı:** olgu → yasa (`notlar/faz-2-hazirlik.md`).
2. **Anlamsal yöntem:** olgunun özelliğiyle yasanın çalışma prensibi arasında aday üretimi; model ve sürüm kaydedilir.
3. **Hakem uyumu:** bağlantılara iki hakemin bağımsız kararları; Cohen's kappa veritabanında bir görünüm olarak.
