# Kayıt, giriş ve oturum

## Neden

Makale yazmak, yorum yapmak ve takip etmek bir hesaba bağlıdır. Öteki özellikler bu işin getireceği hesap ve oturum altyapısına dayanır.

## Ne değişiyor

- API'ye `POST /api/users`, `POST /api/users/login` ve `GET /api/user` endpoint'leri eklenir. Oturum, `Authorization: Token <jwt>` header'ı ile taşınır.
- Web'e `/register` ve `/login` sayfalarındaki formlar, oturum durumuna göre değişen navbar, `localStorage`'da `jwtToken` ile kalıcı oturum ve `window.__conduit_debug__` interface'i eklenir.

## Kullanıcı

Hesap açmak ya da hesabına giriş yapmak isteyen ziyaretçi.

## Kapsam dışı

- Çıkış yapma (logout), `/settings` sayfası ve `PUT /api/user`.
- Profil sayfası ve profil endpoint'leri. Navbar'daki username linkinin hedef sayfası bu işte yapılmaz.
- Navbar'daki `New Article` ve `Settings` linkleri.
- Ana sayfanın içeriği (feed, tag'ler).
- Şifre sıfırlama, e-posta doğrulama, şifre uzunluğu ya da karmaşıklık kuralı, rate limiting.
- `username` ve `email` için büyük/küçük harf ya da boşluk normalleştirmesi: değerler gönderildiği gibi saklanır ve karşılaştırılır.
- `deploy/adapter.py` değişikliği (environment'a sabit `JWT_SECRET` verilmesi).

## Kısıtlar

Yok

## Başarı kriterleri

- `CR-001`: Kayıt 201, giriş 200, geçerli token ile `GET /api/user` 200 döner ve gövde User biçimindedir.
- `CR-002`: Eksik ya da hatalı alan 422, kullanılmış `username`/`email` 409, yanlış şifre ya da geçersiz token 401 döner.
- `CR-003`: Web formları çalışır; oturum sayfa yenilenince korunur.
- `CR-004`: Şifre veritabanında yalnızca salt'lı password hash olarak saklanır.

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: endpoint'ler, kullanıcı tablosu ve migration.
2. `conduit-web`: formlar, oturum ve debug interface'i. `conduit-api`'ye bağımlıdır.

### Mevcut durum

- API yalnızca health ve version router'larını içerir; `/api/users`, `/api/users/login` ve `/api/user` yoktur: `conduit-api:src/conduit/main.py:8`
- Migration'lar `Base.metadata` üzerinden çalışacak şekilde hazırdır: `conduit-api:migrations/env.py:7`
- Web'de route tanımı ve form yoktur; her adreste yalnızca `conduit` linkli navbar ve footer render edilir: `conduit-web:src/App.tsx:30`
- Router `BrowserRouter` olarak kuruludur: `conduit-web:src/main.tsx:9`
- Web, `/api` isteklerini API'ye proxy'ler: `conduit-web:vite.config.ts:4`
- Deploy adapter'ı API'ye `DATABASE_URL` ve `APP_COMMIT` verir, `JWT_SECRET` vermez: `conduit-hub:deploy/adapter.py:147`
- `/login` adresinde footer API sürümünü gösterir ve göstermeye devam etmelidir: `AC-app-version-004`

### Değişecekler ve eklenecekler

- `conduit-api`: kullanıcı modeli ve migration, password hashing, JWT üretme ve doğrulama, üç yeni endpoint, 401/409/422 hata gövdeleri.
- `conduit-web`: `/register` ve `/login` sayfaları, oturum state'i, navbar linkleri, debug interface'i.
- Mevcut endpoint'lerin cevapları ve footer davranışı değişmez.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
