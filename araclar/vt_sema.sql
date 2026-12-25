-- Sanattaki İntizam veritabanı şeması (K-021)
--
-- Bu veritabanı DERLENİR: doğruluğun kaynağı git'teki YAML dosyalarıdır. Veritabanında elle değişiklik
-- yapılmaz; her derlemede baştan kurulur.
--
-- Yapı (K-076): ayet ve isim → çizge (düğümleriyle) → olgu → yasa (Faz 2).
-- Derleyen: araclar/vt_derle.py. Okumak için: sqlite3, DB Browser for SQLite veya Datasette.

PRAGMA foreign_keys = ON;

-- Derleme bilgisi: tarih, git sürümü, şema sürümü
CREATE TABLE meta (
    anahtar TEXT PRIMARY KEY,
    deger   TEXT
);

-- Bilgi çizgesi ----------------------------------------------------------------

-- Düğümler: yasa kartları ve sözlükler: kavram ('kavram.<kimlik>'), olgu, esma, maksad. Çizgeler kendi tablosunda.
CREATE TABLE dugum (
    id      TEXT PRIMARY KEY,
    tur     TEXT NOT NULL,       -- yasa | kavram | olgu | esma | maksad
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
-- Çizgenin sol tarafı (K-076): düğümün andığı ayetler ve isimler. Ayet: sure numarası, ilk ve son ayet, okunur adı.
CREATE TABLE cizge_ayet (
    cizge    TEXT NOT NULL REFERENCES cizge(id),
    dugum    TEXT NOT NULL,
    sure     INTEGER NOT NULL,
    ilk      INTEGER NOT NULL,
    son      INTEGER NOT NULL,
    ad       TEXT NOT NULL        -- ör. "Rûm 17-18"
);
CREATE INDEX cizge_ayet_yer ON cizge_ayet(sure, ilk);
-- İsim: Esmâ listesindeki kimlik ve metindeki yazım ("Sâni'-i Hakîm" iki satır: sani, hakim)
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
    kuran       TEXT NOT NULL,    -- kaynak_metin | ekip_yorumu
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

-- Bütün ilişkiler tek görünümde: çizgelerin ayet, isim, maksat ve olguları, kavram bağları, incelenmiş bağlantılar, adaylar
CREATE VIEW iliski AS
SELECT kaynak AS a, hedef AS b, tur, 'baglanti' AS katman, kuran AS nereden, guven AS ayrinti FROM kenar
UNION ALL
SELECT dugum, kavram, 'kavram', 'kavram', nereden, NULL FROM dugum_kavram
UNION ALL
SELECT DISTINCT ad, cizge, 'ayet', 'cizge', dugum, NULL FROM cizge_ayet
UNION ALL
SELECT DISTINCT cizge, maksad, 'maksad', 'cizge', ifade, metin_id FROM cizge_maksad
UNION ALL
SELECT DISTINCT cizge, olgu, 'olgu', 'cizge', dugum, ozellik FROM cizge_olgu
UNION ALL
SELECT DISTINCT esma, cizge, 'esma', 'cizge', ad, dugum FROM cizge_esma
UNION ALL
SELECT a, b, COALESCE(tur_onerisi, 'aday'), 'aday', yontem, CAST(skor AS TEXT) FROM aday WHERE durum = 'bekliyor';
