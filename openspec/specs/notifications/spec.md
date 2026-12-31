# notifications Specification

## Purpose

Kullanıcının takip, yorum ve favori tepkilerinden API ve web uygulaması üzerinden haberdar olmasını ve okunmamış bildirim sayısını görmesini tanımlar.

## Requirements

### Requirement: Bildirim oluşturma
Sistem, takipte takip edilene, başkasının makalesine yorumda ve favoride makalenin yazarına bildirim oluşturmalıdır (SHALL). Engellenen kullanıcının eylemi engelleyene bildirim oluşturmaz. Kendi makalesindeki eylem ve kendini takip bildirim oluşturmamalıdır (MUST NOT). Yapılmış takip ya da favorinin tekrarı yeni bildirim oluşturmamalı, mevcut olanı değiştirmemelidir (MUST NOT). Her yorum ayrı bildirim oluşturmalıdır (MUST).

#### Scenario: AC-notifications-001 Takip bildirimi
- **GIVEN** yeni `ali` ve `ayse` kullanıcıları vardır
- **WHEN** `ali` `POST /api/profiles/<ayse>/follow` çağırır ve ardından `ayse` `GET /api/notifications` çağırır
- **THEN** HTTP status 200 döner
- **AND** `notificationsCount` alanı `1` olur
- **AND** `unreadCount` alanı `1` olur
- **AND** `notifications[0].id` alanı bir tam sayıdır
- **AND** `notifications[0].type` alanı `follow` olur
- **AND** `notifications[0].actor` alanı `ali` kullanıcısının `username` ve `image` değerlerini taşır
- **AND** `notifications[0].article` alanı `null` olur
- **AND** `notifications[0].createdAt` alanı ISO 8601 biçiminde bir tarih-saattir
- **AND** `notifications[0].read` alanı `false` olur

#### Scenario: AC-notifications-002 Yorum bildirimi
- **GIVEN** yazarın yayımlanmış bir makalesi vardır
- **WHEN** başka bir kullanıcı makaleye yorum yazar ve yazar `GET /api/notifications` çağırır
- **THEN** `notifications[0].type` alanı `comment` olur
- **AND** `notifications[0].actor.username` alanı yorum yazanın username'idir
- **AND** `notifications[0].article` alanı `{"slug": <slug>, "title": <title>}` olur

#### Scenario: AC-notifications-003 Favori bildirimi
- **GIVEN** yazarın yayımlanmış bir makalesi vardır
- **WHEN** başka bir kullanıcı makaleyi favoriler ve yazar `GET /api/notifications` çağırır
- **THEN** `notifications[0].type` alanı `favorite` olur
- **AND** `notifications[0].actor.username` alanı favorileyenin username'idir
- **AND** `notifications[0].article` alanı `{"slug": <slug>, "title": <title>}` olur

#### Scenario: AC-notifications-004 Kendi makalesindeki eylemler
- **GIVEN** yeni bir yazarın yayımlanmış bir makalesi vardır
- **WHEN** yazar makalesine yorum yazar, makalesini favoriler, kendini takip etme isteği gönderir ve `GET /api/notifications` çağırır
- **THEN** gövde `{"notifications": [], "notificationsCount": 0, "unreadCount": 0}` olur

#### Scenario: AC-notifications-005 Tekrarlanan takip ve favori
- **GIVEN** bir kullanıcı yazarı takip etmiş, makalesini favorilemiş ve yazar bildirimlerini okunmuş yapmıştır
- **WHEN** kullanıcı aynı takip ve favori isteklerini yeniden gönderir ve yazar `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `2` olur
- **AND** `unreadCount` alanı `0` olur

#### Scenario: AC-notifications-006 İki ayrı yorum
- **GIVEN** yeni bir yazarın yayımlanmış bir makalesi vardır
- **WHEN** aynı kullanıcı makaleye iki yorum yazar ve yazar `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `2` olur
- **AND** iki bildirimin `type` alanı `comment` olur

#### Scenario: AC-notifications-007 Bildirim yalnızca ilgili kullanıcıya oluşur
- **GIVEN** yazarın makalesine `ali` yorum yazmıştır
- **WHEN** `ayse` aynı makaleye yorum yazar ve `ali` `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `0` olur

### Requirement: Bildirimleri okuma
Sistem, geçerli token taşıyan `GET /api/notifications` isteğine 200 ile yalnızca token sahibinin bildirimlerini en yeniden eskiye `notifications` alanında, toplam sayıyı `notificationsCount`, okunmamış sayıyı `unreadCount` alanında döndürmelidir (SHALL). Okuma isteği bildirimleri okunmuş yapmamalıdır (MUST NOT).

#### Scenario: AC-notifications-008 Sıra ve okumanın etkisizliği
- **GIVEN** yeni bir kullanıcıyı sırayla `ali`, sonra `ayse` takip etmiştir
- **WHEN** kullanıcı `GET /api/notifications` isteğini iki kez gönderir
- **THEN** iki cevapta da `actor.username` değerleri sırasıyla `ayse`, `ali` olur
- **AND** ikinci cevapta `unreadCount` alanı `2` olur

### Requirement: Bildirim listesini sayfalama
Sistem, `limit` (varsayılan 20) ve `offset` (varsayılan 0) parametrelerini yalnızca `notifications` dizisine uygulamalıdır (SHALL). `notificationsCount` ve `unreadCount` bu parametrelerden bağımsız olmalıdır (MUST). Negatif ya da tam sayı olmayan parametre değeri 422 almalıdır (MUST).

#### Scenario: AC-notifications-009 limit ve offset
- **GIVEN** yeni bir kullanıcıyı sırayla `A`, `B`, `C` kullanıcıları takip etmiştir
- **WHEN** kullanıcı `GET /api/notifications?limit=1&offset=1` çağırır
- **THEN** `notifications` dizisindeki tek bildirimin `actor.username` alanı `B` olur
- **AND** `notificationsCount` alanı `3` olur
- **AND** `unreadCount` alanı `3` olur

#### Scenario: AC-notifications-010 Varsayılan limit
- **GIVEN** yeni bir yazarın makalesine 21 yorum yazılmıştır
- **WHEN** yazar `GET /api/notifications` çağırır
- **THEN** `notifications` dizisinde 20 bildirim döner
- **AND** `notificationsCount` alanı `21` olur
- **AND** `unreadCount` alanı `21` olur

#### Scenario: AC-notifications-011 Geçersiz parametre
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** istemci `GET /api/notifications?limit=-1&offset=abc` çağırır
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"limit": ["is invalid"], "offset": ["is invalid"]}}` olur

### Requirement: Bildirim listesine erişim
Sistem, token taşımayan ya da geçersiz token taşıyan `GET /api/notifications` isteğine parametre doğrulamasından önce 401 döndürmelidir (SHALL).

#### Scenario: AC-notifications-012 Oturumsuz okuma
- **GIVEN** API çalışıyor
- **WHEN** istemci `GET /api/notifications?limit=abc` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is missing"]}}` olur

#### Scenario: AC-notifications-013 Geçersiz token ile okuma
- **GIVEN** API çalışıyor
- **WHEN** istemci `GET /api/notifications` isteğini `Authorization: Token abc.def.ghi` header'ı ile gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is invalid"]}}` olur

### Requirement: Bildirimleri okunmuş yapma
Sistem, geçerli token taşıyan `POST /api/notifications/read` isteğiyle token sahibinin bütün bildirimlerini okunmuş yapmalı ve 200 ile `{"unreadCount": 0}` döndürmelidir (SHALL). Başka kullanıcının bildirimleri değişmemelidir (MUST NOT). Token yoksa ya da geçersizse 401 dönmelidir (MUST).

#### Scenario: AC-notifications-014 Hepsini okunmuş yapma
- **GIVEN** yeni bir kullanıcının 21 okunmamış bildirimi vardır
- **WHEN** kullanıcı `POST /api/notifications/read` çağırır
- **THEN** HTTP status 200 döner
- **AND** gövde `{"unreadCount": 0}` olur
- **AND** `GET /api/notifications?limit=21` cevabında her bildirimin `read` alanı `true` olur
- **AND** aynı cevapta `notificationsCount` alanı `21` olur

#### Scenario: AC-notifications-015 Okunduktan sonra gelen bildirim
- **GIVEN** kullanıcı bildirimlerini okunmuş yapmıştır
- **WHEN** yeni bir kullanıcı onu takip eder ve kullanıcı `GET /api/notifications` çağırır
- **THEN** `unreadCount` alanı `1` olur
- **AND** `notifications[0].read` alanı `false` olur

#### Scenario: AC-notifications-016 Başkasının bildirimleri değişmez
- **GIVEN** iki yeni kullanıcının birer okunmamış bildirimi vardır
- **WHEN** birinci kullanıcı `POST /api/notifications/read` çağırır
- **THEN** ikinci kullanıcının `GET /api/notifications` cevabında `unreadCount` alanı `1` olur

#### Scenario: AC-notifications-017 Oturumsuz okunmuş yapma
- **GIVEN** bir kullanıcının okunmamış bir bildirimi vardır
- **WHEN** istemci `POST /api/notifications/read` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is missing"]}}` olur
- **AND** kullanıcının `GET /api/notifications` cevabında `unreadCount` alanı `1` olur

### Requirement: Geri alınan eylemin bildirimi
Sistem, takip bırakıldığında, favori çıkarıldığında ya da yorum silindiğinde ilgili bildirimi silmeli, silinen makalenin bildirimlerini göstermemeli ve saymamalı, öteki bildirimleri korumalıdır (SHALL). Geri alınan takip ya da favori yeniden yapılırsa yeni bir okunmamış bildirim oluşmalıdır (MUST). Yorumun gizlenmesi bildirimi silmemelidir (MUST NOT).

#### Scenario: AC-notifications-018 Takibi bırakma
- **GIVEN** yeni bir kullanıcıyı `ali` ve `ayse` takip etmektedir
- **WHEN** `ali` `DELETE /api/profiles/<username>/follow` çağırır
- **THEN** kullanıcının `GET /api/notifications` cevabındaki tek bildirimin `actor.username` alanı `ayse` olur
- **AND** aynı cevapta `unreadCount` alanı `1` olur

#### Scenario: AC-notifications-019 Favoriden çıkarma
- **GIVEN** yeni bir yazarın makalesini `ali` ve `ayse` favorilemiştir
- **WHEN** `ali` `DELETE /api/articles/<slug>/favorite` çağırır
- **THEN** yazarın `GET /api/notifications` cevabındaki tek bildirimin `actor.username` alanı `ayse` olur

#### Scenario: AC-notifications-020 Yorum silme
- **GIVEN** yeni bir yazarın makalesine aynı kullanıcı `ilk` ve `ikinci` yorumlarını yazmıştır
- **WHEN** kullanıcı `ilk` yorumunu siler
- **THEN** yazarın `GET /api/notifications` cevabında `notificationsCount` alanı `1` olur
- **AND** aynı cevapta `unreadCount` alanı `1` olur

#### Scenario: AC-notifications-021 Makale silme
- **GIVEN** yeni bir yazarı bir kullanıcı takip etmekte, yazarın makalesinde aynı kullanıcının yorumu ve favorisi vardır
- **WHEN** yazar `DELETE /api/articles/<slug>` çağırır
- **THEN** HTTP status 204 döner
- **AND** yazarın `GET /api/notifications` cevabındaki tek bildirimin `type` alanı `follow` olur

#### Scenario: AC-notifications-022 Geri alınan eylemi yeniden yapma
- **GIVEN** bir kullanıcı yazarı takip etmiş, yazar bildirimi okunmuş yapmış ve kullanıcı takibi bırakmıştır
- **WHEN** kullanıcı yazarı yeniden takip eder ve yazar `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `1` olur
- **AND** `unreadCount` alanı `1` olur

#### Scenario: AC-notifications-023 Gizlenen yorumun bildirimi kalır
- **GIVEN** yeni bir yazarın makalesine başka bir kullanıcı yorum yazmıştır
- **WHEN** yazar yorumu `POST /api/articles/<slug>/comments/<id>/hide` ile gizler
- **THEN** yazarın `GET /api/notifications` cevabında `notificationsCount` alanı `1` olur

### Requirement: Navbar'da bildirim linki ve sayısı
Web uygulaması, oturumlu kullanıcının navbar'ında `/notifications` adresine giden `Bildirimler` linkini göstermeli, oturumsuz ziyaretçiye göstermemelidir (SHALL). Okunmamış bildirim varsa sayısı `.notification-count` içinde görünmeli, yoksa bu öğe bulunmamalıdır (MUST). Sayı sayfa yüklenince ve uygulama içinde sayfa değişince güncellenmelidir (MUST).

#### Scenario: AC-notifications-024 Okunmamış sayısı görünür
- **GIVEN** yeni bir kullanıcının iki okunmamış bildirimi vardır
- **WHEN** kullanıcı oturum açmış olarak `/` adresini açar
- **THEN** navbar'da `/notifications` adresine giden `Bildirimler` metinli link görünür
- **AND** `.notification-count` öğesinin metni `2` olur

#### Scenario: AC-notifications-025 Okunmamış bildirim yokken sayı yoktur
- **GIVEN** yeni bir kullanıcının hiç bildirimi yoktur
- **WHEN** kullanıcı oturum açmış olarak `/` adresini açar
- **THEN** navbar'da `Bildirimler` linki görünür
- **AND** sayfada `.notification-count` öğesi bulunmaz

#### Scenario: AC-notifications-026 Sayfa değişince sayı güncellenir
- **GIVEN** bildirimi olmayan oturumlu kullanıcı `/settings` sayfasındayken başka bir kullanıcı onu takip etmiştir
- **WHEN** navbar'daki `Ana Sayfa` linkine tıklar
- **THEN** `.notification-count` öğesinin metni sayfa yeniden yüklenmeden `1` olur

#### Scenario: AC-notifications-027 Oturumsuz navbar'da link yoktur
- **GIVEN** `localStorage`'da `jwtToken` yoktur
- **WHEN** ziyaretçi `/` adresini açar
- **THEN** navbar'da `Bildirimler` linki bulunmaz

### Requirement: Bildirimler sayfası
Web uygulaması, `/notifications` adresinde bildirimleri en yeniden eskiye `.notification-item` öğeleriyle listelemelidir (SHALL). Öğe metni takipte `<username> sizi takip etmeye başladı`, yorumda `<username>, <title> makalesine yorum yaptı`, favoride `<username>, <title> makalesini favorilerine ekledi` olmalıdır (MUST).

#### Scenario: AC-notifications-028 Bildirimlerin listelenmesi
- **GIVEN** yazarı `ali` takip etmiş, sonra makalesine yorum yazmış, sonra makalesini favorilemiştir
- **WHEN** yazar `/notifications` adresini açar
- **THEN** ilk `.notification-item` metni `<ali>, <title> makalesini favorilerine ekledi` olur
- **AND** ikinci `.notification-item` metni `<ali>, <title> makalesine yorum yaptı` olur
- **AND** üçüncü `.notification-item` metni `<ali> sizi takip etmeye başladı` olur

### Requirement: Bildirimler sayfasında okunmuş yapma
Web uygulaması, `/notifications` sayfası açılınca bütün bildirimleri okunmuş yapmalı ve navbar'daki okunmamış sayısını kaldırmalıdır (SHALL). Bu, sayfayı açan bütün adres yazımlarında geçerli olmalıdır (MUST). Cevap gelmeden sayfadan ayrılınsa da sayı güncellenmelidir (MUST). Okunmuş yapma başarısız olursa görünen sayı kalmalıdır (MUST).

#### Scenario: AC-notifications-029 Açılınca okunmuş olur
- **GIVEN** yeni bir kullanıcının 21 okunmamış bildirimi vardır
- **WHEN** kullanıcı `/notifications` adresini açar
- **THEN** sayfada `.notification-count` öğesi bulunmaz
- **AND** kullanıcının token'ı ile `GET /api/notifications` cevabında `unreadCount` alanı `0` olur

#### Scenario: AC-notifications-057 Cevap gelmeden sayfadan ayrılma
- **GIVEN** iki okunmamış bildirimi olan kullanıcı `/` sayfasındadır ve `POST /api/notifications/read` isteği birkaç saniye geciktirilmektedir
- **WHEN** `Bildirimler` linkine tıklar, cevap gelmeden `Ana Sayfa` linkine tıklar ve ardından cevap gelir
- **THEN** `.notification-count` öğesi sayfa yeniden yüklenmeden ve başka bir sayfaya geçilmeden kaybolur
- **AND** adres `/` olarak kalır

#### Scenario: AC-notifications-058 Sonu eğik çizgili adres
- **GIVEN** yeni bir kullanıcının iki okunmamış bildirimi vardır
- **WHEN** kullanıcı `/notifications/` adresini açar
- **THEN** sayfada iki `.notification-item` öğesi görünür
- **AND** kullanıcının token'ı ile `GET /api/notifications` cevabında `unreadCount` alanı `0` olur
- **AND** sayfada `.notification-count` öğesi bulunmaz

#### Scenario: AC-notifications-059 Büyük harfli adres
- **GIVEN** yeni bir kullanıcının iki okunmamış bildirimi vardır
- **WHEN** kullanıcı `/Notifications` adresini açar
- **THEN** sayfada iki `.notification-item` öğesi görünür
- **AND** kullanıcının token'ı ile `GET /api/notifications` cevabında `unreadCount` alanı `0` olur
- **AND** sayfada `.notification-count` öğesi bulunmaz

#### Scenario: AC-notifications-060 Okunmuş yapma başarısız
- **GIVEN** iki okunmamış bildirimi olan kullanıcı `/` sayfasındadır ve `POST /api/notifications/read` isteği 500 döner
- **WHEN** `Bildirimler` linkine tıklar
- **THEN** sayfada iki `.notification-item` öğesi görünür
- **AND** `.notification-count` öğesinin metni `2` olarak kalır

### Requirement: Bildirim öğesinin linki
Web uygulaması, her `.notification-item` öğesinde bir link göstermelidir (SHALL). Link takipte `/profile/<username>`, yorum ve favoride `/article/<slug>` adresine gitmelidir (MUST).

#### Scenario: AC-notifications-030 Takip bildirimi profile gider
- **GIVEN** kullanıcı bir takip bildirimi olan `/notifications` sayfasındadır
- **WHEN** `.notification-item` içindeki linke tıklar
- **THEN** adres `/profile/<takip eden>` olur

#### Scenario: AC-notifications-031 Yorum ve favori bildirimi makaleye gider
- **GIVEN** yazar bir yorum ya da favori bildirimi olan `/notifications` sayfasındadır
- **WHEN** `.notification-item` içindeki linke tıklar
- **THEN** adres `/article/<slug>` olur

### Requirement: Bildirimler sayfasında sayfalama ve boş liste
Web uygulaması, bildirimleri sayfa başına 20 olacak şekilde listelemeli ve sayı 20'den büyükse `.pagination` sunmalıdır (SHALL). Bildirim yoksa `.empty-notifications-message` görünmelidir (MUST).

#### Scenario: AC-notifications-032 Bildirimlerde ikinci sayfa
- **GIVEN** kullanıcıyı 21 kullanıcı sırayla takip etmiştir ve kullanıcı `/notifications` sayfasındadır
- **WHEN** `.pagination` içinde `2` düğmesine tıklar
- **THEN** adres `/notifications?page=2` olur
- **AND** sayfada yalnızca en eski bildirimin `.notification-item` öğesi görünür
- **AND** `2` metinli `.page-item` `active` class'ını taşır

#### Scenario: AC-notifications-033 Boş bildirim sayfası
- **GIVEN** yeni bir kullanıcının hiç bildirimi yoktur
- **WHEN** kullanıcı `/notifications` adresini açar
- **THEN** `.empty-notifications-message` görünür
- **AND** sayfada `.notification-item` öğesi bulunmaz

### Requirement: Bildirimler sayfasına erişim
Web uygulaması, `/notifications` adresini açan oturumsuz ziyaretçiyi `/login` sayfasına yönlendirmelidir (SHALL). Kayıtlı token ile oturum geri yüklenirken yönlendirme yapılmamalıdır (MUST NOT).

#### Scenario: AC-notifications-034 Oturumsuz ziyaretçi
- **GIVEN** `localStorage`'da `jwtToken` yoktur
- **WHEN** ziyaretçi `/notifications` adresini açar
- **THEN** adres `/login` olur

#### Scenario: AC-notifications-035 Sayfa yenilemede bildirimler sayfası korunur
- **GIVEN** oturumlu kullanıcı `/notifications` sayfasındadır
- **WHEN** sayfayı yeniler
- **THEN** adres `/notifications` olarak kalır

### Requirement: Bildirim listesi alınamadığında hata
Web uygulaması, bildirim listesi alınamazsa `/notifications` sayfasında `İstek tamamlanamadı` metnini göstermelidir (SHALL).

#### Scenario: AC-notifications-036 Bildirimler alınamaz
- **GIVEN** `GET /api/notifications` isteği 500 döner
- **WHEN** oturumlu kullanıcı `/notifications` adresini açar
- **THEN** sayfada `İstek tamamlanamadı` metni görünür

### Requirement: Yorumda etiketleme bildirimi
Sistem, yeni bir yorumun metninde `@<username>` ile etiketlenen kayıtlı kullanıcıya `mention` türünde bir bildirim oluşturmalıdır (SHALL). Yorumu yazanı engelleyen kullanıcıya oluşmaz. Username harf büyüklüğüne bakılmadan eşleşmelidir (MUST). `@` metnin başında ya da harf ve rakam olmayan bir karakterden sonra gelmelidir (MUST). Ardından gelen noktalama ve kesme işaretli ek eşleşmeyi engellememelidir (MUST NOT).

#### Scenario: AC-notifications-037 Etiketlenen kullanıcıya bildirim
- **GIVEN** yazarın yayımlanmış bir makalesi ve makalenin yazarı olmayan `ali` kullanıcısı vardır
- **WHEN** üçüncü bir kullanıcı `merhaba @<ali>` metinli yorum yazar ve `ali` `GET /api/notifications` çağırır
- **THEN** `notifications[0].type` alanı `mention` olur
- **AND** `notifications[0].actor.username` alanı yorum yazanın username'idir
- **AND** `notifications[0].article` alanı `{"slug": <slug>, "title": <title>}` olur
- **AND** `unreadCount` alanı `1` olur

#### Scenario: AC-notifications-038 Büyük harf, noktalama ve ek
- **GIVEN** yazarın yayımlanmış bir makalesi ile `ali` ve `ayse` kullanıcıları vardır
- **WHEN** üçüncü bir kullanıcı `Bak (@<ALI>), sonra @<ayse>'ye sor.` metinli yorum yazar; `<ALI>`, `ali` kullanıcısının username'inin büyük harfli hâlidir
- **THEN** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `1` olur
- **AND** `ayse` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `1` olur

#### Scenario: AC-notifications-039 Etiket sayılmayan metin
- **GIVEN** yazarın yayımlanmış bir makalesi ve `ali` kullanıcısı vardır
- **WHEN** üçüncü bir kullanıcı `posta@<ali> ve @boyle-biri-yok` metinli yorum yazar
- **THEN** HTTP status 201 döner
- **AND** `comment.body` alanı gönderilen metnin aynısıdır
- **AND** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur

### Requirement: Etiket bildiriminin sınırları
Bir yorum aynı kullanıcıya en çok bir bildirim, yazanına hiç etiket bildirimi üretmemelidir (MUST). `comment` türü açık makale yazarı etiketlenince yalnızca `comment` oluşmalıdır (MUST). Metin sırasıyla en çok 10 farklı kullanıcıya etiket bildirimi oluşmalıdır (SHALL). Yazan, makale yazarı ve `mention` türünü kapatan bu sayıya girmez. Öndeki eşleşmeyen etiketler sonrakileri düşürmemelidir (MUST NOT).

#### Scenario: AC-notifications-040 Aynı yorumda tekrarlanan etiket
- **GIVEN** yazarın yayımlanmış bir makalesi ve `ali` kullanıcısı vardır
- **WHEN** üçüncü bir kullanıcı `@<ali> @<ali>` metinli yorum yazar ve `ali` `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `1` olur

#### Scenario: AC-notifications-041 Kendini etiketleme
- **GIVEN** yazarın yayımlanmış bir makalesi ve `ali` kullanıcısı vardır
- **WHEN** `ali` `not: @<ali>` metinli yorum yazar ve `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `0` olur

#### Scenario: AC-notifications-042 Makale yazarını etiketleme
- **GIVEN** yeni bir yazarın yayımlanmış bir makalesi vardır
- **WHEN** başka bir kullanıcı `@<yazar>` metinli yorum yazar ve yazar `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `1` olur
- **AND** `notifications[0].type` alanı `comment` olur

#### Scenario: AC-notifications-043 On kişi sınırı
- **GIVEN** yazarın yayımlanmış bir makalesi ve 11 ayrı kullanıcı vardır
- **WHEN** başka bir kullanıcı 11 kullanıcının hepsini sırayla etiketleyen bir yorum yazar
- **THEN** HTTP status 201 döner
- **AND** ilk 10 kullanıcının her birinin `notificationsCount` değeri `1` olur
- **AND** on birinci kullanıcının `notificationsCount` değeri `0` olur

#### Scenario: AC-notifications-071 Çok sayıda eşleşmeyen etiketten sonraki etiket
- **GIVEN** yazarın yayımlanmış bir makalesi ve `ali` kullanıcısı vardır
- **WHEN** üçüncü bir kullanıcı, boşlukla ayrılmış 40 farklı eşleşmeyen etiketin (`@x1` … `@x40`, her birinin hemen ardında 97 nokta) sonunda `@<ali>` geçen bir yorum yazar
- **THEN** HTTP status 201 döner
- **AND** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `1` olur

### Requirement: Etiket bildiriminin yorum değişikliğinde durumu
Sistem, yorum düzenlenirken eklenen etiket için bildirim oluşturmamalıdır (MUST NOT). Yorum silindiğinde o yorumun etiket bildirimleri silinmelidir (SHALL).

#### Scenario: AC-notifications-044 Düzenlemede eklenen etiket
- **GIVEN** bir kullanıcı etiketsiz bir yorum yazmıştır ve `ali` kullanıcısı vardır
- **WHEN** yorum sahibi yorumu `PUT` ile `@<ali>` metnine çevirir
- **THEN** HTTP status 200 döner
- **AND** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur

#### Scenario: AC-notifications-045 Etiketli yorum silinir
- **GIVEN** bir kullanıcı `ali` kullanıcısını etiketleyen bir yorum yazmıştır
- **WHEN** yorum sahibi yorumu siler
- **THEN** HTTP status 204 döner
- **AND** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur

### Requirement: Bildirimler sayfasında etiket bildirimi
Web uygulaması, `mention` bildirimini `/notifications` sayfasında Türkçe `<username>, <title> makalesindeki bir yorumda sizden bahsetti` metinli bir `.notification-item` öğesi olarak göstermelidir (SHALL). Öğedeki link `/article/<slug>` adresine gitmelidir (MUST).

#### Scenario: AC-notifications-046 Etiket bildirimi makaleye götürür
- **GIVEN** `ali` kullanıcısı bir yorumda etiketlenmiştir
- **WHEN** `ali` `/notifications` adresini açıp `.notification-item` içindeki linke tıklar
- **THEN** tıklanan linkin metni `<username>, <title> makalesindeki bir yorumda sizden bahsetti` olur
- **AND** adres `/article/<slug>` olur

### Requirement: Yeni makale bildirimi
Sistem, bir makale ilk kez yayımlandığında yazarın o andaki her takipçisine ve makale bir serideyse o serinin takipçilerine, `actor` alanı yazarı ve `article` alanı makaleyi gösteren `article` türünde bir bildirim oluşturmalıdır (SHALL). Yazara ve ne yazarı ne seriyi takip edene oluşmamalıdır (MUST NOT). Taslak, yayımlanmadan bildirim üretmemelidir (MUST NOT).

#### Scenario: AC-notifications-061 Yayımlanan makale takipçiye bildirilir
- **GIVEN** yeni bir kullanıcı yeni bir yazarı takip etmektedir
- **WHEN** yazar `draft` alanı olmayan bir `POST /api/articles` isteği gönderir ve takipçi `GET /api/notifications` çağırır
- **THEN** `notifications[0].type` alanı `article` olur
- **AND** `notifications[0].actor.username` alanı yazarın username'idir
- **AND** `notifications[0].article` alanı `{"slug": <slug>, "title": <title>}` olur
- **AND** `notifications[0].read` alanı `false` olur
- **AND** `unreadCount` alanı `1` olur

#### Scenario: AC-notifications-062 Yalnızca takipçiler bildirim alır
- **GIVEN** yeni bir yazarı iki kullanıcı takip etmektedir ve takip etmeyen üçüncü bir yeni kullanıcı vardır
- **WHEN** yazar bir makale yayımlar
- **THEN** iki takipçinin `GET /api/notifications` cevabında `notificationsCount` alanı `1` olur
- **AND** üçüncü kullanıcının cevabında `notificationsCount` alanı `0` olur
- **AND** yazarın cevabında `article` türünde bildirim bulunmaz

#### Scenario: AC-notifications-063 Taslak yayımlanınca bildirilir
- **GIVEN** yeni bir kullanıcı yeni bir yazarı takip etmektedir ve yazar bir taslak oluşturmuştur
- **WHEN** takipçi `GET /api/notifications` çağırır, yazar `PUT /api/articles/<slug>` ile `draft` değerini `false` yapar ve takipçi yeniden çağırır
- **THEN** ilk cevapta `notificationsCount` alanı `0` olur
- **AND** ikinci cevapta `notificationsCount` alanı `1` olur
- **AND** ikinci cevapta `notifications[0].type` alanı `article` olur

### Requirement: Zamanlanmış makale bildirimi
Sistem, zamanlanmış makalenin yayın zamanı geldiğinde, başka bir istek gerekmeden `article` bildirimini takipçinin bildirim listesinde ve veri dışa aktarmasında göstermelidir (SHALL). Bildirimin `createdAt` değeri yayın zamanı olmalıdır (MUST). Yayın zamanından sonra gelen takibi bırakma ya da engelleme bu bildirimi önlememelidir (MUST NOT).

#### Scenario: AC-notifications-064 Zamanı gelen makale bildirilir
- **GIVEN** yeni bir kullanıcı yeni bir yazarı takip etmektedir ve yazar birkaç saniye sonrasına bir makale zamanlamıştır
- **WHEN** takipçi yayın zamanından önce, sonra da yayın zamanı geçince arada başka istek olmadan `GET /api/notifications` çağırır
- **THEN** ilk cevapta `notificationsCount` alanı `0` olur
- **AND** ikinci cevapta `notifications[0].type` alanı `article` olur
- **AND** ikinci cevapta `notifications[0].createdAt` alanı seçilen yayın zamanıdır

#### Scenario: AC-notifications-070 Yayın zamanından sonraki engelleme bildirimi önlemez
- **GIVEN** `ali` ve `ayse` yeni bir yazarı takip etmektedir ve yazar birkaç saniye sonrasına bir makale zamanlamıştır
- **WHEN** yayın zamanı geçince arada başka istek olmadan yazar `ali` kullanıcısını engeller, `ayse` yazarı engeller ve ikisi `GET /api/notifications` çağırır
- **THEN** `ali` kullanıcısının cevabında `notificationsCount` alanı `1` ve `notifications[0].type` alanı `article` olur
- **AND** `ayse` kullanıcısının cevabında `notificationsCount` alanı `1` ve `notifications[0].type` alanı `article` olur

#### Scenario: AC-notifications-072 Dışa aktarma zamanı gelen makalenin bildirimini taşır
- **GIVEN** yeni bir kullanıcı yeni bir yazarı takip etmektedir ve yazar birkaç saniye sonrasına bir makale zamanlamıştır
- **WHEN** yayın zamanı geçince takipçi arada başka istek olmadan `GET /api/user/export` çağırır
- **THEN** `notifications` alanında `type` değeri `article`, `actor` değeri yazarın username'i, `read` değeri `false` olan tek öğe bulunur
- **AND** bu öğenin `article` alanı `{"slug": <slug>, "title": <title>}` olur
- **AND** bu öğenin `createdAt` alanı seçilen yayın zamanıdır

### Requirement: Yeni makale bildiriminin kalıcılığı
Sistem, yayımlanmış makale güncellendiğinde yeni bildirim oluşturmamalı ve mevcut olanı okunmamış yapmamalıdır (MUST NOT). Yayımdan sonra takip edene geçmiş makaleler bildirilmemelidir (MUST NOT). Takibi bırakma `article` bildirimlerini silmemelidir (MUST NOT). Makalenin silinmesi bu bildirimleri listeden ve sayılardan çıkarmalıdır (SHALL).

#### Scenario: AC-notifications-065 Güncelleme yeniden bildirmez
- **GIVEN** takipçi, yazarın yeni makalesinin bildirimini okunmuş yapmıştır
- **WHEN** yazar `PUT /api/articles/<slug>` ile başlığı değiştirip `draft: false` gönderir ve takipçi `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `1` olur
- **AND** `unreadCount` alanı `0` olur

#### Scenario: AC-notifications-066 Sonradan takip eden bildirim almaz
- **GIVEN** yeni bir yazar bir makale yayımlamıştır
- **WHEN** yeni bir kullanıcı yazarı takip eder ve `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `0` olur

#### Scenario: AC-notifications-067 Takibi bırakınca
- **GIVEN** takipçi, yazarın bir makalesinin bildirimini almış, sonra yazarı takip etmeyi bırakmıştır
- **WHEN** yazar ikinci bir makale yayımlar ve eski takipçi `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `1` olur
- **AND** `notifications[0].article.title` alanı ilk makalenin başlığıdır

#### Scenario: AC-notifications-068 Makale silinince bildirim silinir
- **GIVEN** takipçi, yazarın yeni makalesinin bildirimini almıştır
- **WHEN** yazar `DELETE /api/articles/<slug>` çağırır ve takipçi `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `0` olur

### Requirement: Bildirimler sayfasında yeni makale bildirimi
Web uygulaması, `article` bildirimini `/notifications` sayfasında `<username>, <title> makalesini yayımladı` metinli bir `.notification-item` öğesi olarak göstermelidir (SHALL). Öğedeki link `/article/<slug>` adresine gitmelidir (MUST).

#### Scenario: AC-notifications-069 Yeni makale bildirimi makaleye götürür
- **GIVEN** takipçinin, yazarın yeni makalesi için bir bildirimi vardır
- **WHEN** takipçi `/notifications` adresini açıp `.notification-item` içindeki linke tıklar
- **THEN** tıklanan linkin metni `<username>, <title> makalesini yayımladı` olur
- **AND** adres `/article/<slug>` olur

### Requirement: Haftalık hedef bildirimi
Sistem, yeni bir okuma bu haftaki okuma sayısını haftalık hedefin altından hedefe çıkardığında okuyucuya `goal` türünde, `actor` alanı okuyucunun kendisi ve `article` alanı `null` olan bir bildirim oluşturmalıdır (SHALL). Sayı, hedefte gösterilen sayıdır. Hedefi olmayana ve yalnızca hedef koyarak ya da düşürerek ulaşılan durumda bildirim oluşmamalıdır (MUST NOT).

#### Scenario: AC-notifications-073 Hedefe ulaştıran okuma bildirilir
- **GIVEN** haftalık hedefi `2` olan yeni bir kullanıcı ve başka bir yazarın iki yazısı vardır
- **WHEN** kullanıcı birinci yazı için `POST /api/articles/<slug>/reads` çağırıp `GET /api/notifications` ister, sonra ikinci yazı için aynısını yapar
- **THEN** ilk cevapta `notificationsCount` alanı `0` olur
- **AND** ikinci cevapta `notificationsCount` ve `unreadCount` alanları `1` olur
- **AND** `notifications[0].type` alanı `goal` olur
- **AND** `notifications[0].actor.username` alanı kullanıcının kendi username'idir
- **AND** `notifications[0].article` alanı `null` olur

#### Scenario: AC-notifications-074 Aynı yazıyı yeniden okumak hedefe saydırmaz
- **GIVEN** haftalık hedefi `2` olan yeni bir kullanıcı vardır
- **WHEN** kullanıcı aynı yazı için iki kez `POST /api/articles/<slug>/reads` çağırır
- **THEN** `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur

#### Scenario: AC-notifications-075 Zaten aşılmış hedefi koymak bildirim getirmez
- **GIVEN** hedefi olmayan yeni bir kullanıcı bu hafta iki yazı okumuştur
- **WHEN** haftalık hedefini `2` yapar ve üçüncü bir yazıyı okur
- **THEN** `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur

#### Scenario: AC-notifications-076 Hedefi olmayan kullanıcı
- **GIVEN** haftalık hedefi olmayan yeni bir kullanıcı vardır
- **WHEN** başka bir yazarın yazısını okur
- **THEN** `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur

#### Scenario: AC-notifications-077 Okuma kaydı kapalıyken
- **GIVEN** haftalık hedefi `1` olan yeni bir kullanıcı okuma geçmişini kapatmıştır
- **WHEN** başka bir yazarın yazısını okur
- **THEN** `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur

### Requirement: Haftada en çok bir hedef bildirimi
Sistem, bir kullanıcıya aynı hafta içinde en çok bir `goal` bildirimi oluşturmalıdır (SHALL). Hedefin değiştirilmesi ya da kaldırılıp yeniden konması bu sınırı sıfırlamamalıdır (MUST NOT). Oluşan bildirim, hedef sonradan değişse ya da kaldırılsa da kalmalıdır (MUST). Yeni haftada hedefe yeniden ulaşılınca yeni bildirim oluşmalıdır (SHALL).

#### Scenario: AC-notifications-078 Hedefi yükseltince ikinci bildirim gelmez
- **GIVEN** haftalık hedefi `1` olan yeni bir kullanıcı bir yazı okuyup `goal` bildirimini almıştır
- **WHEN** hedefini `2` yapar ve ikinci bir yazıyı okur
- **THEN** `GET /api/notifications` cevabında `notificationsCount` alanı `1` olur

#### Scenario: AC-notifications-079 Hedefi kaldırıp yeniden koyunca ikinci bildirim gelmez
- **GIVEN** haftalık hedefi `1` olan yeni bir kullanıcı bir yazı okuyup `goal` bildirimini almıştır
- **WHEN** hedefini kaldırır, yeniden `2` olarak koyar ve ikinci bir yazıyı okur
- **THEN** `GET /api/notifications` cevabında `notificationsCount` alanı `1` olur

### Requirement: Hedef bildiriminin kapatılması
Sistem, `goal` türünü kapatmış kullanıcıya hedef bildirimi oluşturmamalıdır (MUST NOT). Tür yeniden açılınca, kapalıyken ulaşılan hedef bildirilmemelidir (MUST NOT).

#### Scenario: AC-notifications-080 Kapalıyken ulaşılan hedef bildirilmez
- **GIVEN** haftalık hedefi `1` olan yeni bir kullanıcı `notificationPreferences.goal` değerini `false` yapmış ve bir yazı okumuştur
- **WHEN** türü yeniden açar ve ikinci bir yazıyı okur
- **THEN** `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur

### Requirement: Bildirimler sayfasında hedef bildirimi
Web uygulaması, `goal` bildirimini `/notifications` sayfasında username göstermeden `Haftalık okuma hedefinize ulaştınız` metinli bir `.notification-item` öğesi olarak göstermelidir (SHALL). Öğedeki link `/reading-summary` adresine gitmelidir (MUST).

#### Scenario: AC-notifications-081 Hedef bildirimi okuma özetine götürür
- **GIVEN** kullanıcının bir `goal` bildirimi vardır
- **WHEN** `/notifications` adresini açıp `.notification-item` içindeki linke tıklar
- **THEN** tıklanan linkin metni `Haftalık okuma hedefinize ulaştınız` olur
- **AND** adres `/reading-summary` olur
