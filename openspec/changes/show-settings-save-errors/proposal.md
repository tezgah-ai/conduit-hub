# Reddedilen ayar kaydında hata görünür olsun

## Neden

Ayarlar sayfasında `Ayarları Kaydet` butonu formun altındadır, hata listesi ise formun üstünde çıkar. Kayıt reddedilince kullanıcı hatayı görmez ve butonun çalışmadığını sanır (bulgu `#669/1`).

## Ne değişiyor

`Ayarları Kaydet` ile yapılan kayıt başarısız olunca sayfa hata listesine kayar. Yazılanlar formda kalır. Başarılı kayıtta sayfa kaydırılmaz.

## Kullanıcı

Profil bilgilerini `/settings` sayfasından değiştiren oturumlu kullanıcı.

## Kapsam dışı

- Hata listesinin yerini, görünümünü ya da mesaj metinlerini değiştirmek.
- Hatalı alanı işaretlemek ya da odağı ona taşımak.
- `Ayarlar` sayfasının öteki bölümleri (`Bildirimler`, `Susturulan etiketler`, `Verileriniz`, `Silinen yazılar`, `Hesabı sil`).
- Başarılı kayıt için onay mesajı eklemek.
- API doğrulama kuralları.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`.

### Mevcut durum

- Hata listesi `Profil` bölümünde formun üstünde çizilir; `conduit-web:src/SettingsPage.tsx:127`
- `Ayarları Kaydet` butonu formun en altında, adres satırlarının ardındadır; `conduit-web:src/SettingsPage.tsx:200`
- Reddedilen kayıtta yalnızca hata listesi doldurulur, sayfa kaydırılmaz; `conduit-web:src/SettingsPage.tsx:83`
- Form değerleri yalnızca başarılı kayıtta yenilenir, reddedilen kayıtta yazılanlar kalır; `conduit-web:src/SettingsPage.tsx:79`
- Sunucuya ulaşılamayınca ya da cevap okunamayınca hata `İstek tamamlanamadı` olur; `conduit-web:src/api.ts:136`
- Makale sayfası başarısız işlemde hata listesini görünüm alanına kaydırır; `conduit-web:src/ArticlePage.tsx:97`
- Formdaki API hataları `.error-messages` listesinde Türkçe görünür; `AC-settings-018`

### Değişecekler ve eklenecekler

- `conduit-web`: `SettingsPage`, `Ayarları Kaydet` kaydı başarısız olunca profil formunun hata listesini görünüm alanına getirir.
- `settings` capability'sine yeni bir gereksinim ve senaryoları eklenir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
