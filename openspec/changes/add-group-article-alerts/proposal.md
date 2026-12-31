# Takip gruplarındaki yazarların yeni yazı bildirimi

## Neden

Kullanıcı takip ettiği herkesten değil, yalnızca bazı gruplarındaki yazarlardan yeni yazı haberi almak istiyor.

## Ne değişiyor

- Her takip grubuna, başta kapalı olan bir yeni yazı bildirimi ayarı eklenir. Ayar grubun sayfasında açılıp kapatılır.
- Ayarı açık bir gruptaki yazar yazı yayımlayınca, kullanıcıya o yazı için başka bir yeni yazı bildirimi oluşmuyorsa `group` türünde bir bildirim oluşur.
- `Takip ettiklerimden yeni makale` ayarı kapalı olsa da açık grupların bildirimi gelir. Böylece kullanıcı genel bildirimi kapatıp yalnızca seçtiği gruplardan haber alabilir.
- Grubun ayarı veri dışa aktarmaya da girer.

## Kullanıcı

Takip ettiği yazarları gruplara ayırmış, oturumlu kullanıcı.

## Kapsam dışı

- Grup oluşturma, adlandırma, silme ve gruba yazar ekleme davranışını değiştirmek.
- Ayarı `/groups` listesinden ya da profildeki `Gruba Ekle` panelinden açıp kapatmak.
- Grup bildiriminde duyuru, yazı önerisi ya da yorum; yalnızca yeni yayımlanan yazılar bildirilir.
- `Takip ettiklerimden yeni makale` ayarının davranışını ya da varsayılanını değiştirmek.
- E-posta ya da anlık (push) bildirim.
- Ayar açılmadan önce yayımlanmış yazıları bildirmek.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: grup ayarı, `group` bildirimi, dışa aktarma ve migration.
2. `conduit-web`: grup sayfasında ayar kutusu ve bildirim metni.

### Mevcut durum

- Takip grupları vardır; grup cevabı `id`, `name` ve `authors` taşır, bildirim ayarı yoktur: `conduit-api:src/conduit/models/follow_group.py:13`, `AC-follow-groups-001`.
- Takip bırakma, engelleme ve hesap silme yazarı gruplardan düşürür: `conduit-api:src/conduit/models/follow_group.py:34`, `AC-follow-groups-010`, `AC-follow-groups-011`.
- Dışa aktarmadaki `followGroups` öğeleri bugün yalnızca `name` ve `authors` alanlarını taşır: `conduit-api:src/conduit/api/exports.py:165`, `AC-data-export-040`.
- Grubun sayfasında `Adını Değiştir` ve `Grubu Sil` düğmeleri vardır: `conduit-web:src/GroupPage.tsx:198`.
- Yazarın ve serinin takipçilerine yeni yazıda `article` bildirimi oluşur; `article` türünü kapatan almaz: `conduit-api:src/conduit/repositories/notifications.py:58`, `AC-notifications-061`.
- Yayım bildirimleri tek noktadan, takipçiler ve kayıtlı aramalar sırasıyla yazılır: `conduit-api:src/conduit/repositories/articles.py:147`.
- Zamanlanmış yazının bildirimi arka plan işiyle değil, sonraki okuma ya da değişiklik isteğinde yazılır: `conduit-api:src/conduit/repositories/articles.py:40`.
- Sessize alma listeleri ve akışı süzer; yayım bildirimi sorgusu sessize almaya bakmaz: `conduit-api:src/conduit/repositories/notifications.py:58`, `openspec/specs/author-muting/spec.md`.
- Bildirim türü metin sütunudur; yazı başına tek kayıt türe özel unique index ile korunur: `conduit-api:src/conduit/models/notification.py:39`, `conduit-api:src/conduit/models/notification.py:60`.
- Bildirimler sayfası her türün metnini kendisi seçer: `conduit-web:src/NotificationsPage.tsx:26`.

### Değişecekler ve eklenecekler

- Takip grubuna ve grubu döndüren cevaplara `notify` alanı ile `PUT /api/user/groups/:id/notify` isteği eklenir.
- Dışa aktarmadaki `followGroups` öğelerine `notify` alanı eklenir; bugünkü cevap değişir.
- Yeni `group` bildirim türü.
- `/groups/:id` sayfasında `Yeni yazı bildirimi: <grup adı>` onay kutusu.
- Bildirimler sayfasında `group` türünün metni.

### Etkilenen mevcut acceptance example'ler

- `AC-data-export-040`

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `AC-data-export-040`: bugün `followGroups` öğeleri `{name, authors}` → bu işten sonra `{name, authors, notify}`.
