# Kullanıcı engelleme

## Neden

Kullanıcı, kendisini rahatsız eden birinin kendisine ulaşmasını durdurmak istiyor. Bugün bunun bir yolu yok; yapabildiği yalnızca kendi makalesindeki yorumları tek tek gizlemek ya da silmek.

## Ne değişiyor

Oturumlu kullanıcı bir başkasını profil sayfasından engelleyebilir ve engeli kaldırabilir. Engel sürerken:

- İkisi arasındaki takipler kalkar ve ikisi de ötekini takip edemez.
- Engellenen kişi, engelleyenin makalelerine yorum yazamaz ve oradaki eski yorumlarını düzenleyemez.
- Engellenen kişinin favorisi ve etiketlemesi engelleyene bildirim üretmez.

## Kullanıcı

Başka bir kullanıcıdan rahatsız olan, giriş yapmış kullanıcı.

## Kapsam dışı

- Engellenen kişinin makalelerini ve yorumlarını engelleyenden gizlemek.
- Engellenen kişinin, engelleyenin makalelerini, profilini okumasını ya da favorilemesini engellemek.
- Engelden önceki yorumları ve favorileri silmek ya da gizlemek.
- Engellenen kullanıcıların listelendiği bir sayfa.
- Engellenen kişiye engellendiğini bildirmek.
- Kullanıcı şikâyeti ve yönetici moderasyonu.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: engel kaydı, endpoint'ler ve kurallar.
2. `conduit-web`: profil sayfasındaki düğme ve hata mesajı.

### Mevcut durum

- Profil altında yalnızca okuma, takip etme ve bırakma endpoint'leri var; engelleme yok. `conduit-api:src/conduit/api/profiles.py:33`
- Bugün herkes, kendisi dışındaki her kullanıcıyı takip edebiliyor ve 200 alıyor. `conduit-api:src/conduit/services/follows.py:10`
- Bugün yorumları açık bir makaleye her oturumlu kullanıcı yorum yazabiliyor ve 201 alıyor. `conduit-api:src/conduit/services/comments.py:27`
- Bugün yorum sahibi yorumunu her makalede düzenleyebiliyor ve 200 alıyor. `conduit-api:src/conduit/services/comments.py:60`
- Bugün takip, yorum ve favori, alıcıya bildirim oluşturuyor. `conduit-api:src/conduit/services/notifications.py:19`
- Bugün yorumdaki `@<username>` etiketi etiketlenene bildirim oluşturuyor. `conduit-api:src/conduit/services/notifications.py:36`
- Web, başkasının profilinde yalnızca takip düğmesini gösteriyor. `conduit-web:src/ProfilePage.tsx:79`
- Web'in Türkçe hata tablosunda engelle ilgili bir mesaj yok. `conduit-web:src/api.ts:138`
- Web'in koyu teması var; profil başlığındaki `.action-btn` düğmeleri rengini temaya göre değişen değişkenden alıyor. `conduit-web:public/styles.css:1508`

### Değişecekler ve eklenecekler

- Yeni endpoint'ler: `POST` ve `DELETE /api/profiles/:username/block`.
- Profil cevaplarına `blocking` alanı eklenecek.
- Engel varken takip isteği bugünkü 200 yerine 403 dönecek.
- Engellenen kişinin yorum ekleme isteği bugünkü 201 yerine, yorum düzenleme isteği bugünkü 200 yerine 403 dönecek.
- Engellenen kişinin favorisi ve etiketlemesi bugünkü gibi başarılı olacak, ancak bildirim oluşturmayacak.
- Profil sayfasına `Engelle` / `Engeli kaldır` düğmesi eklenecek; düğme açık ve koyu temada okunur olacak.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- Yorum ekleme: bugün her oturumlu kullanıcı açık makaleye yorum yazar → bu işten sonra yazarın engellediği kullanıcı yazamaz.
- Yorum düzenleme: bugün sahibi yorumunu her zaman düzenler → bu işten sonra makale yazarı sahibini engellediyse düzenleyemez.
- Yazarı takip etme ve bırakma: bugün herkes takip edilebilir → bu işten sonra iki taraftan birinin engeli varsa takip edilemez.
- Profil sayfasında takip düğmesi: bugün başkasının profilinde hep görünür → bu işten sonra engellediğin kişinin profilinde görünmez.
- Bildirim oluşturma: bugün takip, yorum ve favori bildirim üretir → bu işten sonra engellenen kişinin eylemi engelleyene bildirim üretmez.
- Yorumda etiketleme bildirimi: bugün etiketlenen herkes bildirim alır → bu işten sonra yorumu yazanı engelleyen kişi almaz.
