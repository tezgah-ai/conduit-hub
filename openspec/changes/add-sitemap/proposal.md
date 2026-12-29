# Arama motorları için site haritası

## Neden

Yazılar aramalarda çıkmıyor. Arama motorlarının yayımlanmış yazıları bulabileceği bir adres listesi yok.

## Ne değişiyor

- `/sitemap.xml` adresi, yayımlanmış bütün yazıların sayfa adresini ve son değiştiği günü standart site haritası biçiminde verir.
- `/robots.txt` adresi, arama motorlarına site haritasının adresini söyler.
- Ekranlarda yeni bir şey görünmez.

## Kullanıcı

Yazılarının aramalarda bulunmasını isteyen yazarlar ve yazıları arama motorundan arayan okuyucular. İki adresi arama motorları okur.

## Kapsam dışı

- Ana sayfa, profil ve etiket sayfalarının site haritasına eklenmesi.
- Sayfaların başlık, açıklama ya da paylaşım meta etiketleri ve sunucuda sayfa üretimi.
- Site haritasının Google Search Console'a elle gönderilmesi.
- 50 000 adresi aşan site haritasını birden çok dosyaya bölmek.
- Yazıların aramalarda ne zaman ve hangi sırada çıkacağı.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: site haritasını ve `robots.txt` içeriğini üretir.
2. `conduit-web`: iki adresi sitenin kökünden API'ye yönlendirir.

### Mevcut durum

- Site haritası ya da `robots.txt` sunan bir adres yok; API'nin router listesinde böyle bir router bulunmuyor: `conduit-api:src/conduit/main.py:24`.
- Web sunucusu yalnızca `/api` yolunu API'ye yönlendiriyor: `conduit-web:vite.config.ts:4`.
- `GET /sitemap.xml` ve `GET /robots.txt` bugün 200 ile uygulamanın HTML sayfasını döndürüyor [tahmin].
- Uygulama tanımadığı adreste `Sayfa bulunamadı` ekranını gösteriyor: `conduit-web:src/App.tsx:286`.
- Makale sayfasının adresi `/article/<slug>`: `conduit-web:src/App.tsx:270`.
- Web'in tam adresi API'de `WEB_URL` ile biliniyor: `conduit-api:src/conduit/core/config.py:27`.
- Makalenin son değişme zamanı `updated_at` alanında: `conduit-api:src/conduit/models/article.py:56`.
- Zamanı gelen taslaklar arka plan işiyle değil, okuma sırasında yayımlanıyor: `conduit-api:src/conduit/repositories/articles.py:32`.
- Silinmiş makale `deleted_at` ile işaretli olarak 30 gün saklanıyor: `conduit-api:src/conduit/models/article.py:58`.

### Değişecekler ve eklenecekler

- API'ye oturum istemeyen site haritası ve `robots.txt` adresleri eklenir.
- Web sunucusu `/sitemap.xml` ve `/robots.txt` isteklerini API'ye yönlendirir.
- Bu iki adresin cevabı değişir: bugün uygulamanın HTML sayfası dönüyor, bundan sonra XML ve düz metin döner.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `Bulunamadı ekranı`: bugün `/sitemap.xml` ve `/robots.txt` adresleri `Sayfa bulunamadı` ekranını açıyor → bu işten sonra site haritasını ve `robots.txt` metnini döndürüyor.
