# Profil ayarları ve oturum kapatma

## Neden

Kullanıcının adı, resmi ve tanıtımı makalelerinde ve profilinde görünür. Kullanıcı bu bilgileri değiştirebilmeli ve oturumunu kapatabilmelidir.

## Ne değişiyor

- API'ye `PUT /api/user` eklenir: yalnızca gönderilen `email`, `username`, `password`, `image` ve `bio` alanlarını değiştirir, güncel User döner.
- Web uygulamasına `/settings` sayfası eklenir: mevcut bilgilerle dolu açılır, `Update Settings` ile kaydeder, `Or click here to logout` ile oturumu kapatır.
- Oturumlu kullanıcının navbar'ına `/settings` adresine giden `Settings` linki eklenir.
- Oturumsuz ziyaretçi `/settings` adresinden `/login` sayfasına yönlendirilir.

## Kullanıcı

Kayıtlı ve giriş yapmış Conduit kullanıcısı.

## Kapsam dışı

- Profil sayfası (`/profile/<username>`) ve `GET /api/profiles/:username`.
- Şifre ya da e-posta değişince daha önce verilmiş token'ların geçersiz kılınması.
- Mevcut şifrenin sorulması, şifre tekrarı alanı ve e-posta doğrulama maili.
- Resim dosyası yükleme ve `image` değerinin URL biçimi denetimi.
- `New Article` navbar linki.
- Sunucu tarafında logout endpoint'i.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: `PUT /api/user` endpoint'i.
2. `conduit-web`: `/settings` sayfası, oturum kapatma ve navbar linki; yeni endpoint'e bağımlıdır.

`conduit-hub` kodu değişmez.

### Mevcut durum

- API `/api/user` için yalnızca `GET` tanımlar; `PUT /api/user` bugün başarılı cevap vermez. conduit-api:src/conduit/api/users.py:41
- Kayıt ve girişte eksik, `null` ya da boş alan `can't be blank`, hatalı alan `is invalid` ile 422 alır. conduit-api:src/conduit/services/validation.py:31
- Teklik kontrolü isteği yapan kullanıcıyı hariç tutmaz; güncellemede bu gerekir. conduit-api:src/conduit/services/users.py:15
- Kullanıcı modelinde `bio` ve `image` alanları boş bırakılabilir olarak vardır. conduit-api:src/conduit/models/user.py:14
- Web'de yalnızca `/login` ve `/register` sayfaları vardır; `/settings` adresi oturumlu ya da oturumsuz herkese yönlendirme olmadan boş içerik gösterir. conduit-web:src/App.tsx:43
- Oturum yalnızca açılabilir (`signIn`); kapatma işlevi yoktur. conduit-web:src/session.ts:47
- Oturumlu navbar'da `Home` ve username linki vardır, `Settings` linki yoktur. conduit-web:src/Navbar.tsx:31
- Navbar resmi olmayan kullanıcıya varsayılan avatarı zaten gösterir. conduit-web:src/Navbar.tsx:37

### Değişecekler ve eklenecekler

- `PUT /api/user` eklenir.
- `/settings` adresinin bugünkü boş içeriği değişir: oturumlu kullanıcı formu görür, oturumsuz ziyaretçi `/login` sayfasına yönlenir.
- Oturumlu navbar'a `Settings` linki eklenir.
- Web'e oturum kapatma işlevi eklenir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
