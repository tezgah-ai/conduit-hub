# Bildirim türlerini açıp kapatma

## Neden

Bildirimler birikiyor ve kullanıcıyı ilgilendirmeyenler, kaçırmak istemediklerinin (yorumlar) arasında kayboluyor.

## Ne değişiyor

Ayarlar sayfasına `Bildirimler` bölümü gelir. Kullanıcı altı bildirim türünü tek tek açıp kapatır:

| Tür | Onay kutusunun etiketi |
| :-- | :-- |
| `follow` | `Yeni takipçi` |
| `comment` | `Makalelerime yorum` |
| `reply` | `Yorumlarıma cevap` |
| `mention` | `Yorumda benden bahsedilmesi` |
| `favorite` | `Makalelerimin favorilenmesi` |
| `article` | `Takip ettiklerimden yeni makale` |

Kapalı türde yeni bildirim oluşmaz, eskiler durur. Başta hepsi açıktır.

## Kullanıcı

Oturum açmış, bildirim alan her kullanıcı.

## Kapsam dışı

- Kapatılan türdeki eski bildirimleri silmek, gizlemek ya da okunmuş yapmak.
- Kapalıyken olan olayları tür açılınca sonradan bildirmek.
- Kişi, makale ya da seri bazında susturma.
- E-posta ya da anlık (push) bildirim.
- "Hepsini kapat" düğmesi.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: tercihlerin saklanması, `PUT /api/user`, bildirim oluşturma ve dışa aktarma.
2. `conduit-web`: ayarlar sayfasındaki bölüm.

### Mevcut durum

- Takip, favori ve yorum bildirimleri alıcının tercihine bakılmadan yazılır: `conduit-api:src/conduit/services/notifications.py:19`.
- Bir yorumda makale yazarı ve cevaplanan yorumun sahibi etiket bildiriminden atlanır: `conduit-api:src/conduit/services/notifications.py:57`.
- Yeni makale bildirimi yazar ve seri takipçilerine tek sorguyla yazılır: `conduit-api:src/conduit/repositories/notifications.py:27`.
- Zamanlanmış makalenin bildirimi, yayın zamanından sonraki ilk ilgili istekte oluşur: `conduit-api:src/conduit/repositories/articles.py:28`.
- Takip ve favorinin tekrarı bildirim oluşturmaz: `conduit-api:src/conduit/services/follows.py:21`, `conduit-api:src/conduit/services/favorites.py:13`.
- `PUT /api/user` bugün `notificationPreferences` alanını tanımaz, yok sayar: `conduit-api:src/conduit/services/validation.py:139`.
- User cevabında tercih olarak yalnızca `hideCovers` vardır: `conduit-api:src/conduit/api/users.py:16`.
- Dışa aktarma `hideCovers` tercihini taşır: `conduit-api:src/conduit/api/exports.py:72`.
- Ayarlar sayfasında beş bölüm vardır ve bildirim ayarı yoktur: AC-settings-031, `conduit-web:src/SettingsPage.tsx:117`.

### Değişecekler ve eklenecekler

- User cevapları `notificationPreferences` nesnesini taşır; `PUT /api/user` onu günceller. Bugün yok sayılan geçersiz bir `notificationPreferences` değeri 422 alır.
- Alıcının kapattığı türde bildirim yazılmaz.
- Yorum bildirimi ya da cevap bildirimi kapalı olan kişi etiketlenmişse ve etiket bildirimi açıksa `mention` alır.
- Ayarlar sayfasına `Profil` ile `Verileriniz` arasında `Bildirimler` bölümü eklenir.
- Dışa aktarma `notificationPreferences` alanını taşır.

### Etkilenen mevcut acceptance example'ler

- AC-settings-031

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `AC-settings-031`: bugün ayarlar sayfasında beş bölüm başlığı var → bu işten sonra `Profil`den sonra `Bildirimler` ile altı başlık olur.
- Etiket bildiriminin sınırları: bugün makale yazarı etiketlenince yalnızca `comment` bildirimi oluşur → bu işten sonra yazar `comment` türünü kapattıysa ve `mention` açıksa `mention` oluşur; `mention` kapatan kullanıcı 10 etiket sınırına sayılmaz.
- Cevap bildirimi: bugün cevaplanan yorumun sahibi etiketlense de `mention` almaz → bu işten sonra öteki geçerli türleri kapattıysa `mention` alır.
