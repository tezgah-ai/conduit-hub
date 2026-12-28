# Seri takibi ve yeni bölüm bildirimi

## Neden

Okuyucu bir serinin devamını bekliyor ama yeni bölümü kaçırıyor. Bugün yeni yazıdan haberdar olmanın tek yolu yazarı takip etmek; bu da yazarın bütün yazılarını getiriyor.

## Ne değişiyor

- Seriye ait bir yazının sayfasına `Seriyi takip et` / `Seriyi takibi bırak` butonu gelir.
- Takip edilen seride yeni bir yazı yayımlanınca takipçiye bildirim gelir. Yazarı takip etmek gerekmez.
- Yazarı da seriyi de takip eden kişi aynı yazı için tek bildirim alır.

## Kullanıcı

Bir seriyi okuyan, giriş yapmış üye.

## Kapsam dışı

- Seri oluşturma, yazıyı seriye ekleme ve bölümlerin gösterimi (#372).
- Takip edilen serilerin listelendiği bir sayfa ya da ayar.
- Seri yazılarının kişisel akışa (feed) eklenmesi.
- Takip edilen serilerin veri dışa aktarmasına eklenmesi.
- E-posta ya da push bildirimi.
- Seri takipçi sayısı.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: seri takibi, bildirim üretimi, engelleme ve hesap silme.
2. `conduit-web`: makale sayfasındaki buton.

### Mevcut durum

- Yeni yazı bildirimi yalnızca yazarın takipçilerine yazılır: `conduit-api:src/conduit/repositories/notifications.py:26`.
- Zamanı gelen yazılar yayımlanırken aynı bildirim üretilir: `conduit-api:src/conduit/repositories/articles.py:25`.
- Aynı alıcı ve aynı yazı için tek `article` bildirimi olabilir: `conduit-api:src/conduit/models/notification.py:36`.
- Engelleme iki yöndeki yazar takiplerini kaldırır: `conduit-api:src/conduit/services/blocks.py:19`.
- Hesap silme takip kayıtlarını siler: `conduit-api:src/conduit/repositories/users.py:90`.
- Bildirimler sayfası `article` türünü `<username>, <title> makalesini yayımladı` diye gösterir: `conduit-web:src/NotificationsPage.tsx:21`.
- Takip butonu oturumsuz ziyaretçiyi `/login` sayfasına gönderir: `conduit-web:src/FollowButton.tsx:20`.
- Üründe seri kavramı yoktur; #372 getirecektir `[tahmin]`.

### Değişecekler ve eklenecekler

- `GET`, `POST` ve `DELETE /api/articles/:slug/series/follow` eklenir.
- Seri takibi kaydı ve migration'ı eklenir.
- Yayımlamadaki bildirim alıcıları yazarın takipçileri ile serinin takipçilerinin birleşimi olur.
- Engelleme ve hesap silme seri takiplerini de kaldırır.
- Makale sayfasına seri takip butonu eklenir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- Yeni makale bildirimi: bugün yazarı takip etmeyen kimse yeni yazı bildirimi almaz → bu işten sonra yazının serisini takip eden de alır.
