-- Sanattaki İntizam veritabanı şeması (K-021)
--
-- Bu veritabanı DERLENİR: doğruluğun kaynağı git'teki YAML dosyaları ve korpus kaydıdır
-- (kaynaklar/korpuslar.yaml). Veritabanında elle değişiklik yapılmaz; her derlemede baştan kurulur.
-- Derleyen: araclar/vt_derle.py. Okumak için: sqlite3, DB Browser for SQLite veya Datasette.

PRAGMA foreign_keys = ON;

-- Derleme bilgisi: tarih, git sürümü, şema sürümü
CREATE TABLE meta (
    anahtar TEXT PRIMARY KEY,
    deger   TEXT
);

-- Kaynak katmanı ---------------------------------------------------------------

-- Okunan her korpus: sürüm, lisans, sha256 (kaynaklar/korpuslar.yaml + indirilen dosya)
CREATE TABLE korpus (
    ad         TEXT PRIMARY KEY,
    baslik     TEXT,
    tur        TEXT,            -- kuran_metni | kuran_morfoloji | ...
    surum      TEXT,
    sha256     TEXT,
    lisans     TEXT,
    lisans_url TEXT,
    atif       TEXT,
    yayin      TEXT,            -- evet | hayir (yayınlanan veritabanına girer mi)
    satir_sayisi INTEGER,       -- veritabanına giren kayıt (ayet, kelime parçası...) sayısı
    lisans_notu TEXT            -- kaynağın kendi lisans notu, olduğu gibi (ör. Tanzil dosyasının sonu)
);

CREATE TABLE sure (
    numara      INTEGER PRIMARY KEY,
    ayet_sayisi INTEGER NOT NULL
);

-- Kur'an metni; aynı ayetin farklı korpuslardaki metni ayrı satırdır.
-- metin: kaynağındaki gibi, değiştirilmeden. iskelet: arama ve karşılaştırma için türetilmiş
-- harf iskeleti (hareke ve işaretler atılmış). besmele_ofset: metin besmeleyle başlıyorsa
-- ayetin asıl başladığı karakter konumu (Tanzil), yoksa 0.
CREATE TABLE ayet (
    sure          INTEGER NOT NULL REFERENCES sure(numara),
    ayet          INTEGER NOT NULL,
    korpus        TEXT    NOT NULL REFERENCES korpus(ad),
    metin         TEXT    NOT NULL,
    besmele_ofset INTEGER NOT NULL DEFAULT 0,
    iskelet       TEXT    NOT NULL,
    PRIMARY KEY (sure, ayet, korpus)
);

-- Harf iskeleti üzerinde tam metin arama: SELECT * FROM ayet_ara WHERE ayet_ara MATCH '...'
CREATE VIRTUAL TABLE ayet_ara USING fts5(
    iskelet, sure UNINDEXED, ayet UNINDEXED, korpus UNINDEXED
);

-- Mealler; aynı ayetin farklı korpuslardaki meali ayrı satırdır. Bazı baskılar birbirine bağlı
-- ayetleri tek cümleyle çevirip cümleyi her ayete yazar (ör. quran.ai tr-diyanet).
CREATE TABLE meal (
    sure   INTEGER NOT NULL REFERENCES sure(numara),
    ayet   INTEGER NOT NULL,
    korpus TEXT    NOT NULL REFERENCES korpus(ad),
    metin  TEXT    NOT NULL,
    PRIMARY KEY (sure, ayet, korpus)
);
CREATE VIRTUAL TABLE meal_ara USING fts5(
    metin, sure UNINDEXED, ayet UNINDEXED, korpus UNINDEXED, tokenize = 'unicode61 remove_diacritics 2'
);

-- Hadisler (sunnah.com, K-024): metin, bab ve dereceler kaynağındaki gibi
CREATE TABLE hadis (
    id         INTEGER PRIMARY KEY,
    koleksiyon TEXT NOT NULL,
    numara     TEXT NOT NULL,
    korpus     TEXT NOT NULL REFERENCES korpus(ad),
    kitap_no   TEXT,
    bab_no     TEXT,
    bab_ar     TEXT,
    bab_en     TEXT,
    arapca     TEXT,
    ingilizce  TEXT,
    dereceler  TEXT,              -- JSON: [{dil, derecelendiren, derece}]
    url        TEXT,
    UNIQUE (korpus, koleksiyon, numara, kitap_no)
);
CREATE INDEX hadis_kimlik ON hadis(koleksiyon, numara);
CREATE VIRTUAL TABLE hadis_ara USING fts5(
    metin, koleksiyon UNINDEXED, numara UNINDEXED, korpus UNINDEXED, tokenize = 'unicode61 remove_diacritics 2'
);

-- Kelime ve kök (Quranic Arabic Corpus; dosya elle konduysa dolar)
CREATE TABLE kelime_parcasi (
    sure       INTEGER NOT NULL,
    ayet       INTEGER NOT NULL,
    kelime     INTEGER NOT NULL,
    parca      INTEGER NOT NULL,
    bicim_bw   TEXT,             -- Buckwalter harf çevirisi
    etiket     TEXT,             -- N, V, P, PRON ...
    tip        TEXT,             -- PREFIX | STEM | SUFFIX
    pos        TEXT,
    lemma_bw   TEXT,
    kok_bw     TEXT,
    kok        TEXT,             -- kök, Arap harfleriyle
    ozellikler TEXT,             -- ham özellik dizisi
    PRIMARY KEY (sure, ayet, kelime, parca)
);
CREATE INDEX kelime_parcasi_kok ON kelime_parcasi(kok);
CREATE INDEX kelime_parcasi_lemma ON kelime_parcasi(lemma_bw);

-- Aynı ayetin iki korpustaki metninin karşılaştırılması: Kur'an metni (quran.ai önbelleği ↔ Tanzil,
-- harf iskeletinde) ve meal (quran.ai Diyanet ↔ Tanzil Diyanet, sadeleştirilmiş metinde)
CREATE TABLE capraz_denetim (
    sure      INTEGER NOT NULL,
    ayet      INTEGER NOT NULL,
    korpus_a  TEXT NOT NULL,
    korpus_b  TEXT NOT NULL,
    tur       TEXT NOT NULL,      -- kuran_metni | meal
    esit      INTEGER NOT NULL,   -- 1: aynı (Kur'an: harf iskeleti; meal: büyük-küçük harf ve boşluk dışında)
    benzerlik REAL,               -- 0..1 (difflib oranı)
    PRIMARY KEY (sure, ayet, korpus_a, korpus_b)
);

-- Bilgi çizgesi ----------------------------------------------------------------

-- Düğümler: kartlar (yasa, ayet, hadis), kavramlar ('kavram.<kimlik>') ve olgular ('olgu.<kimlik>', K-049)
CREATE TABLE dugum (
    id      TEXT PRIMARY KEY,
    tur     TEXT NOT NULL,       -- yasa | ayet | hadis | kavram | olgu | esma | maksad
    ad_tr   TEXT,
    ad_en   TEXT,
    oz_tr   TEXT,
    oz_en   TEXT,
    durum   TEXT,
    sorumlu TEXT,
    dosya   TEXT,                -- depodaki YAML dosyası
    veri    TEXT NOT NULL        -- kartın/kavramın tamamı (JSON)
);
CREATE INDEX dugum_tur ON dugum(tur);

-- Kartların içeriğinde tam metin arama (Türkçe; düzeltme işaretleri yok sayılır)
CREATE VIRTUAL TABLE dugum_ara USING fts5(
    id UNINDEXED, tur UNINDEXED, metin, tokenize = 'unicode61 remove_diacritics 2'
);

-- Kavram hiyerarşisi (dar → geniş)
CREATE TABLE kavram_ust (
    kavram TEXT NOT NULL REFERENCES dugum(id),
    ust    TEXT NOT NULL REFERENCES dugum(id),
    PRIMARY KEY (kavram, ust)
);

-- Kartın kavrama bağı ve nereden geldiği: 'kart' (kartın kavramlar alanı) veya
-- 'eslesme:<alan>' (sözlükteki etiket eşlemesi, ör. eslesme:yasa.kalip)
CREATE TABLE dugum_kavram (
    dugum  TEXT NOT NULL REFERENCES dugum(id),
    kavram TEXT NOT NULL REFERENCES dugum(id),
    nereden TEXT NOT NULL,
    PRIMARY KEY (dugum, kavram, nereden)
);

-- Kartın vurguladığı maddi olgular (K-049): olgu düğümü 'olgu.<kimlik>'; veçhe ve cümle kimliği varsa;
-- metnin olguda vurguladığı özellik ve olgunun hakikatteki rolü: dayanak | ornek (K-051)
CREATE TABLE dugum_olgu (
    dugum    TEXT NOT NULL REFERENCES dugum(id),
    olgu     TEXT NOT NULL REFERENCES dugum(id),
    vech     TEXT,
    metin_id TEXT,
    ozellik  TEXT,
    rol      TEXT,
    esma_notu TEXT              -- 'isim bağlamda anılmıyor' (K-053)
);
CREATE INDEX dugum_olgu_olgu ON dugum_olgu(olgu);

-- Esmâ (K-053): olgunun dayandığı isim, bağlamda metnin andığı sözle; dugum olguyu anan kart,
-- yer_metin_id olgunun geçtiği yer, kaynak ismin anıldığı cümle kimliği ya da ayet kelimeleri
CREATE TABLE esma_atif (
    esma         TEXT NOT NULL REFERENCES dugum(id),
    olgu         TEXT NOT NULL REFERENCES dugum(id),
    dugum        TEXT REFERENCES dugum(id),
    vech         TEXT,
    yer_metin_id TEXT,
    ifade        TEXT NOT NULL,
    kaynak       TEXT NOT NULL
);
CREATE INDEX esma_atif_esma ON esma_atif(esma);
CREATE INDEX esma_atif_olgu ON esma_atif(olgu);

-- Risale'nin bir isme dayandırdığı fen (K-053; Yirminci Söz'ün İkinci Makamı, Otuzikinci Söz)
-- Fen ile bilim alanı (K-061): Risale'nin adını andığı fen, karşılık geldiği bilim alanı (ekip okuması)
CREATE TABLE fen_alan (
    fen  TEXT NOT NULL,   -- fennin adı (esma_fen.fen ile aynı)
    alan TEXT NOT NULL
);

CREATE TABLE esma_fen (
    esma     TEXT NOT NULL REFERENCES dugum(id),
    fen      TEXT NOT NULL,
    ifade    TEXT NOT NULL,
    metin_id TEXT NOT NULL
);

-- Cevşenü'l-Kebîr (K-054): ismin Cevşen'deki yeri (olgu boş) ve Cevşen'in bir olguyu andığı ifade ile çağırdığı isim
CREATE TABLE esma_cevsen (
    esma     TEXT NOT NULL REFERENCES dugum(id),
    olgu     TEXT REFERENCES dugum(id),
    bab      INTEGER NOT NULL,
    metin_id TEXT NOT NULL,
    ifade    TEXT NOT NULL
);
CREATE INDEX esma_cevsen_esma ON esma_cevsen(esma);
CREATE INDEX esma_cevsen_olgu ON esma_cevsen(olgu);

-- Manevi çekirdekler (K-067): maksad sözlüğü (düğümler 'maksad.<kimlik>'); çizgelerin maksatları cizge_maksad'da
CREATE TABLE maksad_ust (
    maksad TEXT NOT NULL REFERENCES dugum(id),   -- ikinci kattaki düğüm
    ust    TEXT NOT NULL REFERENCES dugum(id)    -- bağlı olduğu maksat
);

-- Çizgeler (K-072, K-073): Risale-i Nur'un her bölümü, metnin kendi düzeniyle bir düğüm ağacı; her düğümde cümle
-- kimlikleri. Olgu düğümleri Faz 2'de yasalara bağlanacak.
CREATE TABLE cizge (
    id       TEXT PRIMARY KEY,   -- cizge.<eser>.<no>
    bolum    TEXT NOT NULL,      -- eklentideki bölüm yolu (ör. sozler/10)
    ad_tr    TEXT NOT NULL,
    durum    TEXT NOT NULL,
    sorumlu  TEXT,
    dosya    TEXT NOT NULL,
    veri     TEXT NOT NULL       -- çizgenin tamamı (JSON)
);
CREATE TABLE cizge_dugum (
    cizge    TEXT NOT NULL REFERENCES cizge(id),
    id       TEXT NOT NULL,      -- çizge içinde tekil
    ust      TEXT,               -- ağaçtaki üst düğüm
    sira     INTEGER NOT NULL,   -- dosyadaki sıra
    tur      TEXT NOT NULL,      -- hakikat | temsil | cozum | olgu | ister | eksik | netice | sahit | vazife | soru | not
    etiket   TEXT NOT NULL,
    ozellik  TEXT,               -- olgu: metnin vurguladığı özellik (K-051)
    metin_id TEXT NOT NULL,      -- cümle kimlikleri (JSON listesi)
    PRIMARY KEY (cizge, id)
);
CREATE INDEX cizge_dugum_tur ON cizge_dugum(tur);
-- Çizge düğümünün andığı olgular (olgu sözlüğü, K-049): Olgular sayfası ve Faz 2 köprüsü
CREATE TABLE cizge_olgu (
    cizge    TEXT NOT NULL REFERENCES cizge(id),
    dugum    TEXT NOT NULL,
    olgu     TEXT NOT NULL REFERENCES dugum(id),
    ozellik  TEXT
);
CREATE INDEX cizge_olgu_olgu ON cizge_olgu(olgu);
-- Çizge düğümünün andığı isimler (sözlükte bulunanlar; metindeki adıyla)
CREATE TABLE cizge_esma (
    cizge    TEXT NOT NULL REFERENCES cizge(id),
    dugum    TEXT NOT NULL,
    esma     TEXT NOT NULL REFERENCES dugum(id),
    ad       TEXT NOT NULL
);
CREATE INDEX cizge_esma_esma ON cizge_esma(esma);
-- Çizgenin andığı maksatlar (K-067): birebir ifade, cümle kimliği, gösterildiği düğüm
CREATE TABLE cizge_maksad (
    cizge    TEXT NOT NULL REFERENCES cizge(id),
    maksad   TEXT NOT NULL REFERENCES dugum(id),
    ifade    TEXT NOT NULL,
    metin_id TEXT NOT NULL,
    dugum    TEXT
);
CREATE INDEX cizge_maksad_maksad ON cizge_maksad(maksad);

-- Kartın andığı hadisler (sunnah.com kimliği; hadis kartının 'sunnah' alanı, rol 'kart')
CREATE TABLE dugum_hadis (
    dugum      TEXT NOT NULL REFERENCES dugum(id),
    koleksiyon TEXT NOT NULL,
    numara     TEXT NOT NULL,
    rol        TEXT NOT NULL,
    PRIMARY KEY (dugum, koleksiyon, numara, rol)
);

-- Kartın andığı ayetler: rol 'kart' (ayet kartının kapsadığı; derleme kartında veçhelerinki) veya 'atif'
-- (hadis kartının kuran_atiflari alanı)
CREATE TABLE dugum_ayet (
    dugum TEXT NOT NULL REFERENCES dugum(id),
    sure  INTEGER NOT NULL,
    ayet  INTEGER NOT NULL,
    rol   TEXT NOT NULL,
    PRIMARY KEY (dugum, sure, ayet, rol)
);

CREATE TABLE baglanti_turu (
    ad             TEXT PRIMARY KEY,
    aciklama       TEXT,
    kaynak_turleri TEXT,          -- JSON listesi
    hedef_turleri  TEXT,          -- JSON listesi
    yonlu          INTEGER,
    kuran_zorunlu  TEXT
);

-- İncelenmiş bağlantılar (baglantilar/*.yaml)
CREATE TABLE kenar (
    id          INTEGER PRIMARY KEY,
    kaynak      TEXT NOT NULL REFERENCES dugum(id),
    hedef       TEXT NOT NULL REFERENCES dugum(id),
    tur         TEXT NOT NULL REFERENCES baglanti_turu(ad),
    kuran       TEXT NOT NULL,    -- kaynak_metin | klasik_tefsir | ekip_yorumu
    dayanak     TEXT,
    guven       TEXT,
    metin_id    TEXT,
    onay_sayisi INTEGER NOT NULL,
    onayli      INTEGER NOT NULL, -- hakem onayları yeterli mi (K-006)
    aday        TEXT,             -- bir keşif adayından doğduysa adayın kimliği
    aciklama    TEXT,             -- bağlantının 'not' alanı
    dosya       TEXT,
    sira        INTEGER
);
CREATE INDEX kenar_kaynak ON kenar(kaynak);
CREATE INDEX kenar_hedef ON kenar(hedef);

-- Keşif katmanı ----------------------------------------------------------------

-- Yöntemlerin önerdiği bağlantı adayları (incelenmemiş öneri; iddia değildir)
CREATE TABLE aday (
    kimlik        TEXT PRIMARY KEY,  -- yontem:kart1~kart2
    yontem        TEXT NOT NULL,
    a             TEXT NOT NULL REFERENCES dugum(id),
    b             TEXT NOT NULL REFERENCES dugum(id),
    skor          REAL NOT NULL,
    tur_onerisi   TEXT,
    olasi_turler  TEXT,              -- JSON: [{tur, kaynak, hedef, yalniz_kaynak_metin}]
    kanit         TEXT,              -- JSON: neden önerildi
    durum         TEXT NOT NULL,     -- bekliyor | kabul | bagli | reddedildi | ertelendi
    karar_gerekce TEXT,
    karar_veren   TEXT,
    karar_tarihi  TEXT
);
CREATE INDEX aday_durum ON aday(durum);

-- Yöntem başına isabet: kabul / (kabul + ret). 'bagli': kartlar zaten (yöntemden bağımsız)
-- bağlıydı; yöntemin bilinen bağları yeniden bulma oranı için.
CREATE VIEW yontem_basarisi AS
SELECT yontem,
       COUNT(*)                                   AS onerilen,
       SUM(durum = 'bekliyor')                    AS bekleyen,
       SUM(durum = 'kabul')                       AS kabul,
       SUM(durum = 'reddedildi')                  AS ret,
       SUM(durum = 'ertelendi')                   AS ertelenen,
       SUM(durum = 'bagli')                       AS zaten_bagli,
       ROUND(1.0 * SUM(durum = 'kabul') / NULLIF(SUM(durum IN ('kabul', 'reddedildi')), 0), 3) AS isabet
FROM aday GROUP BY yontem;

-- Bütün ilişkiler tek görünümde: incelenmiş bağlantılar, kavram ve olgu bağları, çizgelerin olgu, isim ve maksatları, bekleyen adaylar
CREATE VIEW iliski AS
SELECT kaynak AS a, hedef AS b, tur, 'baglanti' AS katman, kuran AS nereden, guven AS ayrinti FROM kenar
UNION ALL
SELECT dugum, kavram, 'kavram', 'kavram', nereden, NULL FROM dugum_kavram
UNION ALL
SELECT DISTINCT dugum, olgu, 'olgu', 'olgu', vech, metin_id FROM dugum_olgu
UNION ALL
SELECT DISTINCT esma, olgu, 'esma', 'esma', ifade, kaynak FROM esma_atif
UNION ALL
SELECT DISTINCT esma, olgu, 'esma', 'cevsen', ifade, metin_id FROM esma_cevsen WHERE olgu IS NOT NULL
UNION ALL
SELECT DISTINCT cizge, maksad, 'maksad', 'cizge', ifade, metin_id FROM cizge_maksad
UNION ALL
SELECT DISTINCT cizge, olgu, 'olgu', 'cizge', dugum, ozellik FROM cizge_olgu
UNION ALL
SELECT DISTINCT esma, cizge, 'esma', 'cizge', ad, dugum FROM cizge_esma
UNION ALL
SELECT a, b, COALESCE(tur_onerisi, 'aday'), 'aday', yontem, CAST(skor AS TEXT) FROM aday WHERE durum = 'bekliyor';
