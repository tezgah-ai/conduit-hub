# author-questions Specification

## Purpose

Okurun bir yazara profilinden kısa bir soru sormasını, yazarın cevaplayıp yayımlamasını ya da silmesini ve soru almayı kapatabilmesini tanımlar.

## Requirements

### Requirement: Yazara soru gönderme
Sistem, geçerli token'lı `POST /api/questions` isteğindeki `question.author` yazarına `question.body` metnini kenar boşlukları atılmış olarak kaydetmeli ve 201 ile `question` (`id`, `body`, `createdAt`) döndürmelidir (SHALL). Cevaplanmamış soru yalnızca yazarın `GET /api/questions/pending` cevabında (`questions`, `questionsCount`, en yeni önce) bulunmalıdır (MUST).

#### Scenario: AC-author-questions-001 Soru gönderilir
- **GIVEN** yeni `ali` ve `veli` kullanıcıları vardır
- **WHEN** `veli` `POST /api/questions` isteğini `{"question": {"author": "<ali>", "body": "  Hangi editörü kullanıyorsunuz?  "}}` gövdesiyle gönderir
- **THEN** HTTP status 201 döner
- **AND** `question.body` alanı `Hangi editörü kullanıyorsunuz?` olur
- **AND** `question.id` alanı bir tam sayıdır
- **AND** `question.createdAt` alanı ISO 8601 biçiminde bir tarih-saattir

#### Scenario: AC-author-questions-002 Bekleyen soru yalnızca yazara görünür
- **GIVEN** `veli`, `ali` kullanıcısına soru göndermiştir ve `ayse` giriş yapmıştır
- **WHEN** `ali` ile `ayse` `GET /api/questions/pending`, oturumsuz istemci `GET /api/questions?author=<ali>` çağırır
- **THEN** `ali` cevabında `questions[0].body` sorunun metni, `questions[0].asker.username` `veli` kullanıcısının username'i olur
- **AND** `ayse` cevabında `questionsCount` `0` olur
- **AND** herkese açık cevapta `questions` `[]` olur

### Requirement: Soru metninin ve alıcının doğrulanması
Sistem, `body` eksik ya da boşsa `can't be blank`, string değilse `is invalid`, kırpılınca 280 karakteri aşıyorsa `is too long (maximum is 280 characters)` hatasını `errors.body` içinde 422 ile döndürmelidir (SHALL). `author` için de ilk iki kural geçerlidir. Olmayan yazar 404, kendine soru 422 almalıdır (MUST). Reddedilen istek soru oluşturmamalıdır (MUST NOT).

#### Scenario: AC-author-questions-003 Geçersiz soru metni
- **GIVEN** yeni `ali` ve `veli` kullanıcıları vardır
- **WHEN** `veli` `ali` için sırayla `body` alanı olmayan, `body` değeri `"   "`, `5` ve 281 karakterlik metin olan sorular, sonra 280 karakterlik bir soru gönderir
- **THEN** ilk iki istek 422 ile `{"errors": {"body": ["can't be blank"]}}` döner
- **AND** üçüncü istek 422 ile `{"errors": {"body": ["is invalid"]}}` döner
- **AND** dördüncü istek 422 ile `{"errors": {"body": ["is too long (maximum is 280 characters)"]}}` döner
- **AND** beşinci istek HTTP status 201 döner
- **AND** `ali` kullanıcısının bekleyen sorularında `questionsCount` `1` olur

#### Scenario: AC-author-questions-004 Olmayan yazar ve kendine soru
- **GIVEN** `veli` giriş yapmıştır
- **WHEN** `veli` `author` değeri `nobody-<benzersiz>` olan, sonra kendi username'i olan birer soru gönderir
- **THEN** ilk istek 404 ile `{"errors": {"profile": ["not found"]}}` döner
- **AND** ikinci istek 422 ile `{"errors": {"question": ["cannot ask yourself"]}}` döner

### Requirement: Bekleyen soru sınırı
Sistem, soranın aynı yazarda cevaplanmamış bir sorusu varsa yeni soruyu 422 ve `{"errors": {"question": ["already pending"]}}` ile reddetmelidir (SHALL). Soru cevaplanınca ya da silinince yeni soru kabul edilmelidir (MUST).

#### Scenario: AC-author-questions-005 Cevap beklerken ikinci soru
- **GIVEN** `veli`, `ali` kullanıcısına soru göndermiştir
- **WHEN** `veli` aynı gövdeyle yeniden gönderir, `ali` ilk soruyu cevaplar ve `veli` yeni bir soru gönderir
- **THEN** ikinci gönderim 422 ile `{"errors": {"question": ["already pending"]}}` döner
- **AND** cevaptan sonraki gönderim HTTP status 201 döner

### Requirement: Soruyu cevaplama
Sistem, yazarın `PUT /api/questions/:id` isteğindeki `question.answer` metnini kırpılmış olarak kaydetmeli ve 200 dönmelidir (SHALL). Cevaplanan soru oturum istemeyen `GET /api/questions?author=` cevabında (`id`, `asker`, `body`, `answer`, `createdAt`, `answeredAt`), en son cevaplanan önce, `limit` (varsayılan 20) ve `offset` ile listelenmeli, `questionsCount` toplamı vermelidir (MUST). Kullanıcı yoksa 404 dönmelidir (MUST).

#### Scenario: AC-author-questions-006 Cevap herkese görünür
- **GIVEN** `veli`, `ali` kullanıcısına soru göndermiştir
- **WHEN** `ali` `answer` değeri `"  Vim.  "` olan `PUT` isteği gönderir ve oturumsuz istemci `GET /api/questions?author=<ali>` çağırır
- **THEN** `PUT` isteği HTTP status 200 döner
- **AND** `questions[0].body` sorunun metni, `questions[0].answer` `Vim.` olur
- **AND** `questions[0].asker.username` `veli` kullanıcısının username'i olur
- **AND** `ali` kullanıcısının bekleyen sorularında `questionsCount` `0` olur

#### Scenario: AC-author-questions-007 Liste sırası ve sayfalama
- **GIVEN** `ali` iki ayrı kullanıcının sorularını sırayla cevaplamıştır
- **WHEN** istemci `GET /api/questions?author=<ali>&limit=1` çağırır
- **THEN** `questions` dizisinde yalnızca son cevaplanan soru bulunur
- **AND** `questionsCount` `2` olur

#### Scenario: AC-author-questions-008 Olmayan kullanıcının soruları
- **GIVEN** API çalışıyor
- **WHEN** istemci `GET /api/questions?author=nobody-<benzersiz>` çağırır
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"profile": ["not found"]}}` olur

### Requirement: Cevabın doğrulanması
Sistem, `answer` boş ya da boşluktan ibaretse `can't be blank`, string değilse `is invalid`, kırpılınca 1000 karakteri aşıyorsa `is too long (maximum is 1000 characters)` hatasını `errors.answer` içinde 422 ile döndürmelidir (SHALL). Cevaplanmış soruya ikinci cevap 422 `{"errors": {"question": ["already answered"]}}` almalı, ilk cevap değişmemelidir (MUST).

#### Scenario: AC-author-questions-009 Geçersiz cevap
- **GIVEN** `ali` kullanıcısının bekleyen bir sorusu vardır
- **WHEN** `ali` `answer` değeri sırasıyla `"   "`, `5`, 1001 karakterlik ve 1000 karakterlik metin olan `PUT` istekleri gönderir
- **THEN** ilk üç istek HTTP status 422 döner
- **AND** `errors.answer` sırasıyla `["can't be blank"]`, `["is invalid"]`, `["is too long (maximum is 1000 characters)"]` olur
- **AND** dördüncü istek HTTP status 200 döner

#### Scenario: AC-author-questions-010 İkinci cevap
- **GIVEN** `ali` bir soruyu `ilk` metniyle cevaplamıştır
- **WHEN** `ali` aynı soruya `ikinci` metinli `PUT` gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"question": ["already answered"]}}` olur
- **AND** herkese açık listede `questions[0].answer` `ilk` olur

### Requirement: Soruyu silme
Sistem, yazarın `DELETE /api/questions/:id` isteğiyle cevaplanmış ya da cevaplanmamış soruyu bildirimleriyle birlikte silip 204 döndürmelidir (SHALL).

#### Scenario: AC-author-questions-011 Cevaplamadan silme
- **GIVEN** `veli`, `ali` kullanıcısına soru göndermiştir
- **WHEN** `ali` soruyu `DELETE /api/questions/:id` ile iki kez siler
- **THEN** ilk istek HTTP status 204 döner
- **AND** ikinci istek 404 ile `{"errors": {"question": ["not found"]}}` döner
- **AND** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` `0` olur
- **AND** `veli` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` `0` olur

#### Scenario: AC-author-questions-012 Cevaplanmış soruyu silme
- **GIVEN** `ali`, `veli` kullanıcısının sorusunu cevaplamıştır
- **WHEN** `ali` soruyu siler
- **THEN** HTTP status 204 döner
- **AND** `GET /api/questions?author=<ali>` cevabında `questions` `[]` olur
- **AND** `veli` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` `0` olur

### Requirement: Soru isteklerinde yetki
Sistem, `POST /api/questions`, `GET /api/questions/pending`, `PUT` ve `DELETE /api/questions/:id` isteklerinde token yoksa ya da geçersizse 401 döndürmelidir (SHALL). Sorunun yazarı olmayanın `PUT` ve `DELETE` isteği, soru yokmuş gibi 404 `{"errors": {"question": ["not found"]}}` almalıdır (MUST).

#### Scenario: AC-author-questions-013 Oturumsuz istekler
- **GIVEN** `ali` kullanıcısının bekleyen bir sorusu vardır
- **WHEN** istemci `Authorization` header'ı olmadan `POST /api/questions`, `GET /api/questions/pending` ve bu soruya `PUT` ile `DELETE` gönderir
- **THEN** dört istek de HTTP status 401 döner
- **AND** dört gövde de `{"errors": {"token": ["is missing"]}}` olur

#### Scenario: AC-author-questions-014 Başkası cevaplayamaz ve silemez
- **GIVEN** `veli`, `ali` kullanıcısına soru göndermiştir ve `ayse` giriş yapmıştır
- **WHEN** `veli` ile `ayse` bu soruya birer `PUT` ve `DELETE` gönderir
- **THEN** dört istek de 404 ile `{"errors": {"question": ["not found"]}}` döner
- **AND** `ali` kullanıcısının bekleyen sorularında `questionsCount` `1` olur

### Requirement: Soru almayı kapatma
Sistem her hesap için `acceptsQuestions` değerini (varsayılan `true`) User ve Profile cevaplarında vermeli, `PUT /api/user` ile değiştirmeli, boolean olmayan değeri 422 `errors.acceptsQuestions` `is invalid` ile reddetmelidir (SHALL). Kapalıyken yeni soru 403 `{"errors": {"question": ["not accepted"]}}` almalıdır (MUST). Eski sorular ve cevaplar durmalıdır (MUST).

#### Scenario: AC-author-questions-015 Kapalıyken soru sorulamaz
- **GIVEN** yeni `ali` kullanıcısının `user.acceptsQuestions` değeri `true` olup `veli` kullanıcısından bekleyen bir sorusu vardır
- **WHEN** `ali` `{"user": {"acceptsQuestions": false}}` ile `PUT /api/user` çağırır, `ayse` soru gönderir ve `ali` bekleyen soruyu cevaplar
- **THEN** `GET /api/profiles/<ali>` cevabında `profile.acceptsQuestions` `false` olur
- **AND** `ayse` isteği 403 ile `{"errors": {"question": ["not accepted"]}}` döner
- **AND** cevaplama isteği HTTP status 200 döner

#### Scenario: AC-author-questions-016 Geçersiz tercih değeri
- **GIVEN** yeni bir kullanıcı vardır
- **WHEN** istemci `{"user": {"acceptsQuestions": "false"}}` gövdeli `PUT /api/user` gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"acceptsQuestions": ["is invalid"]}}` olur
- **AND** `GET /api/user` cevabında `user.acceptsQuestions` `true` olur

### Requirement: Engel varken soru sorulamaması
Sistem, soran ile yazar arasında iki yönden birinde engel varsa yeni soruyu 403 ve `{"errors": {"question": ["blocked"]}}` ile reddetmelidir (SHALL). Bu kontrol `body` doğrulamasından önce yapılmalıdır (MUST).

#### Scenario: AC-author-questions-017 Engellenen kullanıcı soramaz
- **GIVEN** `ali`, `veli` kullanıcısını engellemiştir
- **WHEN** `veli` `ali` kullanıcısına önce `x`, sonra boş `body` ile soru gönderir
- **THEN** iki istek de 403 ile `{"errors": {"question": ["blocked"]}}` döner
- **AND** `ali` kullanıcısının bekleyen sorularında `questionsCount` `0` olur

#### Scenario: AC-author-questions-018 Engelleyen de soramaz
- **GIVEN** `veli`, `ali` kullanıcısını engellemiştir
- **WHEN** `veli` `ali` kullanıcısına soru gönderir
- **THEN** HTTP status 403 döner
- **AND** gövde `{"errors": {"question": ["blocked"]}}` olur

### Requirement: Soru ve cevap bildirimleri
Sistem, soru gönderilince yazara `type` değeri `question`, `actor` değeri soran; soru cevaplanınca sorana `type` değeri `answer`, `actor` değeri yazar olan bir bildirim oluşturmalıdır (SHALL). İkisinde de `article` `null` olmalıdır (MUST).

#### Scenario: AC-author-questions-019 Yazar sorudan haberdar olur
- **GIVEN** yeni `ali` ve `veli` kullanıcıları vardır
- **WHEN** `veli` `ali` kullanıcısına soru gönderir
- **THEN** `ali` kullanıcısının `GET /api/notifications` cevabında `notifications[0].type` `question` olur
- **AND** `notifications[0].actor.username` `veli` kullanıcısının username'idir
- **AND** `notifications[0].article` `null` olur

#### Scenario: AC-author-questions-020 Soran cevaptan haberdar olur
- **GIVEN** `veli`, `ali` kullanıcısına soru göndermiştir
- **WHEN** `ali` soruyu cevaplar
- **THEN** `veli` kullanıcısının `GET /api/notifications` cevabında `notifications[0].type` `answer` olur
- **AND** `notifications[0].actor.username` `ali` kullanıcısının username'idir
- **AND** `unreadCount` `1` olur

### Requirement: Soruların hesapla silinmesi ve dışa aktarılması
Sistem, hesap silinince kullanıcının sorduğu ve ona sorulan bütün soruları bildirimleriyle silmelidir (SHALL). `GET /api/user/export` cevabı `askedQuestions` (`author`, `body`, `answer`, `createdAt`, `answeredAt`) ve `receivedQuestions` (`asker` ve aynı dört alan) listelerini vermelidir (MUST). `author` ve `asker` username'dir; cevapsız soruda `answer` ile `answeredAt` `null` olur.

#### Scenario: AC-author-questions-021 Soranın hesabı silinir
- **GIVEN** `ali`, `veli` kullanıcısının sorusunu cevaplamıştır ve `veli` `ayse` kullanıcısına da soru göndermiştir
- **WHEN** `veli` hesabını siler
- **THEN** HTTP status 204 döner
- **AND** `GET /api/questions?author=<ali>` cevabında `questions` `[]` olur
- **AND** `ayse` kullanıcısının bekleyen sorularında `questionsCount` `0` olur

#### Scenario: AC-author-questions-022 Sorular dışa aktarmada
- **GIVEN** `veli`, `ali` kullanıcısına soru göndermiş, `ali` henüz cevaplamamıştır
- **WHEN** ikisi de `GET /api/user/export` çağırır
- **THEN** `veli` cevabında `askedQuestions[0].author` `ali` kullanıcısının username'i, `answer` `null` olur
- **AND** `ali` cevabında `receivedQuestions[0].asker` `veli` kullanıcısının username'i olur

### Requirement: Profilden soru sorma
Web uygulaması, oturumlu kullanıcıya soru alan başka bir yazarın profilinde `Soru sor` butonunu göstermelidir (SHALL). Buton `textarea[name="question"]` alanını, `Soruyu Gönder` butonunu ve `Cevaplanırsa sorunuz kullanıcı adınızla birlikte bu profilde görünür.` açıklamasını açmalıdır (MUST). Kendi profilinde, oturumsuz, engellenen profilde ya da soru kapalıyken buton bulunmamalıdır (MUST NOT).

#### Scenario: AC-author-questions-023 Soru formu
- **GIVEN** `veli` `ali` kullanıcısının profilindedir
- **WHEN** `Soru sor` butonuna basıp `textarea[name="question"]` alanına `Hangi editör?` yazar ve `Soruyu Gönder` butonuna basar
- **THEN** `Sorunuz gönderildi` metni görünür
- **AND** `textarea[name="question"]` alanı sayfadan kalkar
- **AND** `ali` kullanıcısının bekleyen sorularında bu metin bulunur

#### Scenario: AC-author-questions-024 Butonun görünmediği durumlar
- **GIVEN** `ali` soru almayı kapatmıştır, `veli` `ayse` kullanıcısını engellemiştir
- **WHEN** `veli` `ali`, `ayse` ve kendi profilini, oturumsuz ziyaretçi soru alan bir profili açar
- **THEN** dört sayfanın hiçbirinde `Soru sor` butonu bulunmaz

### Requirement: Reddedilen sorunun gösterilmesi
Web uygulaması, reddedilen soruda `.error-messages` listesinde Türkçe mesaj göstermeli ve yazılan metni korumalıdır (SHALL): `Bu yazarda cevap bekleyen bir sorunuz var`, `Bu yazara soru soramazsınız` (engel), `Bu yazar soru almıyor`, `Metin boş bırakılamaz`, `Metin en fazla 280 karakter olabilir`.

#### Scenario: AC-author-questions-025 Bekleyen soru varken
- **GIVEN** `veli` `ali` kullanıcısına soru göndermiş ve `ali` kullanıcısının profilindedir
- **WHEN** `Soru sor` butonuna basıp `ikinci` yazar ve `Soruyu Gönder` butonuna basar
- **THEN** `.error-messages` listesinde `Bu yazarda cevap bekleyen bir sorunuz var` görünür
- **AND** `textarea[name="question"]` alanında `ikinci` durur

### Requirement: Kendi profilinde bekleyen sorular
Web uygulaması, kullanıcının kendi profilinde bekleyen soruları `Bekleyen sorular` başlığı altında `.pending-question` öğelerinde, soran, metin, `textarea[name="answer"]`, `Cevapla` ve `Soruyu Sil` ile göstermelidir (SHALL). İşlemler sayfa yenilenmeden yansımalıdır (MUST). Bekleyen soru yoksa bölüm bulunmamalıdır (MUST NOT).

#### Scenario: AC-author-questions-026 Profilden cevaplama
- **GIVEN** `ali` bekleyen sorusu olan kendi profilindedir
- **WHEN** `textarea[name="answer"]` alanına `Vim.` yazıp `Cevapla` butonuna basar
- **THEN** `.pending-question` öğesi sayfadan kalkar
- **AND** `.answered-question` öğesinde soru metni ve `Vim.` görünür

#### Scenario: AC-author-questions-027 Profilden cevaplamadan silme
- **GIVEN** `ali` bekleyen tek sorusu olan kendi profilindedir
- **WHEN** `Soruyu Sil` butonuna basar
- **THEN** `.pending-question` öğesi sayfadan kalkar
- **AND** sayfa yenilendikten sonra `Bekleyen sorular` başlığı bulunmaz

### Requirement: Profilde soru ve cevaplar
Web uygulaması, profilin `Makaleler` sekmesinde cevaplanan soruları `Sorular ve cevaplar` başlığı altında `.answered-question` öğelerinde düz metin olarak, soranın profil linkiyle herkese göstermelidir (SHALL). Önce 3 öğe görünmeli, `Daha fazla soru göster` kalanları eklemelidir (MUST). `Soruyu Sil` yalnızca yazara görünmelidir (MUST). Hiç yoksa bölüm bulunmamalıdır (MUST NOT).

#### Scenario: AC-author-questions-028 Ziyaretçi cevabı görür
- **GIVEN** `ali` `<b>ara</b>` metinli bir soruyu cevaplamış, `ayse` hiçbir soruyu cevaplamamıştır
- **WHEN** oturumsuz ziyaretçi iki profili açar
- **THEN** `ali` profilinde `.answered-question` içinde `<b>ara</b>` yazıldığı gibi görünür
- **AND** `ali` profilinde `Soruyu Sil` butonu bulunmaz
- **AND** `ayse` profilinde `Sorular ve cevaplar` başlığı bulunmaz

#### Scenario: AC-author-questions-029 Üçten fazla cevap
- **GIVEN** `ali` dört soru cevaplamıştır
- **WHEN** ziyaretçi profili açar ve `Daha fazla soru göster` butonuna basar
- **THEN** basmadan önce 3 `.answered-question` öğesi görünür
- **AND** bastıktan sonra 4 `.answered-question` öğesi görünür
- **AND** `Daha fazla soru göster` butonu kalkar

#### Scenario: AC-author-questions-030 Dar ekranda uzun metin
- **GIVEN** `ali` boşluksuz 280 karakterlik bir soruyu boşluksuz 1000 karakterlik metinle cevaplamıştır
- **WHEN** ziyaretçi profili 360 px genişlikte açar
- **THEN** sayfa yana kaymaz

### Requirement: Ayarlarda soru alma kutusu
`/settings` sayfasının `Profil` formu, hesaptaki değerle açılan ve `Okurlardan soru al` adlı `input[name="acceptsQuestions"]` onay kutusunu göstermelidir (SHALL). Değer `Ayarları Kaydet` ile kaydedilmelidir (MUST).

#### Scenario: AC-author-questions-031 Ayarlardan kapatma
- **GIVEN** yeni bir kullanıcı `/settings` sayfasındadır ve `Okurlardan soru al` kutusu işaretlidir
- **WHEN** kutunun işaretini kaldırıp `Ayarları Kaydet` butonuna basar
- **THEN** `GET /api/user` cevabında `user.acceptsQuestions` `false` olur
- **AND** `/settings` yeniden açılınca kutu işaretsizdir

### Requirement: Bildirimler sayfasında soru ve cevap
Web uygulaması `question` bildirimini `<username> size bir soru sordu` metniyle alıcının kendi profiline, `answer` bildirimini `<username> sorunuzu cevapladı` metniyle cevaplayan yazarın profiline giden `.notification-item` olarak göstermelidir (SHALL).

#### Scenario: AC-author-questions-032 Soru bildirimi
- **GIVEN** `veli` `ali` kullanıcısına soru göndermiştir
- **WHEN** `ali` `/notifications` sayfasında `<veli> size bir soru sordu` linkine tıklar
- **THEN** adres `/profile/<ali>` olur

#### Scenario: AC-author-questions-033 Cevap bildirimi
- **GIVEN** `ali` `veli` kullanıcısının sorusunu cevaplamıştır
- **WHEN** `veli` `/notifications` sayfasında `<ali> sorunuzu cevapladı` linkine tıklar
- **THEN** adres `/profile/<ali>` olur
