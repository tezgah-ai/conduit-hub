# Şifremi unuttum

## Neden

Şifresini unutan kullanıcının bugün hesabına tekrar girmesinin bir yolu yok. Şifre yalnızca oturum açıkken `/settings` sayfasından değiştirilebiliyor.

## Ne değişiyor

- `/login` sayfasına `Forgot password?` linki eklenir.
- Kullanıcı `/forgot-password` sayfasında e-postasını yazar; kayıtlı adrese yeni şifre belirleme bağlantısı gönderilir.
- Bağlantı `/reset-password` sayfasını açar; kullanıcı yeni şifresini belirler ve onunla giriş yapar.
- Bağlantı 1 saat geçerlidir ve bir kez kullanılır.
- Gerçek mail servisi olmadığı için mailler preview ve test ortamında bir test posta kutusuna düşer.

## Kullanıcı

Hesabı olan ama şifresini hatırlamayan, oturumsuz ziyaretçi.

## Kapsam dışı

- Gerçek bir mail servisinin bağlanması ve gönderen adresi. Servis bağlanana kadar gerçek kullanıcılar mail alamaz.
- Şifre yenilenince açık oturumların (verilmiş JWT'lerin) kapatılması.
- Bağlantı isteğine hız sınırı (rate limit) ya da CAPTCHA.
- Yeni şifre kuralları (en az uzunluk, karmaşıklık).
- Şifre değişti bildirimi maili.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: bağlantı isteme, şifre belirleme, test posta kutusu.
2. `conduit-web`: iki yeni sayfa ve giriş sayfasındaki link.
3. `conduit-hub`: deploy adapter'ı preview ve test ortamında test posta kutusunu açar ve API'ye web adresini verir.

### Mevcut durum

- API'de kullanıcı için kayıt, giriş, okuma, güncelleme ve silme endpoint'leri var; şifre yenileme yok: `conduit-api:src/conduit/api/users.py:28`
- Şifre bugün yalnızca geçerli token'la `PUT /api/user` üzerinden değişir: `conduit-api:src/conduit/api/users.py:49`, AC-settings-005
- Şifre için boş olmayan string dışında bir kural yok: `conduit-api:src/conduit/services/validation.py:56`
- Girişte e-posta, kenar boşluğu atılıp harf büyüklüğüne bakılmadan eşleşir: `openspec/specs/auth/spec.md`, AC-auth-034, AC-auth-035
- Oturum token'ı 7 gün geçerli bir JWT'dir ve sunucuda iptal edilmez: `conduit-api:src/conduit/core/security.py:10`
- API'nin ayarlarında mail servisi ya da web adresi yok: `conduit-api:src/conduit/core/config.py:5`
- Giriş ve kayıt formu aynı component'tir: `conduit-web:src/AuthPage.tsx:5`
- `/forgot-password` ve `/reset-password` adresleri bugün boş içerik gösterir: `conduit-web:src/App.tsx:120`
- Deploy adapter'ı API'ye yalnızca veritabanı adresini ve commit'i verir: `conduit-hub:deploy/adapter.py:147`

### Değişecekler ve eklenecekler

- Eklenecek: `POST /api/users/password-reset` (bağlantı iste) ve `PUT /api/users/password-reset` (yeni şifre belirle).
- Eklenecek: `GET /api/test/mails` test posta kutusu; yalnızca açıkça etkinleştirilen ortamda çalışır.
- Eklenecek: reset token'larını tutan tablo ve migration.
- Eklenecek: `/forgot-password` ve `/reset-password` sayfaları, `/login` sayfasında link.
- Değişecek: deploy adapter'ı API'ye `MAIL_TEST_MAILBOX` ve `WEB_URL` verir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
