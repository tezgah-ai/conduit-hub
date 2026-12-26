# comments Specification

## Purpose

Kullanıcının makaleye yorum yazmasını ve kendi yorumunu silmesini, herkesin yorumları API ve web uygulaması üzerinden okumasını tanımlar.

## Requirements

### Requirement: Yorum ekleme
Sistem, geçerli token taşıyan ve `comment` nesnesinde `body` bulunan `POST /api/articles/:slug/comments` isteğiyle yorum oluşturmalı ve 201 ile Comment döndürmelidir (SHALL).

#### Scenario: AC-comments-001 Geçerli yorum ekleme
- **GIVEN** bir makale vardır ve `jake` kullanıcısı giriş yapmıştır
- **WHEN** istemci `POST /api/articles/:slug/comments` isteğini `{"comment": {"body": "It takes a Jacobian"}}` gövdesiyle gönderir
- **THEN** HTTP status 201 döner
- **AND** `comment.id` alanı bir tam sayıdır
- **AND** `comment.body` alanı `It takes a Jacobian` olur
- **AND** `comment.createdAt` alanı ISO 8601 biçiminde bir tarih-saattir
- **AND** `comment.updatedAt` alanı ISO 8601 biçiminde bir tarih-saattir
- **AND** `comment.author.username` alanı `jake` olur
- **AND** `comment.author.bio` alanı yorum sahibinin `bio` değeridir
- **AND** `comment.author.image` alanı yorum sahibinin `image` değeridir
- **AND** `comment.author.following` alanı `false` olur

### Requirement: Yorum ekleme kontrolleri
Sistem, `POST /api/articles/:slug/comments` isteğinde token yoksa ya da geçersizse 401, makale yoksa 404, `body` hatalıysa 422 döndürmeli ve yorum oluşturmamalıdır (SHALL). Kontroller bu sırayla yapılmalıdır (MUST). Eksik, `null` ya da boş string olan `body` için `can't be blank`, string olmayan `body` için `is invalid` dönmelidir (MUST).

#### Scenario: AC-comments-002 Boş body
- **GIVEN** bir makale vardır ve kullanıcı giriş yapmıştır
- **WHEN** istemci `{"comment": {"body": ""}}` gövdesiyle yorum gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"body": ["can't be blank"]}}` olur
- **AND** `GET /api/articles/:slug/comments` cevabında `comments` alanı `[]` olur

#### Scenario: AC-comments-003 Eksik body
- **GIVEN** bir makale vardır ve kullanıcı giriş yapmıştır
- **WHEN** istemci `{"comment": {}}` gövdesiyle yorum gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"body": ["can't be blank"]}}` olur

#### Scenario: AC-comments-004 String olmayan body
- **GIVEN** bir makale vardır ve kullanıcı giriş yapmıştır
- **WHEN** istemci `{"comment": {"body": 5}}` gövdesiyle yorum gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"body": ["is invalid"]}}` olur

#### Scenario: AC-comments-005 Oturumsuz yorum ekleme
- **GIVEN** bir makale vardır
- **WHEN** istemci `Authorization` header'ı olmadan yorum gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is missing"]}}` olur
- **AND** `GET /api/articles/:slug/comments` cevabında `comments` alanı `[]` olur

#### Scenario: AC-comments-006 Olmayan makaleye yorum
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** istemci `POST /api/articles/no-such-article/comments` isteğini `{"comment": {"body": "x"}}` gövdesiyle gönderir
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"article": ["not found"]}}` olur

### Requirement: Yorumları okuma
Sistem, `GET /api/articles/:slug/comments` isteğine oturum istemeden 200 ile yalnızca o makalenin isteği yapanın görebildiği yorumlarını `comments` dizisinde, en yeniden eskiye sıralı döndürmeli, `Authorization` header'ı cevabı hataya çevirmemeli, olmayan makale için 404 döndürmelidir (SHALL). Gizli olmayan yorumu herkes, gizli yorumu yalnızca makalenin yazarı ve yorumun sahibi görebilmelidir (MUST).

#### Scenario: AC-comments-007 Oturumsuz listeleme ve sıra
- **GIVEN** bir makaleye sırayla `ilk` ve `ikinci` yorumları eklenmiştir ve başka bir makaleye `öteki` yorumu eklenmiştir
- **WHEN** istemci ilk makale için `GET /api/articles/:slug/comments` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 200 döner
- **AND** `comments` dizisindeki `body` değerleri sırasıyla `ikinci`, `ilk` olur
- **AND** dizinin her öğesi o yorumun oluşturma cevabındaki `comment` nesnesine eşittir

#### Scenario: AC-comments-008 Yorumsuz makale
- **GIVEN** yorumu olmayan bir makale vardır
- **WHEN** istemci `GET /api/articles/:slug/comments` çağırır
- **THEN** HTTP status 200 döner
- **AND** gövde `{"comments": []}` olur

#### Scenario: AC-comments-009 Geçersiz token ile okuma
- **GIVEN** bir makale vardır
- **WHEN** istemci `GET /api/articles/:slug/comments` isteğini `Authorization: Token abc.def.ghi` header'ı ile gönderir
- **THEN** HTTP status 200 döner

#### Scenario: AC-comments-010 Olmayan makalenin yorumları
- **GIVEN** `no-such-article` slug'lı bir makale yoktur
- **WHEN** istemci `GET /api/articles/no-such-article/comments` çağırır
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"article": ["not found"]}}` olur

### Requirement: Yorum silme
Sistem, yorum sahibinin `DELETE /api/articles/:slug/comments/:id` isteğiyle yorumu silmeli ve gövdesiz 204 döndürmelidir (SHALL). Token yoksa ya da geçersizse 401, makale yoksa 404, o makalede bu `id` ile yorum yoksa 404, istek yapan yorumun sahibi değilse 403 dönmeli ve hiçbir yorum silinmemelidir (MUST). Kontroller bu sırayla yapılmalıdır (MUST). Makalenin yazarı da başkasının yorumunu silememelidir (MUST NOT).

#### Scenario: AC-comments-011 Sahibi yorumu siler
- **GIVEN** kullanıcının bir makalede yorumu vardır
- **WHEN** yorum sahibi `DELETE /api/articles/:slug/comments/:id` çağırır
- **THEN** HTTP status 204 döner
- **AND** cevap gövdesi boştur
- **AND** `GET /api/articles/:slug/comments` cevabında bu `id` bulunmaz

#### Scenario: AC-comments-012 Başkasının yorumunu silme
- **GIVEN** bir kullanıcının yorumu vardır ve makalenin yazarı olan başka bir kullanıcı giriş yapmıştır
- **WHEN** makalenin yazarı bu yorum için `DELETE /api/articles/:slug/comments/:id` çağırır
- **THEN** HTTP status 403 döner
- **AND** gövde `{"errors": {"comment": ["forbidden"]}}` olur
- **AND** `GET /api/articles/:slug/comments` cevabında yorum durur

#### Scenario: AC-comments-013 Olmayan yorumu silme
- **GIVEN** bir makale vardır ve kullanıcı giriş yapmıştır
- **WHEN** kullanıcı var olmayan bir sayısal `id` ile `DELETE /api/articles/:slug/comments/:id` çağırır
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"comment": ["not found"]}}` olur

#### Scenario: AC-comments-014 Sayı olmayan yorum id'si
- **GIVEN** bir makale vardır ve kullanıcı giriş yapmıştır
- **WHEN** kullanıcı `DELETE /api/articles/:slug/comments/abc` çağırır
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"comment": ["not found"]}}` olur

#### Scenario: AC-comments-015 Başka makalenin yorum id'si
- **GIVEN** kullanıcının A makalesinde bir yorumu ve ayrıca bir B makalesi vardır
- **WHEN** kullanıcı bu yorumun `id` değeriyle B makalesi için `DELETE /api/articles/:slug/comments/:id` çağırır
- **THEN** HTTP status 404 döner
- **AND** A makalesinin yorum listesinde yorum durur

#### Scenario: AC-comments-016 Oturumsuz silme
- **GIVEN** bir makalede bir yorum vardır
- **WHEN** istemci `Authorization` header'ı olmadan bu yorum için `DELETE` çağırır
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is missing"]}}` olur
- **AND** yorum listesinde yorum durur

#### Scenario: AC-comments-017 Olmayan makalede silme
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** `DELETE /api/articles/no-such-article/comments/1` çağırır
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"article": ["not found"]}}` olur

### Requirement: Makale silinince yorumların silinmesi
Sistem, makale silindiğinde yorumlarını da silmelidir (SHALL).

#### Scenario: AC-comments-018 Yorumlu makaleyi silme
- **GIVEN** yazarın, başka bir kullanıcının yorum yaptığı bir makalesi vardır
- **WHEN** yazar `DELETE /api/articles/:slug` çağırır
- **THEN** HTTP status 204 döner
- **AND** `GET /api/articles/:slug/comments` 404 döner

### Requirement: Makale sayfasında yorumları gösterme
Web uygulaması, `/article/:slug` sayfasında oturum istemeden makalenin, ziyaretçinin ya da kullanıcının görebildiği yorumlarını en yeniden eskiye göstermelidir (SHALL). Her yorum `.card` içinde, metni `.card-block` içinde, sahibinin username'i ve `.comment-author-img` avatarı ile gösterilmelidir (MUST). Yorum metni düz metin olarak gösterilmeli, içindeki HTML çalıştırılmamalıdır (MUST NOT).

#### Scenario: AC-comments-019 Ziyaretçi yorumları görür
- **GIVEN** bir makalede `jake` kullanıcısının `image` değeri olmadan eklediği bir yorum vardır
- **WHEN** oturumsuz ziyaretçi `/article/<slug>` adresini açar
- **THEN** `.card:not(.comment-form) .card-block` yorum metnini gösterir
- **AND** yorum kartında `jake` username'i görünür
- **AND** `.comment-author-img` öğesinin `src` değeri `default-avatar.svg` içerir

#### Scenario: AC-comments-020 Yorumdaki HTML çalışmaz
- **GIVEN** metni `<img src="x" onerror="window.__xss = 1">` olan bir yorum vardır
- **WHEN** makale sayfası açılır
- **THEN** yorum kartında bu metin yazıldığı gibi görünür
- **AND** `window.__xss` tanımsız kalır

### Requirement: Makale sayfasından yorum ekleme
Web uygulaması, oturumlu kullanıcıya `textarea[placeholder="Write a comment..."]` alanı ve `Post Comment` butonu içeren `.comment-form` formunu sunmalı, eklenen yorumu sayfayı yenilemeden göstermeli ve alanı boşaltmalıdır (SHALL). API yorumu reddederse hata `.error-messages` listesinde `<alan> <mesaj>` biçiminde gösterilmelidir (MUST).

#### Scenario: AC-comments-021 Yorum ekleme
- **GIVEN** giriş yapmış kullanıcı makale sayfasındadır
- **WHEN** yorum alanına `Harika yazı` yazıp `Post Comment` butonuna basar
- **THEN** `.card:not(.comment-form) .card-block` sayfa yenilenmeden `Harika yazı` metnini gösterir
- **AND** yorum alanı boşalır
- **AND** `GET /api/articles/:slug/comments` cevabında bu yorum bulunur

#### Scenario: AC-comments-022 Boş yorum gönderme
- **GIVEN** giriş yapmış kullanıcı yorumu olmayan bir makalenin sayfasındadır
- **WHEN** yorum alanını boş bırakıp `Post Comment` butonuna basar
- **THEN** `.error-messages` listesinde `body can't be blank` görünür
- **AND** sayfada `.card:not(.comment-form)` öğesi bulunmaz

### Requirement: Makale sayfasından yorum silme
Web uygulaması, `.mod-options .ion-trash-a` silme simgesini yalnızca yorum sahibine göstermeli, simgeye tıklandığında yorumu silip sayfayı yenilemeden listeden çıkarmalıdır (SHALL).

#### Scenario: AC-comments-023 Sahibi yorumu sayfadan siler
- **GIVEN** yorum sahibi makale sayfasındadır
- **WHEN** yorumundaki `.ion-trash-a` simgesine tıklar
- **THEN** yorum sayfa yenilenmeden listeden kalkar
- **AND** `GET /api/articles/:slug/comments` cevabında yorum bulunmaz

#### Scenario: AC-comments-024 Başkasının yorumunda silme simgesi yoktur
- **GIVEN** yorumun sahibi olmayan makale yazarı giriş yapmıştır
- **WHEN** makale sayfasını açar
- **THEN** yorum kartında `.ion-trash-a` simgesi bulunmaz

### Requirement: Oturumsuz ziyaretçiye yorum formu yerine linkler
Web uygulaması, oturumsuz ziyaretçiye yorum formu yerine `/login` ve `/register` adreslerine giden linkleri göstermelidir (SHALL).

#### Scenario: AC-comments-025 Giriş ve kayıt linkleri
- **GIVEN** `localStorage`'da `jwtToken` yoktur ve bir makale vardır
- **WHEN** ziyaretçi `/article/<slug>` adresini açar
- **THEN** sayfada `textarea[placeholder="Write a comment..."]` alanı bulunmaz
- **AND** `.article-page` içinde `href` değeri `/login` olan bir link vardır
- **AND** `.article-page` içinde `href` değeri `/register` olan bir link vardır
