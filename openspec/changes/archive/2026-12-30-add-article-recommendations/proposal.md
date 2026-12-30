# Yazıyı takipçiye önerme

## Neden

Kullanıcı beğendiği bir yazıyı, kendisini takip eden belli bir kişiye uygulama içinden gönderemiyor.

## Ne değişiyor

- Makale sayfasına `Öner` butonu gelir: takipçilerden biri seçilir, istenirse en çok 280 karakterlik bir not yazılır.
- Alıcıya yazıya götüren bir bildirim gider; not bildirimde görünür.
- Aynı yazı aynı kişiye bir kez önerilir; bir kullanıcı 24 saatte en çok on öneri gönderir.
- Yazı önerisi bildirimi ayarlardan kapatılabilir.
- Gönderilen öneriler veri dışa aktarmaya girer.

## Kullanıcı

Oturum açmış, en az bir takipçisi olan okuyucu (gönderen) ve onu takip eden kişi (alıcı).

## Kapsam dışı

- Takip etmeyen birine ya da e-postayla öneri.
- Tek seferde birden çok kişiye öneri.
- Öneriyi geri alma, düzenleme ya da gönderilenleri listeleyen bir sayfa.
- Öneriye cevap yazma ve takipçi listesinde ayrı arama kutusu.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

- `conduit-api`: yeni endpoint'ler, kayıt tablosu, bildirim türü, tercih ve dışa aktarma alanı. Önce merge edilir.
- `conduit-web`: makale sayfasındaki buton ve panel, bildirim satırı, ayar kutusu.

### Mevcut durum

- Yedi bildirim türünün tercihi vardır ve User cevabında yedi alanla döner: `conduit-api:src/conduit/models/user.py:7`, `conduit-api:src/conduit/api/users.py:24`.
- Ayarlar sayfası yedi onay kutusu gösterir: `conduit-web:src/NotificationSettings.tsx:7`.
- Bildirim cevabı `type`, `actor`, `article` alanlarını ve yalnızca bazı türlerde ek bir nesneyi taşır: `conduit-api:src/conduit/api/notifications.py:18`.
- Silinmiş makalenin bildirimi gösterilmez ve sayılmaz: `conduit-api:src/conduit/repositories/notifications.py:120`.
- Engelleme iki kullanıcı arasındaki takipleri kaldırır ve engel sürerken yeniden takip edilemez: AC-blocking-008, AC-blocking-009.
- Takipçi adları bugün yalnızca veri dışa aktarmada döner: `conduit-api:src/conduit/repositories/exports.py:238`.
- Makale sayfasının işlem çubuğunda öneri butonu yoktur: `conduit-web:src/ArticlePage.tsx:331`.
- Yeni liste ve yazım hatası formlarında öğeler arasında en az 8 px boşluk istenir: AC-form-fields-007, AC-form-fields-009, AC-form-fields-010.
- Bildirim sayfası her tür için sabit bir cümle kurar: `conduit-web:src/NotificationsPage.tsx:15`.

### Değişecekler ve eklenecekler

- `GET` ve `POST /api/articles/:slug/recommendations` eklenir.
- `recommendation` bildirim türü ve aynı adlı tercih eklenir. Tercih nesnesi ve ayarlardaki kutular yediden sekize çıkar; bu mevcut davranışı değiştirir.
- Veri dışa aktarmaya `recommendations` alanı eklenir ve `notificationPreferences` sekiz alan taşır.
- İşlem çubuğuna oturumlu kullanıcı için `Öner` butonu eklenir.

### Etkilenen mevcut acceptance example'ler

- AC-notification-preferences-001
- AC-notification-preferences-002
- AC-notification-preferences-003
- AC-notification-preferences-011
- AC-data-export-021

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `AC-notification-preferences-001`: bugün yeni hesapta yedi tür açık döner → bu işten sonra `recommendation` ile sekiz tür açık döner.
- `AC-notification-preferences-002`: bugün bir tür kapatılınca öteki altı alan `true` kalır → bu işten sonra öteki yedi alan `true` kalır.
- `AC-notification-preferences-003`: bugün reddedilen istekten sonra yedi tür `true` kalır → bu işten sonra sekiz tür `true` kalır.
- `AC-notification-preferences-011`: bugün ayarlarda yedi onay kutusu vardır → bu işten sonra `Takip ettiklerimden yazı önerisi` ile sekiz kutu vardır.
- `AC-data-export-021`: bugün dışa aktarmada `favorite` dışındaki altı alan `true` döner → bu işten sonra `recommendation` dahil yedi alan `true` döner.
