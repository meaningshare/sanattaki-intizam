# Kurulum

## Çalışma düzeni

| Nerede | Ne yapılır |
|---|---|
| **Kendi bilgisayarınız** | Günlük işin tamamı: kart yazma, doğrulama, slayt üretimi |
| **GitHub** | Ortak depo, eşitleme, inceleme (pull request), otomatik doğrulama |
| **Sunucu** (Windows Server 2022) | Yalnızca ağır işler: yerel dil modelleri, anlamsal arama, korpus işleme, animasyon. Ortak ham veri de burada durur |

Kart yazmak ve slayt üretmek hafif işlerdir; sunucuya bağlanmadan kendi bilgisayarınızda yapılır. İkinizin bilgisayarı birbirine GitHub üzerinden bağlanır.

---

## 1. Kendi bilgisayarınız (ikiniz de)

### 1.1 Yazılımlar

| Yazılım | Ne için | Not |
|---|---|---|
| Git for Windows | Sürüm kontrolü | Kurulumda "Checkout as-is, commit as-is" seçin (satır sonlarını `.gitattributes` yönetir). GitHub girişini kendi içindeki *Git Credential Manager* halleder |
| Miniforge | Python ortamı (conda) | "Just me" kurulumu yeterli |
| VS Code | Kart yazma ve kod | |
| Quarto | Slayt üretimi (HTML + PowerPoint) | |

> **Mac kullanıyorsanız:** Git için `xcode-select --install`, diğerlerinin Mac sürümleri aynı sitelerde. Aşağıdaki `PYTHONUTF8` ayarı Mac'te gerekmez; komutlarda `\` yerine `/` kullanın.

### 1.2 Ayarlar

**Türkçe karakter ayarı (Windows'ta önemli).** Türkçe Windows'un varsayılan kod sayfası cp1254'tür ve Python'u Arapça ve Türkçe metinlerde şaşırtabilir. Normal PowerShell'de, yönetici gerekmeden:

```powershell
[Environment]::SetEnvironmentVariable("PYTHONUTF8", "1", "User")
```

**Git:**

```powershell
git config --global user.name  "Ad Soyad"
git config --global user.email "ad.soyad@inonu.edu.tr"
git config --global core.autocrlf false
git config --global core.quotepath off      # Türkçe dosya adları düzgün görünsün
```

Ayarlardan sonra PowerShell ve VS Code'u kapatıp yeniden açın.

### 1.3 Depoyu kurun

**İlk kurulumu bir kişi yapar:**

1. GitHub'da **özel (private)** bir depo açın: `sanattaki-intizam`. *Settings → Collaborators* bölümünden diğer kişiyi ekleyin.
2. Başlangıç paketini (zip) bilgisayarınızda bir çalışma klasörüne açın, ör. `C:\Calisma\sanattaki-intizam`.
3. PowerShell'de:

```powershell
cd C:\Calisma\sanattaki-intizam
git init -b main
git add .
git commit -m "Başlangıç: şemalar, örnek kartlar, araçlar"
git remote add origin https://github.com/<kullanici>/sanattaki-intizam.git
git push -u origin main      # ilk seferde GitHub girişi için tarayıcı açılır
```

**Diğer kişi** daveti e-postadan kabul edip klonlar:

```powershell
cd C:\Calisma
git clone https://github.com/<kullanici>/sanattaki-intizam.git
```

> Depo eskiden `nizam-atlasi` adını taşıyordu (K-029). Eski adla klonlanmış bir kopyada (kendi
> bilgisayarınızda veya sunucuda) adresi bir kez güncelleyin; klasörün adı değişmese de olur:
> `git remote set-url origin https://github.com/meaningshare/sanattaki-intizam`

**Python ortamı** (ikiniz de, bir kez; "Miniforge Prompt" içinde):

```powershell
cd C:\Calisma\sanattaki-intizam
conda env create -f environment.yml
conda activate nizam
python araclar\dogrula.py
```

### 1.4 Kur'an metni

Ayet kartlarının Arapça metni depodaki `kaynaklar\kuran-metni.yaml` dosyasındadır; ayrıca bir şey indirmeniz gerekmez. Metin, Claude'un Kur'an bağlayıcısından (quran.ai, `ar-uthmani-hafs`) alınıp bu dosyaya olduğu gibi aktarılır (K-017). Yeni bir ayet kartı açıldığında `python araclar\dogrula.py` eksik ayetleri listeler; Claude'dan bunları quran.ai'dan alıp dosyaya eklemesini isteyin.

### 1.5 VS Code

1. *File → Open Folder* → `C:\Calisma\sanattaki-intizam`
2. Sağ altta önerilen eklentileri kurun (**YAML**, **Python**, **Quarto**).
3. *Python: Select Interpreter* → `nizam` conda ortamı.

Depodaki `.vscode/settings.json`, kart dosyalarını şemalara bağlar: kart yazarken alan adları otomatik tamamlanır, yanlış değerin altı çizilir.

### 1.6 Günlük akış

```powershell
git switch main
git pull                              # diğer kişinin değişikliklerini al
git switch -c kart/gasiye-17-20       # her iş için yeni dal

# ... kartı yaz (sablonlar\ altından kopyalayarak) ...

python araclar\dogrula.py             # hata yoksa devam
git add .
git commit -m "Gâşiye 17-20 kartı"
git push -u origin kart/gasiye-17-20
```

Ardından GitHub'da *Compare & pull request* düğmesiyle birleştirme isteği açın. Diğer kişi web sayfasında satır satır yorum yapar; onaylanınca birleştirilir. Ayrıntılar README'de.

Slayt üretmek için:

```powershell
python araclar\slayt_uret.py --mana
quarto render ciktilar\slaytlar.qmd
```

---

## 2. GitHub ayarları

- **Otomatik doğrulama** kendiliğinden çalışır (`.github/workflows/dogrula.yml`): her gönderimde ve her birleştirme isteğinde kartlar denetlenir, hata varsa istek kırmızı görünür.
- **Site web'de** (`.github/workflows/site.yml`, K-020, K-030): `main`'e her birleştirmede GitHub veritabanını ve siteyi derler ve **https://meaningshare.github.io/sanattaki-intizam/** adresinde yayınlar; birkaç dakika sürer. Birleştirme isteklerinde yalnız derlenir (yayınlanmaz); önizleme, isteğin **Checks** sekmesinden **Site** çalıştırmasının **Artifacts** bölümünden indirilebilir (`site` dosyası; içindeki `index.html` açılır). Yayını elle yenilemek için **Actions → Site → Run workflow**. Slaytlar siteye konmaz; gerekince yerelde `slayt_uret.py` ve Quarto ile üretilir.
- **Bir kerelik ayar:** depo herkese açık olmalı (*Settings → General → Danger Zone → Change visibility → Public*) ve Pages açılmalı (*Settings → Pages → Build and deployment → Source: **GitHub Actions***). Depo herkese açık olduğu için içine giren her şey (geçmiş dahil) görünür: telifli metin (tefsir PDF'leri, kitap taramaları), parola veya kişisel veri depoya konmaz.
- **İsteğe bağlı koruma:** *Settings → Branches* altından `main` dalı için "doğrudan gönderim yerine birleştirme isteği zorunlu" ve "doğrulama geçmeden birleştirme yok" kuralları konabilir. Özel depolarda bu özellik ücretli plan gerektirebilir; GitHub Education akademisyenlere bazı ücretli özellikleri ücretsiz sunuyor, başvurmaya değer.

---

## 3. Sunucu (yalnızca ağır işler için)

### 3.1 Bağlantı

Her biriniz **kendi kullanıcı hesabınızla** uzak masaüstüyle bağlanırsınız.

- **İki oturum sınırı:** Windows Server 2022, ek lisans olmadan en fazla iki eşzamanlı oturuma izin verir. İkiniz için yeterli; üçüncü bir kişi bağlanamaz.
- **Pencereyi kapatmak oturumu kapatmaz.** Uzun bir işi (ör. model çalıştırma) bırakıp çıkmak için pencereyi kapatabilirsiniz; iş sürer. İşiniz bitince **Başlat → Oturumu kapat** ile çıkın, yoksa oturum iki kişilik sınırdan yer tutmaya devam eder.
- **Dosya taşıma:** Bağlanmadan önce *Seçenekleri Göster → Yerel Kaynaklar → Diğer… → Sürücüler* seçin; bilgisayarınızın diskleri sunucuda *Bu Bilgisayar* altında görünür. Kopyala-yapıştır da iki yönde çalışır.
- **Kampüs dışından** uzak masaüstüne VPN üzerinden bağlanın.

### 3.2 Yazılımlar (yönetici, bir kez)

| Yazılım | Not |
|---|---|
| Git for Windows | Kendi bilgisayarınızdakiyle aynı ayarlar |
| Miniforge | "All users" seçin: `C:\ProgramData\miniforge3` |
| NVIDIA sürücüsü | Uzak masaüstü oturumu içinde `nvidia-smi` ile GPU'nun göründüğünü kontrol edin. PyTorch kendi CUDA kütüphanesini getirir; ayrıca CUDA Toolkit gerekmez |
| Ollama (Windows) | Yerel dil modelleri; GPU'yu kendisi kullanır |
| FFmpeg, MiKTeX | Manim animasyonları için (ileride) |

> vLLM Windows'ta doğrudan çalışmaz. Başlangıç için Ollama yeterlidir; vLLM gerekirse BT birimiyle bir Linux sanal makinesi seçeneğini konuşun.

```powershell
# Yönetici PowerShell
[Environment]::SetEnvironmentVariable("PYTHONUTF8", "1", "Machine")
[Environment]::SetEnvironmentVariable("NIZAM_VERI", "D:\nizam\veri", "Machine")
```

sunnah.com API anahtarı (K-024) gelince her kullanıcı kendi hesabına tanımlar; anahtar depoya, betiklere veya ortak klasöre yazılmaz:

```powershell
[Environment]::SetEnvironmentVariable("SUNNAH_API_KEY", "<anahtar>", "User")
```

### 3.3 Klasör düzeni

```
D:\nizam\
├── veri\                  ← ortak ham veri (git'e girmez)
│   ├── korpus\            ← korpus kaydındaki kaynaklar (araclar\korpus_indir.py; K-022)
│   │   ├── tanzil-uthmani\    ← kendiliğinden iner
│   │   └── qac-morfoloji\     ← Quranic Arabic Corpus: bir kez elle indirilip konur
│   ├── risale\            ← Külliyat metni
│   ├── pdf\               ← tefsirler, makaleler
│   └── uretilen\          ← sunucu işlerinin büyük çıktıları
├── danisman\sanattaki-intizam\ ← danışmanın sunucudaki kopyası
└── ogrenci\sanattaki-intizam\  ← öğrencinin sunucudaki kopyası
```

`D:\nizam\veri` klasörüne ikinize de okuma-yazma izni verin (klasör → Özellikler → Güvenlik).

### 3.4 Sunucuda iş çalıştırma

1. Uzak masaüstüyle bağlanın; kendi sunucu kopyanızda `git pull` yapın (ilk seferde `git clone`).
2. İşi çalıştırın (ör. korpustan yemin yapılarını çıkaran betik).
3. Çıktıya göre:
   - **Küçük ve kartları besleyen** çıktılar (ör. aday ayet listesi, CSV) → depoya bir dal üzerinden gönderin; bilgisayarınızda `git pull` ile alırsınız.
   - **Büyük** çıktılar (model dosyaları, vektör indeksleri) → `D:\nizam\veri\uretilen\` altında kalır.
4. Oturumu kapatın.

Telifli metinlerden (tefsirler, Risale baskıları) türetilen çıktıları depoya koymadan önce yalnızca kısa alıntı ve atıf içerdiğinden emin olun.

### 3.5 Yedekleme

Kartlar GitHub'da ve ikinizin bilgisayarında olduğu için güvende. Sunucudaki ham veriyi ise düzenli yedekleyin; örneğin her gece çalışan bir *Görev Zamanlayıcı* görevi:

```powershell
robocopy D:\nizam\veri \\<yedek-sunucu>\nizam-veri /E /Z /R:2 /W:5 /LOG:D:\nizam\yedek.log
```

`/MIR` yerine `/E` kullanıyoruz: `/MIR` kaynakta silinen dosyayı yedekten de siler.

### 3.6 İsteğe bağlı, sonra: SSH

İleride sunucuda sık iş çalıştırırsanız, SSH ile kendi bilgisayarınızdaki VS Code'dan doğrudan sunucuda çalışabilirsiniz (uzak masaüstüne gerek kalmaz, iki oturum sınırı da yoktur):

```powershell
# Sunucuda, yönetici PowerShell
Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0
Start-Service sshd
Set-Service -Name sshd -StartupType 'Automatic'
```

Kendi bilgisayarınızda `ssh-keygen -t ed25519` ile anahtar üretin. Açık anahtar (`id_ed25519.pub`) sunucuda:

- **standart kullanıcı** için `C:\Users\<kullanici>\.ssh\authorized_keys` dosyasına,
- **yönetici grubundaki kullanıcı** için `C:\ProgramData\ssh\administrators_authorized_keys` dosyasına eklenir. Bu dosyanın izinleri sıkı olmalı; Türkçe Windows'ta grup adı "Yöneticiler" olduğu için isim yerine SID kullanın:

```powershell
icacls.exe "C:\ProgramData\ssh\administrators_authorized_keys" /inheritance:r /grant "*S-1-5-32-544:F" /grant "*S-1-5-18:F"
```

VS Code'a **Remote - SSH** eklentisini kurup bağlanın (platform sorulursa **Windows**). 22 numaralı portun VPN üzerinden açılması için BT birimiyle konuşun.

---

## Sorun giderme

| Belirti | Olası neden |
|---|---|
| Türkçe/Arapça karakterler bozuk | `PYTHONUTF8=1` ayarlanmamış (ayardan sonra PowerShell'i yeniden açın) veya dosya UTF-8 kaydedilmemiş |
| `git status` her dosyayı değişmiş gösteriyor | Satır sonu sorunu; `core.autocrlf false` ve depodaki `.gitattributes` |
| `git push` reddediliyor ("fetch first") | Diğer kişi aynı dala gönderim yapmış; önce `git pull`, sonra tekrar `git push` |
| Ayet slaytında "Arapça metin önbellekte yok" | Kartın ayetleri `kaynaklar\kuran-metni.yaml` dosyasında yok; `dogrula.py` uyarısındaki listeyi Claude'a verip quran.ai'dan eklemesini isteyin (bkz. 1.4) |
| Sunucuya üçüncü kişi bağlanamıyor | İki oturum sınırı. Kapatılmadan bırakılmış oturumlar da yer tutar; yönetici `query session` ile görüp `logoff <ID>` ile kapatabilir |
| Uzak masaüstünde GPU görünmüyor | `nvidia-smi` çıktısını kontrol edin; sürücüyü güncelleyin, sorun sürerse BT birimine danışın |
| PowerPoint çıktısında denklem görünmüyor | Denklemler PowerPoint'te görünür; LibreOffice ve Google Slides göstermeyebilir. Asıl tasarım HTML çıktısındadır |
