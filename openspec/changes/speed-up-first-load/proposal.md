# Site ilk açılışta daha hızlı açılsın, yazıya tıklayınca bekletmesin

## Neden

Site ilk açıldığında bekletiyor. Bugün web uygulaması, ziyaretçi yalnızca ana sayfaya baksa bile bütün sayfaların kodunu ve Markdown kütüphanesini tek seferde indiriyor; ekran bu inene kadar boş kalıyor. Hızlandırırken yazıya tıklamak da bekletmemeli.

## Ne değişiyor

Ana sayfa, öteki sayfaların kodu beklenmeden açılır. Makale listesi göründükten sonra yazı sayfasının kodu arkadan iner; yazıya tıklayınca kod için beklenmez. Diğer sayfaların kodu o sayfa ilk kez açılırken iner. Kod beklenirken menü yerinde durur ve "Yükleniyor…" görünür. Açılmak istenen sayfanın kodu alınamazsa "Sayfa yüklenemedi" ve "Yeniden dene" gösterilir.

## Kullanıcı

Siteyi açan herkes: ziyaretçiler ve giriş yapmış kullanıcılar.

## Kapsam dışı

- API'nin cevap süreleri ve veritabanı sorguları.
- Makalenin verisini (API cevabını) tıklamadan önce indirmek.
- Makale sayfası dışındaki sayfaların kodunu önden indirmek.
- Ana sayfa dışındaki bir sayfadan girildiğinde yazı sayfasının kodunu önden indirmek.
- Tarayıcı cache ayarları (tekrar ziyaretleri hızlandırmak).
- Ana sayfa verisi gelene kadar iskelet (skeleton) ya da hazır HTML göstermek.
- Stil dosyasını ve görselleri küçültmek.
- Sunucu, hosting ve sıkıştırma ayarları.

## Kısıtlar

Yok

## Başarı kriterleri

- `SC-1`: Oturumsuz ziyaretçi ana sayfayı ilk kez açtığında makale listesi görünmeden önce indirilmesi gereken JavaScript'in sıkıştırılmış boyutu bu işten hemen önceki sürüme göre en az %20 azalır; arkadan inen kod sayılmaz (manual).

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-web`

### Mevcut durum

- Bütün sayfalar `App` içine statik import edilir, yani tek pakette gelir: `conduit-web:src/App.tsx:3`
- Markdown kütüphanesini yalnızca makale sayfasının kullandığı bileşen yükler: `conduit-web:src/ArticlePage.tsx:20`, `conduit-web:src/Markdown.tsx:3`
- Menü de okuma listesi sayfasının dosyasını statik import eder: `conduit-web:src/Navbar.tsx:3`
- Sayfa, JavaScript çalışana kadar boş bir `div`'dir: `conduit-web:index.html:42`
- Ana sayfadaki kart makaleye istemci içi linkle gider: `conduit-web:src/HomePage.tsx:74`
- Makale sayfası, makalenin verisi API'den gelene kadar boş kalır: `conduit-web:src/ArticlePage.tsx:79`
- Ana sayfanın makale listesi takip, favori ve sabitleme bilgilerini makale başına değil liste başına tek sorguyla alır: `conduit-api:src/conduit/api/articles.py:121`
- Beklemenin en büyük payının indirilen JavaScript olduğu ölçülmedi. [tahmin]

### Değişecekler ve eklenecekler

- Ana sayfa dışındaki sayfaların kodu ayrı paketlere bölünür.
- Yazı sayfasının kodu ana sayfa açıldıktan sonra arkadan indirilir.
- Öteki sayfalar bugün kod beklemeden açılır; bu işten sonra ilk açılışlarında kısa bir "Yükleniyor…" görünebilir ve bağlantı koptuysa "Sayfa yüklenemedi" çıkar.
- API ve veri yapısı değişmez.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
