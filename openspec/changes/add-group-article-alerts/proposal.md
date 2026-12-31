# Takip gruplarındaki yazarların yeni yazı bildirimi

## Neden

Kullanıcı takip ettiği herkesten değil, yalnızca bazı gruplarındaki yazarlardan yeni yazı haberi almak istiyor.

## Ne değişiyor

- Her takip grubuna, başta kapalı olan bir yeni yazı bildirimi ayarı eklenir.
- Ayarı açık bir gruptaki yazar yazı yayımlayınca, kullanıcıya o yazı için başka bir yeni yazı bildirimi oluşmuyorsa `group` türünde bir bildirim oluşur.
- `Takip ettiklerimden yeni makale` ayarı kapalı olsa da açık grupların bildirimi gelir. Böylece kullanıcı genel bildirimi kapatıp yalnızca seçtiği gruplardan haber alabilir.

## Kullanıcı

Takip ettiği yazarları gruplara ayırmış, oturumlu kullanıcı.

## Kapsam dışı

- Grup oluşturma, adlandırma, silme ve gruba yazar ekleme (#749).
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

1. `conduit-api`: grup ayarı, `group` bildirimi ve migration.
2. `conduit-web`: grup ayarı kutusu ve bildirim metni.

### Mevcut durum

- Yazarın takipçilerine ve serinin takipçilerine yeni yazıda `article` bildirimi oluşur; `article` türünü kapatan almaz: `conduit-api:src/conduit/repositories/notifications.py:58`, `conduit-api:src/conduit/repositories/notifications.py:82`, `AC-notifications-061`.
- Yani bugün takip edilen bir yazar yayımlayınca, `article` türü açık kullanıcı bildirim alır; kapalı kullanıcı almaz: `AC-notification-preferences-005`.
- Yayım bildirimleri tek noktadan, takipçiler ve kayıtlı aramalar sırasıyla yazılır: `conduit-api:src/conduit/repositories/articles.py:146`.
- Zamanlanmış yazının bildirimi arka plan işiyle değil, sonraki okuma ya da değişiklik isteğinde yazılır: `conduit-api:src/conduit/repositories/articles.py:39`.
- Kayıtlı arama bildirimi, `article` türü kapalı olsa da kendi açma ayarıyla oluşur: `AC-search-alerts-012`.
- Bildirim türü metin sütunudur; yazı başına tek kayıt türe özel unique index ile korunur: `conduit-api:src/conduit/models/notification.py:39`, `conduit-api:src/conduit/models/notification.py:60`.
- Bildirimler sayfası her türün metnini kendisi seçer: `conduit-web:src/NotificationsPage.tsx:27`.
- Bugün takip grubu yoktur; `openspec/specs/` altında grup capability'si bulunmaz, gruplar #749 ile gelecek [tahmin].

### Değişecekler ve eklenecekler

- Takip grubuna `notify` alanı ve onu açıp kapatan istek.
- Yeni `group` bildirim türü.
- Grup yönetiminin yanında `Yeni yazı bildirimi: <grup adı>` onay kutusu.
- Bildirimler sayfasında `group` türünün metni.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
