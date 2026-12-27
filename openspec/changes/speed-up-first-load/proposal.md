# Site ilk açılışta daha hızlı açılsın

## Neden

Site ilk açıldığında bekletiyor. Bugün web uygulaması, ziyaretçi yalnızca ana sayfaya baksa bile bütün sayfaların kodunu ve Markdown kütüphanesini tek seferde indiriyor; ekran bu inene kadar boş kalıyor.

## Ne değişiyor

Ana sayfa açılırken yalnızca ana sayfaya gereken kod indirilir. Öteki sayfaların kodu o sayfa ilk kez açılırken iner. Bu sırada menü yerinde durur ve "Yükleniyor…" görünür. Kod alınamazsa "Sayfa yüklenemedi" ve "Yeniden dene" gösterilir.

## Kullanıcı

Siteyi açan herkes: ziyaretçiler ve giriş yapmış kullanıcılar.

## Kapsam dışı

- API'nin cevap süreleri ve veritabanı sorguları.
- Tarayıcı cache ayarları (tekrar ziyaretleri hızlandırmak).
- Ana sayfa verisi gelene kadar iskelet (skeleton) ya da hazır HTML göstermek.
- Stil dosyasını ve görselleri küçültmek.
- Sunucu, hosting ve sıkıştırma ayarları.
- Öteki sayfaların kodunu boş zamanda önden indirmek.

## Kısıtlar

Yok

## Başarı kriterleri

- `SC-1`: Oturumsuz ziyaretçi ana sayfayı ilk kez açtığında indirilen JavaScript'in sıkıştırılmış boyutu bu işten hemen önceki sürüme göre en az %20 azalır (manual).

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-web`

### Mevcut durum

- Bütün sayfalar `App` içine statik import edilir, yani tek pakette gelir: `conduit-web:src/App.tsx:3`
- Markdown kütüphanesini yalnızca makale sayfasının kullandığı bileşen yükler: `conduit-web:src/ArticlePage.tsx:20`, `conduit-web:src/Markdown.tsx:3`
- Menü de okuma listesi sayfasının dosyasını statik import eder: `conduit-web:src/Navbar.tsx:3`
- Sayfa, JavaScript çalışana kadar boş bir `div`'dir: `conduit-web:index.html:42`
- Ana sayfanın makale listesi takip, favori ve sabitleme bilgilerini makale başına değil liste başına tek sorguyla alır: `conduit-api:src/conduit/api/articles.py:121`
- Beklemenin en büyük payının indirilen JavaScript olduğu ölçülmedi. [tahmin]

### Değişecekler ve eklenecekler

- Ana sayfa dışındaki sayfalar ihtiyaç anında yüklenir.
- Sayfa kodu için "Yükleniyor…" ve "Sayfa yüklenemedi" durumları eklenir.
- API ve veri yapısı değişmez.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
