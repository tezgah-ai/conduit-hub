# Makalenin altında sıradaki yazı

## Neden

Bir yazıyı bitiren okuyucu, okuyacak başka bir yazı bulmak için ana sayfaya dönmek zorunda kalıyor.

## Ne değişiyor

- Yayımlanmış makalenin sayfasında, gövde ve etiketlerin altında, yorumlardan önce `Sıradaki yazı` bölümü çıkar.
- Bölümde bir makalenin başlığı, açıklaması ve yazarı görünür; başlığa basınca o makale en üstten açılır.
- Sıradaki yazı, okunanla ortak etiketi olan ve ondan önce yayımlanmış yazıların en yenisidir. Böylece etikette sırayla eskiye gidilir.
- Etikette daha eski yazı kalmayınca (ya da hiç yoksa) sitedeki en yeni yazı önerilir.
- Bağlantıyla gelinen bir önceki yazı yeniden önerilmez; iki yazı arasında gidip gelinmez.
- Oturumlu okuyucuya kendi yazdığı makale önerilmez.
- Önerilecek makale kalmazsa bölüm görünmez.
- Kâğıt zeminde bölüm de zemine uyar: beyaz kalmaz, yazıları okunur.

## Kullanıcı

Makale okuyan ziyaretçi ve oturumlu kullanıcı.

## Kapsam dışı

- Yazara, takibe, beğeniye ya da okuma geçmişine göre öneri.
- Ortak etiket sayısına göre sıralama.
- Birden çok öneri ya da öneri listesi.
- Bir önceki yazı dışında, daha önce okunmuş makaleleri atlamak.
- Oturumu kapalı ziyaretçinin kendi yazılarını tanımak.
- "Önceki yazı" bağlantısı.
- Sayfa sonuna gelince sıradaki makaleyi kendiliğinden açmak ya da altına eklemek.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: sıradaki makaleyi döndüren endpoint.
2. `conduit-web`: makale sayfasındaki `Sıradaki yazı` bölümü.

### Mevcut durum

- Makale sayfasında etiketlerden sonra doğrudan yorumlar gelir, başka bir makaleye öneri yoktur: `conduit-web:src/ArticlePage.tsx:266`
- API'de bir makale için öneri döndüren endpoint yoktur; tek makale okuması yalnızca istenen makaleyi döndürür: `conduit-api:src/conduit/api/articles.py:154`
- Listedeki `tag` süzgeci etiketi birebir karşılaştırır: `conduit-api:src/conduit/repositories/articles.py:93`
- Listeler en yeniden eskiye, zamanı aynı olanlarda `id` sırasıyla dizilir: `conduit-api:src/conduit/repositories/articles.py:134`
- Genel liste taslakları içermez: `conduit-api:src/conduit/repositories/articles.py:91`
- Oturum istemeyen okumalar geçersiz token'ı oturumsuz sayar: `conduit-api:src/conduit/services/users.py:108`
- Makale sayfası her `slug` için baştan kurulur: `conduit-web:src/App.tsx:33`
- Kâğıt zemin seçiliyken sayfa, kart ve form zeminleri beyaz olmaz: `conduit-web:public/styles.css:1851`

### Değişecekler ve eklenecekler

- Yeni endpoint: `GET /api/articles/:slug/next`, isteğe bağlı `previous` parametresiyle.
- Makale sayfasına `Sıradaki yazı` bölümü eklenir.
- Mevcut endpoint'lerin ve sayfa öğelerinin davranışı değişmez.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
