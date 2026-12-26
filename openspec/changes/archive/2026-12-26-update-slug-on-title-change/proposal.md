# Başlık değişince makale adresi de değişsin

## Neden

Yazar başlığı düzelttiğinde makalenin adresi eski başlıkla kalıyor. Adres başlığı yansıtmalı, daha önce paylaşılan linkler de bozulmamalı.

## Ne değişiyor

- Başlık değişince `slug` yeni başlıktan yeniden üretilir.
- Makalenin eski `slug`'ları aynı makaleyi açmaya devam eder.
- Web uygulaması eski adresle açılan sayfada adres çubuğunu güncel adresle değiştirir.

## Kullanıcı

Makalesinin başlığını düzelten yazar ve eski linke tıklayan okuyucular.

## Kapsam dışı

- Yazarın adresi elle seçmesi ya da düzenlemesi.
- Başlığı bu işten önce değiştirilmiş makalelerin adresini toplu olarak yenilemek.
- Eski adresleri listeleyen ya da silen bir ekran.
- API'de HTTP yönlendirmesi (301) döndürmek.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: `slug` yenileme ve eski `slug`'ların çözülmesi.
2. `conduit-web`: eski adresle açılan sayfada adresin güncellenmesi. API değişikliğine bağlıdır.

### Mevcut durum

- Güncelleme `slug`'ı değiştirmiyor; başlığı değişen makalede `PUT` cevabı eski `slug`'ı döndürüyor. `conduit-api:src/conduit/services/articles.py:119`
- `slug` yalnızca oluşturmada başlıktan üretiliyor; çakışan ya da ayrılmış değere ek alıyor. `conduit-api:src/conduit/services/articles.py:32`
- Makale yalnızca güncel `slug` ile bulunuyor; başka bir değer 404 alıyor. `conduit-api:src/conduit/services/articles.py:65`
- Makale başına tek `slug` saklanıyor. `conduit-api:src/conduit/models/article.py:21`
- Makale sayfası adresteki `slug`'ı kullanıyor ve adresi değiştirmiyor. `conduit-web:src/ArticlePage.tsx:25`
- Editor kayıttan sonra cevaptaki `slug`'ın sayfasını açıyor. `conduit-web:src/EditorPage.tsx:138`
- Ürün belgesi başlık değişince `slug`'ın da güncellendiğini söylüyor. `conduit-hub:docs/product/api-endpoints.md:189`
- Mevcut spec tersini istiyor: AC-articles-015.

### Değişecekler ve eklenecekler

- Başlık güncellemesi artık `slug`'ı da değiştirir; bugün değişmiyor.
- Eski `slug`'lar saklanır; makaleyle ilgili bütün adreslerde güncel `slug` gibi çalışır.
- Eski `slug`, makale silinene kadar başka makaleye verilmez.
- Web'de makale ve editor sayfaları eski adresi güncel adresle değiştirir.

### Etkilenen mevcut acceptance example'ler

- AC-articles-015

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `AC-articles-015`: bugün başlık değişince `slug` aynı kalıyor → bu işten sonra `slug` yeni başlıktan üretilir, eski `slug` aynı makaleyi açmaya devam eder.
