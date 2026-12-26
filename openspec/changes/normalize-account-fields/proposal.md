# Hesap bilgilerinde tutarlı doğrulama

## Neden

Bugün yalnızca harf büyüklüğüyle ayrılan iki hesap (`Foo@x.com`, `foo@x.com`) açılabiliyor, yalnızca boşluktan oluşan username kabul ediliyor ve çok uzun username 500 döndürüyor.

## Ne değişiyor

- `username` ve `email` tekliği harf büyüklüğüne bakmaz; bu kuralı veritabanı da korur.
- Giriş, e-postanın harf büyüklüğüne ve kenar boşluğuna bakmaz.
- Kayıtta ve ayarlarda iki alanın kenar boşluğu atılır; geriye boş değer kalırsa 422 döner.
- `username` en çok 100, `email` en çok 254 karakterdir; aşan istek 422 alır.
- `username` ve `email` yazıldığı harflerle saklanır ve gösterilir.

## Kullanıcı

Hesap açan ziyaretçi, giriş yapan ve ayarlarını değiştiren kullanıcı.

## Kapsam dışı

- Mevcut kayıtların taşınması ya da temizlenmesi (çakışan eski hesap yoktur).
- Profil adresinde (`/api/profiles/{username}`, takip) ve makale listesinin `author` ile `favorited` filtrelerinde harf duyarsız arama.
- `password`, `bio` ve `image` alanlarının doğrulaması.
- Web formlarında tarayıcı tarafı doğrulama ya da uzunluk sınırı.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

- `conduit-api`: doğrulama, teklik sorgusu, giriş ve migration.

`conduit-web` değişmez: formlar değerleri API'ye gönderir ve API'nin hata mesajlarını gösterir.

### Mevcut durum

- Kayıt, zorunlu alanları gönderildiği gibi döner; kenar boşluğu atılmaz ve uzunluk sınırı yoktur: `conduit-api:src/conduit/services/validation.py:92`
- Zorunlu alan yalnızca `null` ya da `""` ise boş sayılır; `"   "` username'i 201 alır: `conduit-api:src/conduit/services/validation.py:47`
- Ayar güncellemesi de aynı kontrolü kullanır ve değeri gönderildiği gibi saklar: `conduit-api:src/conduit/services/validation.py:115`
- Kenar boşluklu `email` bugün biçim kontrolünden geçmez ve 422 `is invalid` alır [tahmin]
- Teklik sorguları birebir eşleşir; `JAKE`, `jake` varken 201 alır: `conduit-api:src/conduit/repositories/users.py:12`
- Girişte e-posta birebir aranır; farklı harflerle giriş 401 alır: `conduit-api:src/conduit/repositories/users.py:16`
- Veritabanındaki teklik kısıtları harfe duyarlıdır: `conduit-api:migrations/versions/0001_create_users.py:24`
- Aynı anda gelen kayıtta veritabanı hatası 409'a çevrilir: `conduit-api:src/conduit/services/users.py:40`
- Profil ve takip, teklik kontrolüyle aynı username sorgusunu kullanır: `conduit-api:src/conduit/services/users.py:101`
- Çok uzun username'in 500 döndürdüğü issue'da bildirilmiştir; sebebinin teklik index'inin boyut sınırı olduğu düşünülüyor [tahmin]

### Değişecekler ve eklenecekler

- Başkasının değerinden yalnızca harf büyüklüğüyle ayrılan kayıt: bugün 201, bundan sonra 409. Ayar değişikliği: bugün 200, bundan sonra 409.
- Kenar boşluklu username: bugün boşlukla saklanır, bundan sonra boşluksuz saklanır (çakışıyorsa 409).
- Yalnızca boşluktan oluşan username: bugün kabul edilir, bundan sonra 422.
- 100 karakterden uzun username: bugün kabul edilir ya da 500 döner, bundan sonra 422.
- Farklı harflerle yazılmış e-postayla giriş: bugün 401, bundan sonra 200.
- `lower(username)` ve `lower(email)` üzerinde unique index ekleyen migration.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `Username ve e-posta tekliği`: bugün harfi ya da kenar boşluğu farklı değer ayrı sayılır → bu işten sonra aynı sayılır ve 409 döner.
- `Güncellemede username ve e-posta tekliği`: bugün başkasının değerinin farklı harfli hali 200 alır → bu işten sonra 409 döner.
- `Giriş`: bugün e-posta birebir eşleşmelidir → bu işten sonra harf büyüklüğüne ve kenar boşluğuna bakılmaz.
