# announcements Specification

## Purpose

Kullanıcının yazı yazmadan takipçilerine kısa bir duyuru yayımlamasını, takipçilerin bundan haberdar olmasını ve duyurunun profilde görünmesini tanımlar.

## Requirements

### Requirement: Duyuru yayımlama
Sistem, geçerli token'lı `POST /api/announcements` isteğindeki `announcement.body` metnini kenar boşluklarını atıp satır sonlarını koruyarak kaydetmeli ve 201 ile `announcement` (`id`, `body`, `createdAt`) döndürmelidir (SHALL).

#### Scenario: AC-announcements-001 Duyuru yayımlanır
- **GIVEN** yeni bir kullanıcı giriş yapmıştır
- **WHEN** istemci `POST /api/announcements` isteğini `{"announcement": {"body": "  Bu hafta yazı yok\nHaftaya görüşürüz  "}}` gövdesiyle gönderir
- **THEN** HTTP status 201 döner
- **AND** `announcement.body` alanı `Bu hafta yazı yok\nHaftaya görüşürüz` olur
- **AND** `announcement.id` alanı bir tam sayıdır
- **AND** `announcement.createdAt` alanı ISO 8601 biçiminde bir tarih-saattir

### Requirement: Duyuru metninin doğrulanması
Metin eksik, boş ya da yalnızca boşluksa `can't be blank`, string değilse `is invalid`, kenar boşlukları atıldıktan sonra 280 karakterden uzunsa `is too long (maximum is 280 characters)` hatası `errors.body` içinde 422 ile dönmelidir (SHALL). Reddedilen istek duyuru oluşturmamalı ve günlük hakkı harcamamalıdır (MUST NOT).

#### Scenario: AC-announcements-002 Boş ve yanlış tipte metin
- **GIVEN** yeni bir kullanıcı giriş yapmıştır
- **WHEN** istemci sırayla `{}`, `{"announcement": {"body": "   "}}` ve `{"announcement": {"body": 5}}` gövdeli `POST /api/announcements` istekleri gönderir
- **THEN** üç istek de HTTP status 422 döner
- **AND** ilk iki gövde `{"errors": {"body": ["can't be blank"]}}` olur
- **AND** üçüncü gövde `{"errors": {"body": ["is invalid"]}}` olur
- **AND** `GET /api/announcements/latest?author=<username>` cevabında `announcement` `null` olur

#### Scenario: AC-announcements-003 Uzunluk sınırı
- **GIVEN** yeni bir kullanıcı giriş yapmıştır
- **WHEN** istemci önce 281 karakterlik, sonra 280 karakterlik metinle `POST /api/announcements` gönderir
- **THEN** ilk istek 422 ile `{"errors": {"body": ["is too long (maximum is 280 characters)"]}}` döner
- **AND** ikinci istek HTTP status 201 döner

### Requirement: Günlük duyuru sınırı
Sistem, kullanıcının son 24 saat içinde yayımladığı bir duyurusu varsa yeni duyuruyu 422 ve `{"errors": {"announcement": ["daily limit reached"]}}` ile reddetmelidir (SHALL). Silinen duyuru da sayılmalıdır (MUST). Aynı anda gelen isteklerden yalnızca biri yayımlanmalıdır (MUST).

#### Scenario: AC-announcements-004 Aynı gün ikinci duyuru
- **GIVEN** bir takipçisi olan kullanıcı `birinci` metinli duyuru yayımlamıştır
- **WHEN** aynı kullanıcı `ikinci` metinli duyuru gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"announcement": ["daily limit reached"]}}` olur
- **AND** `GET /api/announcements/latest?author=<username>` cevabında `announcement.body` `birinci` olur
- **AND** takipçinin `GET /api/notifications` cevabında `notificationsCount` `1` olur

#### Scenario: AC-announcements-005 Silmek hakkı geri vermez
- **GIVEN** kullanıcı duyuru yayımlamış ve silmiştir
- **WHEN** aynı kullanıcı yeni bir duyuru gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"announcement": ["daily limit reached"]}}` olur

#### Scenario: AC-announcements-006 Aynı anda iki istek
- **GIVEN** yeni bir kullanıcının bir takipçisi vardır
- **WHEN** kullanıcı iki `POST /api/announcements` isteğini aynı anda gönderir
- **THEN** isteklerden biri 201, öteki 422 döner
- **AND** takipçinin `GET /api/notifications` cevabında `notificationsCount` `1` olur

### Requirement: Takipçilere duyuru bildirimi
Sistem, duyuru yayımlanınca yazarın o andaki her takipçisine `type` değeri `announcement`, `actor` değeri yazar, `article` değeri `null` olan ve `announcement.body` taşıyan bir bildirim oluşturmalıdır (SHALL). Yazara, takip etmeyene ve `announcement` türünü kapatana oluşmamalıdır (MUST NOT).

#### Scenario: AC-announcements-007 Takipçi bildirim alır
- **GIVEN** yeni bir yazarı yeni bir kullanıcı takip etmektedir ve takip etmeyen başka bir yeni kullanıcı vardır
- **WHEN** yazar `Bu hafta yazı yok` metinli duyuru yayımlar
- **THEN** takipçinin `GET /api/notifications` cevabında `notifications[0].type` `announcement` olur
- **AND** `notifications[0].actor.username` yazarın username'idir
- **AND** `notifications[0].article` `null` olur
- **AND** `notifications[0].announcement.body` `Bu hafta yazı yok` olur
- **AND** `unreadCount` `1` olur
- **AND** takip etmeyenin ve yazarın cevaplarında `announcement` türünde bildirim bulunmaz

#### Scenario: AC-announcements-008 Bildirimi kapatan almaz
- **GIVEN** yazarın takipçisi `PUT /api/user` ile `notificationPreferences.announcement` değerini `false` yapmıştır
- **WHEN** yazar duyuru yayımlar
- **THEN** takipçinin `GET /api/notifications` cevabında `notificationsCount` `0` olur
- **AND** takipçinin token'ı ile `GET /api/announcements/latest?author=<yazar>` cevabında `announcement.body` duyurunun metnidir

### Requirement: Son duyuruyu okuma
Sistem, oturum istemeyen `GET /api/announcements/latest?author=<username>` isteğine 200 ile yazarın en son yayımladığı duyuruyu `announcement` alanında döndürmelidir (SHALL). Duyuru yoksa ya da sonuncusu silinmişse alan `null` olmalıdır (MUST). Kullanıcı yoksa 404 dönmelidir (MUST).

#### Scenario: AC-announcements-009 Son duyuru herkese açıktır
- **GIVEN** bir kullanıcı duyuru yayımlamış, başka bir yeni kullanıcı yayımlamamıştır
- **WHEN** oturumsuz istemci iki kullanıcı için `GET /api/announcements/latest?author=<username>` çağırır
- **THEN** iki istek de HTTP status 200 döner
- **AND** ilk cevapta `announcement.body` yayımlanan metindir
- **AND** ikinci cevapta `announcement` `null` olur

#### Scenario: AC-announcements-010 Olmayan kullanıcı
- **GIVEN** API çalışıyor
- **WHEN** istemci `GET /api/announcements/latest?author=nobody-<benzersiz>` çağırır
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"profile": ["not found"]}}` olur

### Requirement: Duyuruyu silme
Sistem, yazarın `DELETE /api/announcements/:id` isteğiyle duyuruyu ve bildirimlerini silip 204 döndürmelidir (SHALL). Olmayan ya da silinmiş duyuru 404 `{"errors": {"announcement": ["not found"]}}`, başkasının duyurusu 403 `{"errors": {"announcement": ["forbidden"]}}` almalıdır (MUST).

#### Scenario: AC-announcements-011 Silinen duyuru kalkar
- **GIVEN** bir takipçisi olan kullanıcı duyuru yayımlamıştır
- **WHEN** kullanıcı duyuruyu `DELETE /api/announcements/:id` ile iki kez siler
- **THEN** ilk istek HTTP status 204 döner
- **AND** ikinci istek 404 ile `{"errors": {"announcement": ["not found"]}}` döner
- **AND** `GET /api/announcements/latest?author=<username>` cevabında `announcement` `null` olur
- **AND** takipçinin `GET /api/notifications` cevabında `notificationsCount` ve `unreadCount` `0` olur

#### Scenario: AC-announcements-012 Başkasının duyurusu silinemez
- **GIVEN** `ali` duyuru yayımlamıştır ve `veli` giriş yapmıştır
- **WHEN** `veli` bu duyuruya `DELETE` gönderir
- **THEN** HTTP status 403 döner
- **AND** gövde `{"errors": {"announcement": ["forbidden"]}}` olur
- **AND** `GET /api/announcements/latest?author=<ali>` cevabında duyuru durur

### Requirement: Duyuru isteklerinde oturum
Sistem, `POST /api/announcements` ve `DELETE /api/announcements/:id` isteklerinde token yoksa ya da geçersizse 401 döndürmelidir (SHALL).

#### Scenario: AC-announcements-013 Oturumsuz yazma ve silme
- **GIVEN** bir kullanıcının duyurusu vardır
- **WHEN** istemci `Authorization` header'ı olmadan `POST /api/announcements` ve bu duyuruya `DELETE` gönderir
- **THEN** iki istek de HTTP status 401 döner
- **AND** iki gövde de `{"errors": {"token": ["is missing"]}}` olur

### Requirement: Engellenen kullanıcıdan duyuruyu gizleme
Engel sürerken yazarın engellediği kullanıcıya, token'ıyla yaptığı son duyuru okumasında `announcement` `null` dönmeli, yazarın duyuru bildirimleri de listesinde, sayılarında ve dışa aktarmasında bulunmamalıdır (SHALL). Engel kalkınca silinmemiş duyuru ve bildirimleri yeniden görünmelidir (MUST).

#### Scenario: AC-announcements-014 Engellenen duyuruyu görmez
- **GIVEN** `veli`, `ali` kullanıcısını takip ederken `ali` duyuru yayımlamış, sonra `veli` kullanıcısını engellemiştir
- **WHEN** `veli` token'ı ile `ali` kullanıcısının son duyurusunu, bildirimlerini ve veri dışa aktarmasını okur
- **THEN** son duyuru cevabında `announcement` `null` olur
- **AND** bildirim cevabında `notificationsCount` ve `unreadCount` `0` olur
- **AND** dışa aktarmanın `notifications` alanında `announcement` türünde öğe bulunmaz

#### Scenario: AC-announcements-015 Engel kalkınca görünür
- **GIVEN** `ali` duyurusunu bildirim olarak almış `veli` kullanıcısını engellemiştir
- **WHEN** `ali` engeli kaldırır ve `veli` son duyuruyu ve bildirimlerini okur
- **THEN** son duyuru cevabında `announcement.body` duyurunun metnidir
- **AND** bildirim cevabında `notificationsCount` `1` olur

### Requirement: Hesapla birlikte duyuruların silinmesi
Sistem, hesap silinince kullanıcının duyurularını ve bunların bildirimlerini silmelidir (SHALL).

#### Scenario: AC-announcements-016 Silinen hesabın duyurusu
- **GIVEN** bir takipçisi olan kullanıcı duyuru yayımlamıştır
- **WHEN** kullanıcı hesabını siler
- **THEN** HTTP status 204 döner
- **AND** takipçinin `GET /api/notifications` cevabında `notificationsCount` `0` olur

### Requirement: Profilde duyuru yazma ve silme
Web uygulaması, kullanıcının kendi profilinde `textarea[name="announcement"]` alanını, `Duyuru Yayımla` butonunu ve `24 saatte bir duyuru yazabilirsiniz; silmek bu hakkı geri vermez.` açıklamasını göstermelidir (SHALL). Yayımlanan duyuru sayfa yenilenmeden `.announcement` öğesinde görünmeli, alan boşalmalı, `Duyuruyu Sil` butonu duyuruyu kaldırmalıdır (MUST).

#### Scenario: AC-announcements-017 Profilden yayımlama
- **GIVEN** yeni bir kullanıcı kendi profil sayfasındadır
- **WHEN** `textarea[name="announcement"]` alanına `Bu hafta yazı yok` yazıp `Duyuru Yayımla` butonuna basar
- **THEN** sayfa yenilenmeden `.announcement` öğesinde `Bu hafta yazı yok` görünür
- **AND** `textarea[name="announcement"]` alanı boşalır
- **AND** `24 saatte bir duyuru yazabilirsiniz; silmek bu hakkı geri vermez.` metni görünür

#### Scenario: AC-announcements-018 Profilden silme
- **GIVEN** kullanıcı duyurusunun göründüğü kendi profil sayfasındadır
- **WHEN** `Duyuruyu Sil` butonuna basar
- **THEN** `.announcement` öğesi sayfadan kalkar
- **AND** sayfa yenilendikten sonra da `.announcement` öğesi bulunmaz

### Requirement: Duyuru hataları
Web uygulaması, reddedilen duyuruda `.error-messages` listesinde hatanın Türkçesini göstermeli ve yazılan metni korumalıdır (SHALL): günlük sınırda `24 saatte en fazla bir duyuru yazabilirsiniz`, boş metinde `Metin boş bırakılamaz`, uzun metinde `Metin en fazla 280 karakter olabilir`.

#### Scenario: AC-announcements-019 Sınır ve uzunluk mesajı
- **GIVEN** bugün duyuru yayımlamış kullanıcı kendi profil sayfasındadır
- **WHEN** alana `ikinci` yazıp `Duyuru Yayımla` butonuna basar, sonra 281 karakterlik metinle yeniden basar
- **THEN** ilk basışta `.error-messages` listesinde `24 saatte en fazla bir duyuru yazabilirsiniz` görünür
- **AND** ilk basıştan sonra alanda `ikinci` durur
- **AND** ikinci basışta listede `Metin en fazla 280 karakter olabilir` görünür

### Requirement: Başkasının profilinde duyuru
Web uygulaması, profil sayfasında son duyuruyu metni ve tarihiyle `.announcement` öğesinde düz metin olarak, satır sonlarını koruyarak göstermelidir (SHALL). Başkasının profilinde yazma alanı ve silme butonu, duyuru yokken `.announcement` öğesi bulunmamalıdır (MUST NOT). Uzun metin sayfayı yana kaydırmamalıdır (MUST NOT).

#### Scenario: AC-announcements-020 Ziyaretçi duyuruyu görür
- **GIVEN** bir kullanıcı `<b>ara</b>` metinli duyuru yayımlamış, başka bir kullanıcı yayımlamamıştır
- **WHEN** oturumsuz ziyaretçi iki profili açar
- **THEN** ilk profilde `.announcement` öğesinde `<b>ara</b>` metni yazıldığı gibi görünür
- **AND** ilk profilde `textarea[name="announcement"]` ve `Duyuruyu Sil` butonu bulunmaz
- **AND** ikinci profilde `.announcement` öğesi bulunmaz

#### Scenario: AC-announcements-021 Dar ekranda uzun metin
- **GIVEN** bir kullanıcının boşluksuz 280 karakterlik duyurusu vardır
- **WHEN** ziyaretçi profili 360 px genişlikte açar
- **THEN** sayfa yana kaymaz

### Requirement: Bildirimler sayfasında duyuru
Web uygulaması, duyuru bildirimini `/notifications` sayfasında `<username> bir duyuru yayımladı: <metin>` metinli `.notification-item` öğesi olarak göstermelidir (SHALL). Öğedeki link `/profile/<username>` adresine gitmelidir (MUST).

#### Scenario: AC-announcements-022 Duyuru bildirimi profile götürür
- **GIVEN** takipçinin `Bu hafta yazı yok` metinli duyuru bildirimi vardır
- **WHEN** takipçi `/notifications` adresini açıp `.notification-item` içindeki linke tıklar
- **THEN** tıklanan linkin metni `<username> bir duyuru yayımladı: Bu hafta yazı yok` olur
- **AND** adres `/profile/<username>` olur
