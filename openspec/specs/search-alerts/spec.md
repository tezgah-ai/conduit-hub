# search-alerts Specification

## Purpose

Kullanıcının seçtiği kayıtlı aramalara uyan yeni yayımlanan yazılardan bildirimle haberdar olmasını tanımlar.

## Requirements

### Requirement: Kayıtlı arama başına bildirim ayarı
Sistem her kayıtlı aramada `notify` boolean alanını saklamalı ve `savedSearch` cevaplarında döndürmelidir (SHALL). Alan yeni ve mevcut aramalarda `false` olmalıdır (MUST). `PUT /api/user/saved-searches/:id/notification` isteği `savedSearch.notify` değerini yalnızca o aramaya yazmalı ve 200 ile `savedSearch` döndürmelidir (MUST).

#### Scenario: AC-search-alerts-001 Başta kapalı
- **GIVEN** yeni bir kullanıcı vardır
- **WHEN** bir arama kaydeder ve kayıtlı aramalarını okur
- **THEN** o aramanın `notify` alanı `false` olur

#### Scenario: AC-search-alerts-002 Tek aramada açma
- **GIVEN** kullanıcının `A` ve `B` adlı iki kayıtlı araması vardır
- **WHEN** `A` araması için `{"savedSearch": {"notify": true}}` gövdesiyle `PUT /api/user/saved-searches/:id/notification` isteğini gönderir, sonra `A` aramasının adını değiştirir
- **THEN** ilk istek HTTP status 200 ve `savedSearch.notify` alanında `true` döner
- **AND** kayıtlı aramalar okununca `A` aramasının `notify` alanı `true` olur
- **AND** `B` aramasının `notify` alanı `false` kalır
- **AND** `GET /api/user/export` cevabında `A` aramasının `notify` alanı `true` olur

### Requirement: Geçersiz ya da yetkisiz bildirim ayarı
Bildirim ayarı isteği token yoksa ya da geçersizse 401 almalıdır (SHALL). Başkasının araması olmayan arama gibi 404 almalı ve değişmemelidir (MUST). `savedSearch.notify` boolean değilse ya da yoksa sistem 422 ve `{"errors": {"notify": ["is invalid"]}}` döndürmeli, aramayı değiştirmemelidir (MUST).

#### Scenario: AC-search-alerts-003 Boolean olmayan değer
- **GIVEN** kullanıcının bildirimi kapalı bir kayıtlı araması vardır
- **WHEN** bildirim ayarı isteğini sırayla `{"savedSearch": {"notify": "true"}}` ve `{"savedSearch": {}}` gövdeleriyle gönderir
- **THEN** iki cevapta da HTTP status 422 döner
- **AND** iki gövde de `{"errors": {"notify": ["is invalid"]}}` olur
- **AND** aramanın `notify` alanı `false` kalır

#### Scenario: AC-search-alerts-004 Başkası ya da oturumsuz istemci
- **GIVEN** `ali` kullanıcısının bildirimi kapalı bir kayıtlı araması vardır
- **WHEN** başka bir kullanıcı ve oturumsuz bir istemci bu aramanın `notify` değerini `true` yapmak ister
- **THEN** başka kullanıcı HTTP status 404 ve `{"errors": {"savedSearch": ["not found"]}}` alır
- **AND** oturumsuz istek HTTP status 401 alır
- **AND** `ali` kullanıcısının aramasında `notify` alanı `false` kalır

### Requirement: Uyan yeni yazının bildirimi
Sistem, bir yazı ilk kez yayımlandığında, bildirimi açık bir kayıtlı aramanın `q` metnine uyuyorsa arama sahibine `search` türünde, `actor` alanı yazarı ve `article` alanı yazıyı gösteren bir bildirim oluşturmalıdır (SHALL). Eşleşme yazı aramasının kurallarıyla yapılmalıdır (MUST). Aramanın `period` ve `sort` seçimleri yeni yazıyı elememelidir (MUST NOT).

#### Scenario: AC-search-alerts-005 Uyan yazı bildirilir
- **GIVEN** `ali` benzersiz `u` metnini arayan kayıtlı aramasının bildirimini açmıştır ve yazarı takip etmemektedir
- **WHEN** yazar başlığında `u` metninin büyük harfli hâli geçen bir yazı yayımlar ve `ali` `GET /api/notifications` çağırır
- **THEN** `notifications[0].type` alanı `search` olur
- **AND** `notifications[0].actor.username` alanı yazarın username'idir
- **AND** `notifications[0].article` alanı `{"slug": <slug>, "title": <title>}` olur
- **AND** `unreadCount` alanı `1` olur

#### Scenario: AC-search-alerts-006 Uymayan yazı ve kapalı arama
- **GIVEN** `ali` kullanıcısının `u` arayan bildirimi açık, `v` arayan bildirimi kapalı iki kayıtlı araması vardır
- **WHEN** başka bir yazar `v` geçen ama `u` geçmeyen bir yazı yayımlar
- **THEN** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur

#### Scenario: AC-search-alerts-007 Taslak yayımlanınca bildirilir
- **GIVEN** `ali` `u` arayan kayıtlı aramasının bildirimini açmıştır ve başka bir yazarın `u` geçen bir taslağı vardır
- **WHEN** `ali` bildirimlerini okur, yazar taslağı yayımlar ve `ali` yeniden okur
- **THEN** ilk cevapta `notificationsCount` alanı `0` olur
- **AND** ikinci cevapta `notificationsCount` alanı `1` olur

#### Scenario: AC-search-alerts-008 Zamanlanmış yazı
- **GIVEN** `ali` `u` arayan kayıtlı aramasının bildirimini açmıştır ve başka bir yazar `u` geçen bir yazıyı birkaç saniye sonrasına zamanlamıştır
- **WHEN** yayın zamanı geçince arada başka istek olmadan `ali` `GET /api/notifications` çağırır
- **THEN** `notifications[0].type` alanı `search` olur
- **AND** `notifications[0].createdAt` alanı seçilen yayın zamanıdır

#### Scenario: AC-search-alerts-009 Tarih ve sıralama seçimi bildirimi engellemez
- **GIVEN** `ali` `u` metnini `period` `week` ve `sort` `favorites` değerleriyle kaydetmiş ve bildirimini açmıştır
- **WHEN** başka bir yazar `u` geçen, hiç favorilenmemiş bir yazı yayımlar
- **THEN** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `1` olur

### Requirement: Yazı başına tek bildirim
Sistem, bir yazı için bir kullanıcıya en çok bir `search` bildirimi oluşturmalıdır (SHALL). Kullanıcıya o yazının `article` bildirimi oluşuyorsa `search` bildirimi oluşmamalı, yazının güncellenmesi yeni `search` bildirimi oluşturmamalıdır (MUST NOT).

#### Scenario: AC-search-alerts-010 İki arama aynı yazıya uyar
- **GIVEN** `ali` kullanıcısının `u` ve `v` arayan, bildirimi açık iki kayıtlı araması vardır
- **WHEN** başka bir yazar hem `u` hem `v` geçen bir yazı yayımlar
- **THEN** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `1` olur

#### Scenario: AC-search-alerts-011 Takip edilen yazar
- **GIVEN** `ali` yazarı takip etmekte ve `u` arayan kayıtlı aramasının bildirimini açmıştır
- **WHEN** yazar `u` geçen bir yazı yayımlar
- **THEN** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `1` olur
- **AND** `notifications[0].type` alanı `article` olur

#### Scenario: AC-search-alerts-012 Takip bildirimi kapalıyken
- **GIVEN** `ali` yazarı takip etmekte, `article` bildirim türünü kapatmış ve `u` arayan kayıtlı aramasının bildirimini açmıştır
- **WHEN** yazar `u` geçen bir yazı yayımlar
- **THEN** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `1` olur
- **AND** `notifications[0].type` alanı `search` olur

#### Scenario: AC-search-alerts-013 Yazı güncellenince yeniden bildirilmez
- **GIVEN** `ali` `u` arayan aramasının `search` bildirimini okunmuş yapmıştır; ayrıca `v` arayan bildirimi açık bir araması vardır
- **WHEN** yazar o yazıyı `v` de geçecek biçimde günceller
- **THEN** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `1` olur
- **AND** `unreadCount` alanı `0` olur

### Requirement: Kendi yazısı ve engel
Sistem, kullanıcının kendi yazısı için ve arama sahibiyle yazardan biri ötekini engelliyorken `search` bildirimi oluşturmamalıdır (MUST NOT).

#### Scenario: AC-search-alerts-014 Kendi yazısı
- **GIVEN** `ali` `u` arayan kayıtlı aramasının bildirimini açmıştır
- **WHEN** `ali` `u` geçen bir yazı yayımlar
- **THEN** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur

#### Scenario: AC-search-alerts-015 Engel iki yönde de bildirimi önler
- **GIVEN** `ali` ve `ayse` `u` arayan aramalarının bildirimini açmıştır; `ali` yazarı engellemiştir, yazar da `ayse` kullanıcısını engellemiştir
- **WHEN** yazar `u` geçen bir yazı yayımlar
- **THEN** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur
- **AND** `ayse` kullanıcısının cevabında `notificationsCount` alanı `0` olur

### Requirement: Ayar değişikliğinin kapsamı
Sistem, `notify` açılmadan önce yayımlanmış yazıları bildirmemelidir (MUST NOT). Bildirimi kapatma ya da aramayı silme yeni bildirimi durdurmalı, oluşmuş bildirimleri korumalıdır (SHALL).

#### Scenario: AC-search-alerts-016 Geçmiş yazılar bildirilmez
- **GIVEN** `u` geçen bir yazı yayımlanmıştır ve `ali` kullanıcısının `u` arayan bildirimi kapalı bir araması vardır
- **WHEN** `ali` bildirimi açar ve `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `0` olur

#### Scenario: AC-search-alerts-017 Kapatılan ve silinen arama
- **GIVEN** `ali` `u` ve `v` arayan iki aramasının bildirimini açmış, `u` geçen bir yazı için `search` bildirimi almıştır
- **WHEN** `u` aramasının bildirimini kapatır, `v` aramasını siler ve başka bir yazar `u` ve `v` geçen yeni bir yazı yayımlar
- **THEN** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `1` olur

### Requirement: Web'de kayıtlı arama bildirimi kutusu
Web uygulaması, `.saved-searches` bölümünde `Düzenle` düğmesine basılınca her aramanın yanında `Yeni yazı bildirimi` erişilebilir adlı, kayıtlı değeri gösteren bir onay kutusu sunmalıdır (SHALL). Değişiklik ayrı düğmeye basmadan kaydedilmeli, kayıt başarısızsa kutu eski değerine dönüp `İstek tamamlanamadı` görünmelidir (MUST).

#### Scenario: AC-search-alerts-018 Kutuyla açma
- **GIVEN** bildirimi kapalı tek kayıtlı araması olan oturumlu kullanıcı `/` sayfasındadır
- **WHEN** `Düzenle` düğmesine basar, `Yeni yazı bildirimi` kutusunu işaretler, sayfayı yeniler ve yeniden `Düzenle` düğmesine basar
- **THEN** kutu işaretli görünür

#### Scenario: AC-search-alerts-019 Kayıt başarısız
- **GIVEN** bildirim ayarı isteği 500 döner ve bildirimi kapalı tek araması olan kullanıcı `/` sayfasında `Düzenle` düğmesine basmıştır
- **WHEN** `Yeni yazı bildirimi` kutusunu işaretler
- **THEN** kutu yeniden işaretsiz görünür
- **AND** sayfada `İstek tamamlanamadı` metni görünür

### Requirement: Bildirimler sayfasında arama bildirimi
Web uygulaması, `search` bildirimini `/notifications` sayfasında `<username>, <title> makalesi kayıtlı aramanıza uyuyor` metinli bir `.notification-item` öğesi olarak göstermelidir (SHALL). Öğedeki link `/article/<slug>` adresine gitmelidir (MUST).

#### Scenario: AC-search-alerts-020 Bildirim yazıya götürür
- **GIVEN** kullanıcının bir `search` bildirimi vardır
- **WHEN** `/notifications` adresini açıp `.notification-item` içindeki linke tıklar
- **THEN** tıklanan linkin metni `<username>, <title> makalesi kayıtlı aramanıza uyuyor` olur
- **AND** adres `/article/<slug>` olur
