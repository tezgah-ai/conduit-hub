# Kayıtlı aramaya uyan yeni yazı bildirimi

## Neden

Aramasını kaydeden kullanıcı, yeni bir yazının bu aramaya uyup uymadığını görmek için aramayı elle açmak zorunda kalır.

## Ne değişiyor

Her kayıtlı arama için ayrı bir bildirim ayarı eklenir; başta kapalıdır. Açık bir aramaya uyan yazı ilk kez yayımlanınca arama sahibine bir bildirim gelir. Aynı yazı için bir kez gelir, kendi yazısı için gelmez.

## Kullanıcı

Aramalarını kaydeden, oturumlu okuyucu.

## Kapsam dışı

- Aramayı kaydetme, adlandırma ve silme (#707).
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

Önce `conduit-api` (ayar ve bildirim), sonra `conduit-web` (onay kutusu ve bildirim metni). İş #707 bittikten sonra başlar.

### Mevcut durum

- Kayıtlı arama henüz üründe yok; #707 ile gelecek ve spec'i henüz yazılmadı. [tahmin]
- Yayımlanan yazı yalnızca yazarın ve serisinin takipçilerine `article` bildirimi üretir: `conduit-api:src/conduit/repositories/notifications.py:58`, AC-notifications-061, AC-notifications-062.
- Yayım üç yerden bildirime bağlanır (zamanlanmış, yeni yazı, taslaktan yayım): `conduit-api:src/conduit/repositories/articles.py:51`, `conduit-api:src/conduit/repositories/articles.py:388`, `conduit-api:src/conduit/repositories/articles.py:396`.
- Zamanlanmış yazılar arka plan işi olmadan, ilgili isteklerden önce yayımlanır: `conduit-api:src/conduit/repositories/articles.py:35`.
- Arama, her kelimeyi başlık, açıklama, gövde ya da etiketlerde büyük/küçük harfe bakmadan arar: `openspec/specs/article-search/spec.md`, `conduit-api:src/conduit/repositories/articles.py:142`.
- Bildirim metinleri türe göre seçilir: `conduit-web:src/NotificationsPage.tsx:20`.

### Değişecekler ve eklenecekler

- Kayıtlı aramaya `notify` alanı.
- `search` bildirim türü ve yayım anında eşleştirme.
- Kayıtlı aramanın yanında onay kutusu; bildirimler sayfasında yeni metin.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
