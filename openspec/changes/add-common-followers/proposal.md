# Profilde ortak takip edilenler

## Neden

Kullanıcı birinin profiline baktığında tanıdık biri olup olmadığını anlayamıyor. Kendi takip ettiklerinden kimlerin o kişiyi takip ettiğini görmek bu ipucunu verir.

## Ne değişiyor

Başkasının profilinde, oturumlu kullanıcının takip ettiklerinden o kişiyi takip edenlerin toplam sayısı ve en çok üç adı görünür. Profil cevabına `commonFollowers` alanı eklenir.

## Kullanıcı

Başka bir kullanıcının profiline bakan oturumlu kullanıcı.

## Kapsam dışı

- Ortak takipçilerin tamamını listeleyen sayfa ya da pencere.
- Adların yanında avatar.
- Makale sayfası, makale kartları ya da bildirimlerde ortak takipçi bilgisi.
- Takip önerisi.
- Bir kullanıcının bütün takipçilerinin ya da takip ettiklerinin listelenmesi.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: profil cevabına `commonFollowers` alanı.
2. `conduit-web`: profil sayfasında satır; API alanına bağlıdır.

### Mevcut durum

- Profil cevabı `username`, `bio`, `image`, `following`, `followersCount` ve `blocking` döner; kimlerin takip ettiği dönmez: `conduit-api:src/conduit/api/profiles.py:15`
- Takip kaydı yalnızca takip eden ve takip edilen çiftidir, zaman bilgisi yoktur: `conduit-api:src/conduit/models/follow.py:7`
- Engelleme iki kullanıcı arasındaki takipleri iki yönde kaldırır: `AC-blocking-008`
- Engel sürerken aralarında yeni takip kurulamaz: `AC-blocking-009`
- Profil sayfası yalnızca takipçi sayısını gösterir: `conduit-web:src/ProfilePage.tsx:89`
- Profil sayfası takip ve engel cevaplarından yalnızca `following`, `followersCount` ve `blocking` alanlarını günceller: `conduit-web:src/ProfilePage.tsx:65`

### Değişecekler ve eklenecekler

- `GET /api/profiles/:username` ile takip ve engelleme cevaplarındaki `profile` nesnesine `commonFollowers: {count, usernames}` alanı eklenir. Mevcut alanlar değişmez.
- Profil sayfasında takipçi sayısının altına `.common-followers` satırı eklenir.
- Kimin kimi takip ettiği bugün gösterilmiyor; bu işten sonra bir kullanıcı, takip ettiği kişilerin baktığı profili takip ettiğini görebilir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
