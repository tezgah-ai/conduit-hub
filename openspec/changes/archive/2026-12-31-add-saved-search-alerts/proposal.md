# Kayıtlı aramaya uyan yeni yazı bildirimi

## Neden

Aramasını kaydeden kullanıcı, yeni bir yazının bu aramaya uyup uymadığını görmek için aramayı elle açmak zorunda kalır.

## Ne değişiyor

Her kayıtlı arama için ayrı bir bildirim ayarı eklenir; başta kapalıdır. Açık bir aramaya uyan yazı ilk kez yayımlanınca arama sahibine bir bildirim gelir. Aynı yazı için bir kez gelir, kendi yazısı için gelmez.

## Kullanıcı

Aramalarını kaydeden, oturumlu okuyucu.

## Kapsam dışı

- Aramayı kaydetme, adlandırma ve silme davranışını değiştirmek.
- E-posta ya da push bildirimi.
- Ayarlardaki `Bildirimler` bölümüne genel bir "arama bildirimi" kutusu.
- Bildirimde eşleşen aramanın adını göstermek.
- Açmadan önce yayımlanmış yazıların bildirilmesi.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Önce `conduit-api` (ayar ve bildirim), sonra `conduit-web` (onay kutusu ve bildirim metni).

### Mevcut durum

- Kayıtlı arama `name`, `q`, `period` ve `sort` saklar; bildirim ayarı yoktur: `conduit-api:src/conduit/models/saved_search.py:14`, AC-saved-searches-001.
- Güncelleme isteği yalnızca adı değiştirir: `conduit-api:src/conduit/api/saved_searches.py:43`, AC-saved-searches-006.
- Dışa aktarma her aramayı yalnızca `name`, `q`, `period`, `sort` alanlarıyla verir: `conduit-api:src/conduit/api/saved_searches.py:14`, AC-saved-searches-011.
- Ana sayfada arama başına yönetim düğmeleri yalnızca `Düzenle` modunda görünür: `conduit-web:src/SavedSearches.tsx:166`, `openspec/specs/saved-searches/spec.md`.
- Yayımlanan yazı yalnızca yazarın ve serisinin takipçilerine `article` bildirimi üretir: `conduit-api:src/conduit/repositories/notifications.py:58`, AC-notifications-061, AC-notifications-062.
- Yayım üç yerden bildirime bağlanır (zamanlanmış, yeni yazı, taslaktan yayım): `conduit-api:src/conduit/repositories/articles.py:51`, `conduit-api:src/conduit/repositories/articles.py:388`, `conduit-api:src/conduit/repositories/articles.py:396`.
- Zamanlanmış yazılar arka plan işi olmadan, ilgili isteklerden önce yayımlanır: `conduit-api:src/conduit/repositories/articles.py:35`.
- Arama, her kelimeyi başlık, açıklama, gövde ya da etiketlerde büyük/küçük harfe bakmadan arar: `openspec/specs/article-search/spec.md`, `conduit-api:src/conduit/repositories/articles.py:92`.
- Arama sonuçları susturulan etiketli yazıları da gösterir: AC-tag-muting-026.
- Bildirim metinleri türe göre seçilir: `conduit-web:src/NotificationsPage.tsx:20`.

### Değişecekler ve eklenecekler

- Kayıtlı aramaya `notify` alanı ve `PUT /api/user/saved-searches/:id/notification` endpoint'i.
- Dışa aktarmadaki `savedSearches` öğelerine `notify` alanı eklenir; bugünkü cevap değişir.
- `search` bildirim türü ve yayım anında eşleştirme.
- `Düzenle` modunda onay kutusu; bildirimler sayfasında yeni metin.

### Etkilenen mevcut acceptance example'ler

- AC-saved-searches-011

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `AC-saved-searches-011`: bugün dışa aktarmadaki her kayıtlı arama `name`, `q`, `period`, `sort` alanlarını taşır → bu işten sonra `notify` alanını da taşır.
