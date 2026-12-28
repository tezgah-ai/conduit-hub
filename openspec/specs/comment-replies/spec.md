# comment-replies Specification

## Purpose

Kullanıcının bir yoruma API ve web uygulaması üzerinden cevap yazmasını, cevapların nasıl gösterildiğini ve yorum sahibinin cevaptan nasıl haberdar olduğunu tanımlar.

## Requirements

### Requirement: Yoruma cevap ekleme
Sistem, geçerli token taşıyan `POST /api/articles/:slug/comments/:id/replies` isteğindeki `comment.body` ile o yoruma cevap oluşturmalı ve 201 ile Comment döndürmelidir (SHALL). Cevabın `parentId` alanı cevaplanan yorumun `id` değeri olmalıdır (MUST).

#### Scenario: AC-comment-replies-001 Yoruma cevap yazma
- **GIVEN** bir makalede `ali` kullanıcısının yorumu vardır ve `veli` giriş yapmıştır
- **WHEN** `veli` bu yorum için `{"comment": {"body": "Katılıyorum"}}` gövdesiyle cevap gönderir
- **THEN** HTTP status 201 döner
- **AND** `comment.body` alanı `Katılıyorum` olur
- **AND** `comment.parentId` alanı cevaplanan yorumun `id` değeri olur
- **AND** `comment.author.username` alanı `<veli>` olur
- **AND** `GET /api/articles/:slug/comments` cevabında bu cevap aynı `parentId` değeriyle bulunur

### Requirement: Cevap ekleme kontrolleri
Sistem, cevap isteğinde sırasıyla token yoksa ya da geçersizse 401, makale yoksa ya da taslaksa 404, makale yorumlara kapalıysa ya da makalenin yazarı isteği yapanı engellediyse 403, o makalede isteği yapanın görebildiği bu `id` ile yorum yoksa 404, yorum zaten bir cevapsa 422, `body` hatalıysa 422 döndürmeli ve yorum oluşturmamalıdır (SHALL). `body` kuralları yorum eklemeyle aynı olmalıdır (MUST).

#### Scenario: AC-comment-replies-002 Oturumsuz cevap
- **GIVEN** bir makalede bir yorum vardır
- **WHEN** istemci `Authorization` header'ı olmadan cevap gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is missing"]}}` olur

#### Scenario: AC-comment-replies-003 Olmayan ya da başka makaledeki yorum
- **GIVEN** A ve B makaleleri ve A makalesinde bir yorum vardır
- **WHEN** kullanıcı B makalesi üzerinden bu yorumun `id` değeriyle ve A makalesi üzerinden `abc` ile cevap gönderir
- **THEN** iki istek de HTTP status 404 döner
- **AND** iki cevabın gövdesi `{"errors": {"comment": ["not found"]}}` olur

#### Scenario: AC-comment-replies-004 Cevaba cevap yazılamaz
- **GIVEN** bir yorumun bir cevabı vardır
- **WHEN** kullanıcı o cevabın `id` değeriyle cevap gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"comment": ["is a reply"]}}` olur

#### Scenario: AC-comment-replies-005 Boş cevap
- **GIVEN** bir makalede bir yorum vardır
- **WHEN** kullanıcı `{"comment": {"body": ""}}` gövdesiyle cevap gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"body": ["can't be blank"]}}` olur
- **AND** yorum listesinde yalnızca ilk yorum bulunur

#### Scenario: AC-comment-replies-006 Kapalı makalede cevap
- **GIVEN** yorumu olan bir makale sonradan yorumlara kapatılmıştır
- **WHEN** kullanıcı bu yoruma cevap gönderir
- **THEN** HTTP status 403 döner
- **AND** gövde `{"errors": {"comments": ["closed"]}}` olur

#### Scenario: AC-comment-replies-007 Görülemeyen gizli yoruma cevap
- **GIVEN** makale yazarı bir yorumu gizlemiştir
- **WHEN** ne makalenin yazarı ne de yorumun sahibi olan bir kullanıcı bu yoruma cevap gönderir
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"comment": ["not found"]}}` olur

### Requirement: Comment cevabında parentId alanı
Sistem, bütün Comment cevaplarında `parentId` alanını döndürmelidir (SHALL). Alan cevapta üst yorumun `id` değeri, doğrudan makaleye yazılan yorumda `null` olmalıdır (MUST).

#### Scenario: AC-comment-replies-008 Makaleye yazılan yorumun parentId değeri
- **GIVEN** bir makale vardır ve kullanıcı giriş yapmıştır
- **WHEN** kullanıcı `POST /api/articles/:slug/comments` ile yorum ekler
- **THEN** `comment.parentId` alanı `null` olur

### Requirement: Üst yorum kaldırılınca cevaplar
Bir yorum silindiğinde sistem cevaplarını silmemeli (MUST NOT), `parentId` değerlerini `null` yapmalıdır (SHALL). Bir yorumun gizlenmesi cevaplarının görünürlüğünü değiştirmemelidir (MUST NOT).

#### Scenario: AC-comment-replies-009 Cevabı olan yorumu silme
- **GIVEN** `ali` kullanıcısının yorumuna `veli` cevap yazmıştır
- **WHEN** `ali` kendi yorumunu siler
- **THEN** HTTP status 204 döner
- **AND** yorum listesinde `veli` kullanıcısının cevabı aynı `body` değeriyle bulunur
- **AND** bu cevabın `parentId` alanı `null` olur

#### Scenario: AC-comment-replies-010 Yorum sahibinin hesabı silinince cevap kalır
- **GIVEN** `ali` kullanıcısının üçüncü bir yazarın makalesindeki yorumuna `veli` cevap yazmıştır
- **WHEN** `ali` hesabını siler
- **THEN** yorum listesinde `veli` kullanıcısının cevabı bulunur
- **AND** bu cevabın `parentId` alanı `null` olur

#### Scenario: AC-comment-replies-011 Gizlenen yorumun cevabı görünür kalır
- **GIVEN** cevabı olan bir yorumu makale yazarı gizlemiştir
- **WHEN** istemci oturumsuz `GET /api/articles/:slug/comments` çağırır
- **THEN** `comments` dizisinde cevap bulunur
- **AND** `comments` dizisinde gizli yorum bulunmaz

### Requirement: Cevap bildirimi
Sistem, başkasının yorumuna cevap yazıldığında yorumun sahibine `reply` türünde bildirim oluşturmalıdır (SHALL). Engel ve bildirim tercihi kuralları istisnadır. Yorum sahibi makalenin yazarıysa ve `comment` açıksa yalnızca `comment` oluşmalıdır (MUST). Aynı cevap için `mention` ancak öteki geçerli türler kapalıysa oluşabilir (MUST). Yorum sahibi 10 etiket sınırına sayılmamalıdır (MUST NOT). Cevap silinince bildirimi de silinmelidir (MUST).

#### Scenario: AC-comment-replies-012 Yorum sahibine cevap bildirimi
- **GIVEN** üçüncü bir yazarın makalesinde yeni `ali` kullanıcısının yorumu vardır
- **WHEN** `veli` bu yoruma cevap yazar ve `ali` `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `1` olur
- **AND** `notifications[0].type` alanı `reply` olur
- **AND** `notifications[0].actor.username` alanı `<veli>` olur
- **AND** `notifications[0].article` alanı `{"slug": <slug>, "title": <title>}` olur

#### Scenario: AC-comment-replies-013 Cevapta yorum sahibi etiketlenir
- **GIVEN** üçüncü bir yazarın makalesinde yeni `ali` kullanıcısının yorumu vardır
- **WHEN** `veli` bu yoruma `@<ali> haklısın` metinli cevap yazar
- **THEN** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `1` olur
- **AND** bu bildirimin `type` alanı `reply` olur

#### Scenario: AC-comment-replies-014 Makale yazarının yorumuna ve kendi yorumuna cevap
- **GIVEN** yeni bir yazar kendi makalesine yorum yazmıştır ve yeni `veli` kullanıcısı da aynı makaleye yorum yazmıştır
- **WHEN** `veli` yazarın yorumuna ve kendi yorumuna birer cevap yazar
- **THEN** yazarın `GET /api/notifications` cevabında `reply` türünde bildirim bulunmaz
- **AND** yazarın `notificationsCount` değeri `3` olur ve üçünün `type` alanı `comment` olur
- **AND** `veli` kullanıcısının `notificationsCount` değeri `0` olur

#### Scenario: AC-comment-replies-015 Cevap silinince bildirim silinir
- **GIVEN** `veli`, yeni `ali` kullanıcısının yorumuna cevap yazmıştır
- **WHEN** `veli` cevabını siler
- **THEN** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur

### Requirement: Makale sayfasında cevapları gösterme
Web uygulaması, cevabı `.card.comment-reply` kartında, görünen üst yorumunun altında girintili ve aynı yorumun cevaplarını eskiden yeniye göstermelidir (SHALL). Üst yorumu silinmiş ya da ziyaretçiye görünmeyen cevap, üst düzey yorum gibi gösterilmelidir (MUST).

#### Scenario: AC-comment-replies-016 Ziyaretçi cevapları üst yorumun altında görür
- **GIVEN** bir makaleye sırayla `ilk` ve `ikinci` yorumları yazılmış, sonra `ilk` yorumuna `cevap1` ve `cevap2` cevapları yazılmıştır
- **WHEN** oturumsuz ziyaretçi makale sayfasını açar
- **THEN** yorum kartlarının metinleri sırasıyla `ikinci`, `ilk`, `cevap1`, `cevap2` olur
- **AND** `cevap1` ve `cevap2` kartları `.comment-reply` class'ını taşır
- **AND** `cevap1` kartının sol kenarı `ilk` kartının sol kenarından sağdadır

#### Scenario: AC-comment-replies-017 Üst yorumu gizli cevap
- **GIVEN** cevabı olan bir yorum makale yazarı tarafından gizlenmiştir
- **WHEN** oturumsuz ziyaretçi makale sayfasını açar
- **THEN** cevabın metni görünür
- **AND** cevabın kartı `.comment-reply` class'ını taşımaz

### Requirement: Makale sayfasından cevap yazma
Web uygulaması, oturumlu kullanıcıya her üst düzey yorumda `Cevapla` düğmesi sunmalıdır (SHALL). Düğme `.reply-form` içinde `Cevap yazın...` alanı, `Cevabı Gönder` ve `Vazgeç` düğmeleri açmalı; gönderilen cevap sayfa yenilenmeden görünmeli ve form kapanmalıdır (MUST). API reddederse hata `.error-messages` listesinde gösterilmeli ve metin korunmalıdır (MUST).

#### Scenario: AC-comment-replies-018 Sayfadan cevap yazma
- **GIVEN** oturumlu kullanıcı bir yorumu olan makale sayfasındadır
- **WHEN** `Cevapla` düğmesine basar, `textarea[placeholder="Cevap yazın..."]` alanına `bence de` yazıp `Cevabı Gönder` düğmesine basar
- **THEN** `.comment-reply` kartı sayfa yenilenmeden `bence de` metnini gösterir
- **AND** sayfada `.reply-form` öğesi kalmaz
- **AND** `GET /api/articles/:slug/comments` cevabında `bence de` yorumunun `parentId` değeri ilk yorumun `id` değeridir

#### Scenario: AC-comment-replies-019 Boş cevap ve vazgeçme
- **GIVEN** oturumlu kullanıcı bir yorumda `Cevapla` düğmesine basmıştır
- **WHEN** alanı boş bırakıp `Cevabı Gönder` düğmesine, ardından `Vazgeç` düğmesine basar
- **THEN** ilk basıştan sonra `.error-messages` listesinde `Metin boş bırakılamaz` görünür
- **AND** `Vazgeç` sonrasında sayfada `.reply-form` öğesi bulunmaz
- **AND** sayfada `.comment-reply` kartı bulunmaz

#### Scenario: AC-comment-replies-020 Cevapla düğmesinin görünmediği durumlar
- **GIVEN** cevabı olan bir yorum vardır
- **WHEN** oturumsuz ziyaretçi makale sayfasını açar, oturumlu kullanıcı da aynı sayfayı açar
- **THEN** ziyaretçinin sayfasında `Cevapla` düğmesi bulunmaz
- **AND** oturumlu kullanıcının sayfasında `.comment-reply` kartında `Cevapla` düğmesi bulunmaz

#### Scenario: AC-comment-replies-021 Kapalı makalede Cevapla düğmesi yoktur
- **GIVEN** yorumu olan bir makale yorumlara kapatılmıştır
- **WHEN** oturumlu kullanıcı makale sayfasını açar
- **THEN** sayfada `Cevapla` düğmesi bulunmaz

#### Scenario: AC-comment-replies-022 Üst yorum sayfadan silinir
- **GIVEN** yorum sahibi, yorumunda bir cevap olan makale sayfasındadır
- **WHEN** kendi yorumunun `.ion-trash-a` simgesine tıklar
- **THEN** yorum sayfa yenilenmeden listeden kalkar
- **AND** cevabın metni görünmeye devam eder
- **AND** cevabın kartı `.comment-reply` class'ını taşımaz

### Requirement: Bildirimler sayfasında cevap bildirimi
Web uygulaması, `reply` bildirimini `/notifications` sayfasında `<username>, <title> makalesinde yorumunuza cevap verdi` metinli bir `.notification-item` öğesi olarak göstermelidir (SHALL). Öğedeki link `/article/<slug>` adresine gitmelidir (MUST).

#### Scenario: AC-comment-replies-023 Cevap bildirimi makaleye götürür
- **GIVEN** `ali` kullanıcısının yorumuna cevap yazılmıştır
- **WHEN** `ali` `/notifications` adresini açıp `.notification-item` içindeki linke tıklar
- **THEN** tıklanan linkin metni `<username>, <title> makalesinde yorumunuza cevap verdi` olur
- **AND** adres `/article/<slug>` olur

### Requirement: Engellenen kullanıcının cevapları
Sistem, makale yazarının engellediği kullanıcının o makaledeki cevap isteğine 403 ve `{"errors": {"comments": ["blocked"]}}` döndürmeli, cevap oluşturmamalıdır (SHALL). Yorum sahibinin engellediği kullanıcının cevabı ona bildirim üretmemelidir (MUST NOT). Web uygulaması reddedilen cevapta `Bu makaleye yorum yapamazsınız` göstermeli ve metni korumalıdır (MUST).

#### Scenario: AC-comment-replies-024 Makale yazarının engellediği kullanıcı cevap yazamaz
- **GIVEN** yeni `ali` kullanıcısının makalesinde kendi yorumu vardır ve `ali`, `veli` kullanıcısını engellemiştir
- **WHEN** `veli` bu yoruma önce `x`, sonra boş `body` ile cevap gönderir
- **THEN** iki istek de HTTP status 403 döner
- **AND** iki cevabın gövdesi `{"errors": {"comments": ["blocked"]}}` olur
- **AND** yorum listesinde yalnızca `ali` kullanıcısının yorumu bulunur
- **AND** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur

#### Scenario: AC-comment-replies-025 Yorum sahibinin engellediği kullanıcının cevabı bildirilmez
- **GIVEN** üçüncü bir yazarın makalesinde yeni `ali` kullanıcısının yorumu vardır ve `ali`, `veli` kullanıcısını engellemiştir
- **WHEN** `veli` bu yoruma `@<ali> haklısın` metinli cevap gönderir
- **THEN** HTTP status 201 döner
- **AND** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur

#### Scenario: AC-comment-replies-026 Sayfadan cevap reddedilir
- **GIVEN** makale yazarının engellediği kullanıcı, yorumu olan makale sayfasındadır
- **WHEN** `Cevapla` düğmesine basar, cevap alanına `merhaba` yazıp `Cevabı Gönder` düğmesine basar
- **THEN** `.error-messages` listesinde `Bu makaleye yorum yapamazsınız` görünür
- **AND** cevap alanında `merhaba` metni durur
- **AND** sayfada `.comment-reply` kartı bulunmaz

### Requirement: Koyu temada cevaplar
Koyu temada web uygulaması, cevap kartını ve cevap alanını koyu zeminde göstermeli (SHALL); cevap metninin, alana yazılan metnin ve cevap düğmeleri metinlerinin görünen zemine WCAG kontrast oranı en az 4.5 olmalıdır (MUST).

#### Scenario: AC-comment-replies-027 Koyu temada cevap ve cevap formu okunur
- **GIVEN** koyu tema seçilidir ve oturumlu kullanıcı, cevabı olan bir yorumun bulunduğu makale sayfasındadır
- **WHEN** `Cevapla` düğmesine basar ve cevap alanına `merhaba` yazar
- **THEN** `.comment-reply` kartı, kartın `.card-footer` alanı ve cevap alanı için görünen zeminin WCAG göreli parlaklığı `0.2` değerinden küçük olur
- **AND** cevap metninin ve cevap alanındaki metnin görünen zemine kontrast oranı en az `4.5` olur
- **AND** `Cevapla`, `Cevabı Gönder` ve `Vazgeç` düğme metinlerinin görünen zemine kontrast oranı en az `4.5` olur
