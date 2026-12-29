# typo-suggestions Specification

## Purpose

Okuyucunun bir makaledeki yazım hatasını yazara özel olarak önermesini, yazarın öneriyi cevaplamasını ve iki tarafın bundan bildirimle haberdar olmasını tanımlar.

## Requirements

### Requirement: Yazım önerisi gönderme
Sistem, geçerli token'lı `POST /api/articles/:slug/suggestions` isteğiyle, yayımlanmış bir makale için `suggestion.original` ve `suggestion.correction` alanlarından bir öneri oluşturmalı ve 201 döndürmelidir (SHALL). İki alanın baştaki ve sondaki boşlukları kırpılmalıdır (MUST). Metnin makalede geçmesi aranmaz.

#### Scenario: AC-typo-suggestions-001 Öneri gönderme
- **GIVEN** yazarın yayımlanmış bir makalesi vardır ve `ali` yazar değildir
- **WHEN** `ali` `original` değeri `  Herkez geldi.  `, `correction` değeri `Herkes geldi.` olan öneriyi gönderir
- **THEN** HTTP status 201 döner
- **AND** `suggestion.original` alanı `Herkez geldi.` olur
- **AND** `suggestion.correction` alanı `Herkes geldi.` olur
- **AND** `suggestion.status` alanı `pending` olur
- **AND** `suggestion.sender.username` alanı `<ali>` olur

#### Scenario: AC-typo-suggestions-002 Yorumlara kapalı makale
- **GIVEN** yazar makalesini yorumlara kapatmıştır
- **WHEN** başka bir kullanıcı bu makaleye öneri gönderir
- **THEN** HTTP status 201 döner

### Requirement: Öneri gönderemeyecek durumlar
Sistem öneri gönderme isteğinde sırasıyla token yoksa ya da geçersizse 401, yayımlanmış makale yoksa 404, gönderen makalenin yazarıysa 403, yazar göndereni engellediyse 403 döndürmeli ve öneri oluşturmamalıdır (SHALL). Bu kontroller alan doğrulamasından önce yapılmalıdır (MUST).

#### Scenario: AC-typo-suggestions-003 Engellenen okuyucu
- **GIVEN** yazar `veli` kullanıcısını engellemiştir
- **WHEN** `veli` yazarın makalesine geçerli bir öneri gönderir
- **THEN** HTTP status 403 döner
- **AND** gövde `{"errors": {"suggestion": ["blocked"]}}` olur
- **AND** yazarın öneri listesinde `suggestionsCount` alanı `0` olur
- **AND** yazarın `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur

#### Scenario: AC-typo-suggestions-004 Kendi makalesine öneri
- **GIVEN** yazarın yayımlanmış bir makalesi vardır
- **WHEN** yazar kendi makalesine öneri gönderir
- **THEN** HTTP status 403 döner
- **AND** gövde `{"errors": {"suggestion": ["forbidden"]}}` olur

#### Scenario: AC-typo-suggestions-005 Token'sız istek ve taslak
- **GIVEN** yazarın bir taslağı vardır
- **WHEN** taslağa öneri önce `Authorization` header'ı olmadan, sonra başka bir kullanıcının token'ı ile gönderilir
- **THEN** ilk istek 401 ile `{"errors": {"token": ["is missing"]}}` döner
- **AND** ikinci istek 404 ile `{"errors": {"article": ["not found"]}}` döner

### Requirement: Öneri metninin doğrulanması
Sistem, `original` ve `correction` alanları eksik, `null` ya da kırpılınca boşsa `can't be blank`, string değilse `is invalid`, 1000 Unicode karakterden uzunsa `is too long (maximum is 1000 characters)` ile 422 döndürmelidir (SHALL). Kırpılmış iki metin birebir aynıysa `correction` için `is the same as original` dönmelidir (MUST).

#### Scenario: AC-typo-suggestions-006 Boş ve yanlış tipte alanlar
- **GIVEN** `ali` başka bir yazarın yayımlanmış makalesine öneri gönderecektir
- **WHEN** önce `{}` gövdesini, sonra `original` değeri `"   "` ve `correction` değeri `5` olan gövdeyi gönderir
- **THEN** ilk cevap 422 ile `{"errors": {"original": ["can't be blank"], "correction": ["can't be blank"]}}` olur
- **AND** ikinci cevap 422 ile `{"errors": {"original": ["can't be blank"], "correction": ["is invalid"]}}` olur

#### Scenario: AC-typo-suggestions-007 Uzunluk sınırı
- **GIVEN** `ali` başka bir yazarın yayımlanmış makalesine öneri gönderecektir
- **WHEN** önce `original` değeri 1000 karakter olan, sonra `original` değeri 1001 karakter olan geçerli bir öneri gönderir
- **THEN** ilk istek HTTP status 201 döner
- **AND** ikinci istek 422 ile `{"errors": {"original": ["is too long (maximum is 1000 characters)"]}}` döner

#### Scenario: AC-typo-suggestions-008 Düzeltme aynı metin
- **GIVEN** `ali` başka bir yazarın yayımlanmış makalesine öneri gönderecektir
- **WHEN** `original` değeri `Herkes`, `correction` değeri ` Herkes ` olan öneriyi gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"correction": ["is the same as original"]}}` olur

### Requirement: Tekrarlanan öneri
Sistem, aynı kullanıcının aynı makaleye kırpılmış `original` ve `correction` değerleri birebir aynı olan ikinci önerisine, ilki cevaplanmış olsa da, 422 ve `{"errors": {"suggestion": ["already exists"]}}` döndürmeli, yeni öneri ve bildirim oluşturmamalıdır (SHALL).

#### Scenario: AC-typo-suggestions-009 Aynı öneri ikinci kez
- **GIVEN** `ali` yazarın makalesine bir öneri göndermiştir
- **WHEN** aynı öneriyi yeniden gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"suggestion": ["already exists"]}}` olur
- **AND** yazarın `GET /api/notifications` cevabında `notificationsCount` alanı `1` olur

### Requirement: Önerileri yalnızca yazar görür
Sistem, `GET /api/articles/:slug/suggestions` isteğine makalenin yazarı için 200 ile `suggestions` (en yeniden eskiye) ve `suggestionsCount` döndürmelidir (SHALL). Token yoksa ya da geçersizse 401, yayımlanmış makale yoksa 404, istek yapan yazar değilse 403 dönmelidir (MUST). Öneriler başka hiçbir makale ya da yorum cevabında bulunmamalıdır (MUST NOT).

#### Scenario: AC-typo-suggestions-010 Yazarın listesi
- **GIVEN** `ali`, sonra `ayse` yazarın makalesine birer öneri göndermiştir
- **WHEN** yazar `GET /api/articles/<slug>/suggestions` çağırır
- **THEN** HTTP status 200 döner
- **AND** `suggestions` dizisinde sırasıyla `ayse` ve `ali` kullanıcılarının önerileri bulunur
- **AND** `suggestionsCount` alanı `2` olur
- **AND** her öğede `id`, `original`, `correction`, `status`, `createdAt` ve `sender` (`username`, `image`) alanları bulunur

#### Scenario: AC-typo-suggestions-011 Yazar olmayan göremez
- **GIVEN** `ali` yazarın makalesine bir öneri göndermiştir
- **WHEN** `ali` ve oturumsuz bir istemci `GET /api/articles/<slug>/suggestions` çağırır
- **THEN** `ali` 403 ile `{"errors": {"suggestion": ["forbidden"]}}` alır
- **AND** oturumsuz istemci HTTP status 401 alır

### Requirement: Öneriyi cevaplama
Sistem, makale yazarının `PUT /api/articles/:slug/suggestions/:id` isteğindeki `suggestion.status` değerini (`fixed` ya da `declined`) kaydetmeli ve 200 ile güncel öneriyi döndürmelidir (SHALL). Cevap makalenin metnini değiştirmemelidir (MUST NOT).

#### Scenario: AC-typo-suggestions-012 Düzelttim cevabı
- **GIVEN** yazarın makalesinde bekleyen bir öneri vardır
- **WHEN** yazar `{"suggestion": {"status": "fixed"}}` gönderir
- **THEN** HTTP status 200 döner
- **AND** `suggestion.status` alanı `fixed` olur
- **AND** `GET /api/articles/<slug>` cevabında `article.body` değişmemiştir

### Requirement: Öneri cevabı kontrolleri
Sistem cevap isteğinde sırasıyla 401, makale yoksa 404, yazar değilse 403, öneri bu makalede yoksa 404, `status` geçersizse 422 döndürmelidir (SHALL). Cevap kesindir: aynı değerin tekrarı 200 dönmeli ve yeni bildirim oluşturmamalı, farklı değer 422 almalıdır (MUST).

#### Scenario: AC-typo-suggestions-013 Cevap değiştirilemez
- **GIVEN** yazar bir öneriyi `declined` olarak cevaplamıştır
- **WHEN** yazar önce yeniden `declined`, sonra `fixed` gönderir
- **THEN** ilk istek HTTP status 200 döner
- **AND** ikinci istek 422 ile `{"errors": {"suggestion": ["already answered"]}}` döner
- **AND** gönderenin `GET /api/notifications` cevabında `notificationsCount` alanı `1` olur

#### Scenario: AC-typo-suggestions-014 Yazar olmayan cevaplayamaz
- **GIVEN** `ali` yazarın makalesine bir öneri göndermiştir
- **WHEN** `ali` öneriye `fixed` cevabını gönderir
- **THEN** HTTP status 403 döner
- **AND** yazarın listesinde öneri `pending` kalır

#### Scenario: AC-typo-suggestions-015 Olmayan öneri ve geçersiz değer
- **GIVEN** yazarın makalesinde bekleyen bir öneri vardır
- **WHEN** yazar `abc` id'li öneriye `fixed`, sonra bekleyen öneriye `done` gönderir
- **THEN** ilk istek 404 ile `{"errors": {"suggestion": ["not found"]}}` döner
- **AND** ikinci istek 422 ile `{"errors": {"status": ["is invalid"]}}` döner

### Requirement: Öneri bildirimleri
Sistem, yeni öneride yazara `suggestion`, cevapta gönderene `suggestion_fixed` ya da `suggestion_declined` türünde, makaleyi gösteren bir bildirim oluşturmalıdır (SHALL). Cevap bildirimleri `suggestion.original` alanını taşımalıdır (MUST). Gönderen yazarı engellediyse cevap bildirimi oluşmaz. Bu türler ayarlardan kapatılamaz.

#### Scenario: AC-typo-suggestions-016 Yazar bildirim alır
- **GIVEN** yazar bütün bildirim tercihlerini kapatmıştır
- **WHEN** `ali` yazarın makalesine öneri gönderir ve yazar `GET /api/notifications` çağırır
- **THEN** `notifications[0].type` alanı `suggestion` olur
- **AND** `notifications[0].actor.username` alanı `<ali>` olur
- **AND** `notifications[0].article` alanı `{"slug": <slug>, "title": <title>}` olur
- **AND** `unreadCount` alanı `1` olur

#### Scenario: AC-typo-suggestions-017 Gönderen cevabı öğrenir
- **GIVEN** `ali` iki öneri göndermiştir
- **WHEN** yazar ilkine `fixed`, ikincisine `declined` cevabını verir ve `ali` `GET /api/notifications` çağırır
- **THEN** `notifications` dizisindeki `type` değerleri sırasıyla `suggestion_declined` ve `suggestion_fixed` olur
- **AND** her bildirimin `actor.username` alanı yazarın username'idir
- **AND** her bildirimin `suggestion.original` alanı cevaplanan önerinin `original` değeridir

#### Scenario: AC-typo-suggestions-018 Yazarı engelleyen gönderene bildirim yok
- **GIVEN** `ali` yazarın makalesine öneri göndermiş, sonra yazarı engellemiştir
- **WHEN** yazar öneriye `fixed` cevabını verir
- **THEN** HTTP status 200 döner
- **AND** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur

### Requirement: Önerilerin silinen içerikle durumu
Sistem, gönderenin hesabı silinince önerilerini ve bildirimlerini silmelidir (SHALL). Silinen makalenin önerileri erişilemez olmalı, makale geri getirilince cevap durumlarıyla geri gelmelidir (MUST).

#### Scenario: AC-typo-suggestions-019 Gönderen hesabını siler
- **GIVEN** `ali` yazarın makalesine öneri göndermiştir
- **WHEN** `ali` hesabını siler
- **THEN** yazarın öneri listesinde `suggestionsCount` alanı `0` olur
- **AND** yazarın `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur

#### Scenario: AC-typo-suggestions-020 Silinen ve geri getirilen makale
- **GIVEN** yazarın makalesinde `declined` olarak cevaplanmış bir öneri vardır
- **WHEN** yazar makaleyi siler, öneri listesini ister, makaleyi geri getirir ve listeyi yeniden ister
- **THEN** ilk liste isteği HTTP status 404 döner
- **AND** ikinci listede öneri `declined` durumuyla bulunur

### Requirement: Makale sayfasından öneri gönderme
Web uygulaması, yazar olmayan oturumlu kullanıcıya yayımlanmış makalenin metninin altında `Yazım Hatası Bildir` butonunu göstermelidir (SHALL). Buton `Hatalı cümle` ve `Doğrusu` alanlı bir form açmalıdır. Başarılı gönderimde form kapanıp `Öneriniz yazara gönderildi` görünmelidir (MUST). Oturumsuz ziyaretçiye ve yazara buton gösterilmemelidir (MUST NOT).

#### Scenario: AC-typo-suggestions-021 Formdan gönderme
- **GIVEN** `ali` başka bir yazarın makale sayfasındadır
- **WHEN** `Yazım Hatası Bildir` butonuna basar, `textarea[name="original"]` ve `textarea[name="correction"]` alanlarını doldurup `Gönder` butonuna basar
- **THEN** `Öneriniz yazara gönderildi` metni görünür
- **AND** form görünmez
- **AND** yazarın öneri listesinde bu öneri bulunur

#### Scenario: AC-typo-suggestions-022 Butonun görünmediği durumlar
- **GIVEN** yazarın yayımlanmış bir makalesi vardır
- **WHEN** makale sayfasını önce yazar, sonra oturumsuz ziyaretçi açar
- **THEN** iki sayfada da `Yazım Hatası Bildir` butonu bulunmaz

### Requirement: Öneri formunun hataları
Web uygulaması, reddedilen gönderimde formdaki `.error-messages` listesinde Türkçe hatayı göstermeli ve yazılan metinleri korumalıdır (SHALL).

#### Scenario: AC-typo-suggestions-023 Engellenen okuyucu formdan gönderir
- **GIVEN** yazarın engellediği kullanıcı makale sayfasında öneri formunu doldurmuştur
- **WHEN** `Gönder` butonuna basar
- **THEN** `.error-messages` listesinde `Bu yazara öneri gönderemezsiniz` görünür
- **AND** iki alanda yazılan metinler durur

#### Scenario: AC-typo-suggestions-024 Boş form
- **GIVEN** kullanıcı başka bir yazarın makalesinde öneri formunu açmıştır
- **WHEN** alanları doldurmadan `Gönder` butonuna basar
- **THEN** `.error-messages` listesinde `Hatalı cümle boş bırakılamaz` görünür
- **AND** aynı listede `Doğrusu boş bırakılamaz` görünür

### Requirement: Yazarın makale sayfasında öneriler
Web uygulaması, öneri alan makalenin yazarına metnin altında `Yazım önerileri` başlıklı `.typo-suggestions` bölümünü göstermeli, başkasına göstermemelidir (SHALL). Her `.typo-suggestion` öğesi göndereni ve iki metni taşımalıdır. Bekleyen öneride `Düzelttim` ve `Gerek yok` butonları, cevaplanmışta `Cevabınız: <cevap>` görünmelidir (MUST).

#### Scenario: AC-typo-suggestions-025 Yazar cevaplar
- **GIVEN** yazar, `ali` kullanıcısından bekleyen bir öneri alan makalesinin sayfasındadır
- **WHEN** `Düzelttim` butonuna basar
- **THEN** sayfa yenilenmeden öğede `Cevabınız: Düzelttim` görünür
- **AND** öğede `Gerek yok` butonu bulunmaz
- **AND** sayfa yenilendikten sonra `Cevabınız: Düzelttim` görünür

#### Scenario: AC-typo-suggestions-026 Başkası bölümü görmez
- **GIVEN** `ali` yazarın makalesine öneri göndermiştir
- **WHEN** `ali` ve oturumsuz ziyaretçi makale sayfasını açar
- **THEN** iki sayfada da `.typo-suggestions` bölümü bulunmaz

#### Scenario: AC-typo-suggestions-027 Telefonda uzun öneri
- **GIVEN** yazarın makalesinde boşluksuz 300 karakterlik metin içeren bir öneri vardır
- **WHEN** yazar makale sayfasını 360 px genişlikte açar
- **THEN** öneri `.typo-suggestions` içinde görünür
- **AND** sayfa yatay kaymaz

#### Scenario: AC-typo-suggestions-028 Yazdırma görünümü
- **GIVEN** yazarın makalesinde bir öneri vardır ve yazar makale sayfasındadır
- **WHEN** sayfa yazdırma görünümünde gösterilir
- **THEN** `.typo-suggestions` bölümü görünmez

### Requirement: Bildirimler sayfasında öneri bildirimleri
Web uygulaması, `/notifications` sayfasında üç öneri bildirimini `/article/<slug>` linkli Türkçe öğelerle göstermelidir (SHALL): `<username>, <title> makalesi için yazım önerisi gönderdi` ve `<username>, <title> makalesindeki "<original>" öneriniz için "Düzelttim" dedi` (ya da `"Gerek yok" dedi`).

#### Scenario: AC-typo-suggestions-029 Yazarın bildirimi makaleye götürür
- **GIVEN** `ali` yazarın makalesine öneri göndermiştir
- **WHEN** yazar `/notifications` adresini açıp `.notification-item` içindeki linke tıklar
- **THEN** tıklanan linkin metni `<ali>, <title> makalesi için yazım önerisi gönderdi` olur
- **AND** adres `/article/<slug>` olur

#### Scenario: AC-typo-suggestions-030 Gönderenin bildirimleri
- **GIVEN** yazar `ali` kullanıcısının `Herkez` önerisine `Düzelttim`, `Yanlız` önerisine `Gerek yok` demiştir
- **WHEN** `ali` `/notifications` adresini açar
- **THEN** bir öğenin metni `<yazar>, <title> makalesindeki "Herkez" öneriniz için "Düzelttim" dedi` olur
- **AND** bir öğenin metni `<yazar>, <title> makalesindeki "Yanlız" öneriniz için "Gerek yok" dedi` olur
