## ADDED Requirements

### Requirement: Makalede yorumları kapatma ve açma
Sistem, yazarın `POST /api/articles/:slug/comment-lock` isteğiyle makaleyi yorumlara kapatmalı, aynı adrese `DELETE` isteğiyle yeniden açmalı ve 200 ile güncel Article döndürmelidir (SHALL). Tekrarlanan istek aynı sonucu vermeli, makalenin `createdAt` ve `updatedAt` değerleri değişmemelidir (MUST).

#### Scenario: AC-comments-047 Yazar yorumları kapatır
- **GIVEN** yazarın yorumlara açık, yayımlanmış bir makalesi vardır
- **WHEN** yazar `POST /api/articles/:slug/comment-lock` çağırır
- **THEN** HTTP status 200 döner
- **AND** `article.commentsClosed` alanı `true` olur
- **AND** `article.createdAt` ve `article.updatedAt` alanları önceki değerleridir
- **AND** oturumsuz `GET /api/articles/:slug` cevabında `article.commentsClosed` alanı `true` olur

#### Scenario: AC-comments-048 Yazar yorumları yeniden açar
- **GIVEN** yazar makalesini yorumlara kapatmıştır
- **WHEN** yazar `DELETE /api/articles/:slug/comment-lock` çağırır
- **THEN** HTTP status 200 döner
- **AND** `article.commentsClosed` alanı `false` olur
- **AND** başka bir kullanıcının `POST /api/articles/:slug/comments` isteği 201 döner

#### Scenario: AC-comments-049 Tekrarlanan kapatma ve açma
- **GIVEN** yazarın yorumlara açık bir makalesi vardır
- **WHEN** yazar sırayla iki kez `POST`, sonra iki kez `DELETE` ile `/api/articles/:slug/comment-lock` çağırır
- **THEN** dört istek de HTTP status 200 döner
- **AND** `article.commentsClosed` değerleri sırasıyla `true`, `true`, `false`, `false` olur

### Requirement: Yorum kapatma kontrolleri
Sistem, `POST` ve `DELETE /api/articles/:slug/comment-lock` isteklerinde token yoksa ya da geçersizse 401, makale yoksa ya da taslaksa 404, istek yapan makalenin yazarı değilse 403 döndürmeli ve makalenin yorum durumunu değiştirmemelidir (SHALL). Kontroller bu sırayla yapılmalıdır (MUST).

#### Scenario: AC-comments-050 Oturumsuz kapatma ve açma
- **GIVEN** yorumlara açık bir makale vardır
- **WHEN** istemci `Authorization` header'ı olmadan `.../comment-lock` adresine `POST` ve `DELETE` gönderir
- **THEN** iki istek de HTTP status 401 döner
- **AND** iki cevabın gövdesi `{"errors": {"token": ["is missing"]}}` olur
- **AND** `GET /api/articles/:slug` cevabında `article.commentsClosed` alanı `false` olur

#### Scenario: AC-comments-051 Başkası kapatamaz ve açamaz
- **GIVEN** yazar makalesini yorumlara kapatmıştır ve başka bir kullanıcı giriş yapmıştır
- **WHEN** öteki kullanıcı `.../comment-lock` adresine `POST` ve `DELETE` gönderir
- **THEN** iki istek de HTTP status 403 döner
- **AND** iki cevabın gövdesi `{"errors": {"article": ["forbidden"]}}` olur
- **AND** `GET /api/articles/:slug` cevabında `article.commentsClosed` alanı `true` olur

#### Scenario: AC-comments-052 Olmayan makale ve taslak
- **GIVEN** yazarın bir taslağı vardır ve `no-such-article` slug'lı bir makale yoktur
- **WHEN** yazar taslağın ve `no-such-article` makalesinin `.../comment-lock` adresine `POST` gönderir
- **THEN** iki istek de HTTP status 404 döner
- **AND** iki cevabın gövdesi `{"errors": {"article": ["not found"]}}` olur

### Requirement: Kapalı makaleye yorum eklenememesi
Sistem, yorumları kapalı makaleye gelen `POST /api/articles/:slug/comments` isteğine, makalenin yazarından gelse de, 403 ve `{"errors": {"comments": ["closed"]}}` döndürmeli ve yorum oluşturmamalıdır (SHALL). Bu kontrol kimlik ve makale kontrollerinden sonra, `body` doğrulamasından önce yapılmalıdır (MUST).

#### Scenario: AC-comments-053 Kapalı makaleye yorum
- **GIVEN** yazar yorumu olmayan makalesini yorumlara kapatmıştır
- **WHEN** başka bir kullanıcı ve yazar ayrı ayrı `{"comment": {"body": "x"}}` gövdesiyle yorum gönderir
- **THEN** iki istek de HTTP status 403 döner
- **AND** iki cevabın gövdesi `{"errors": {"comments": ["closed"]}}` olur
- **AND** `GET /api/articles/:slug/comments` cevabında `comments` alanı `[]` olur

#### Scenario: AC-comments-054 Kapalı makalede kontrol sırası
- **GIVEN** yorumları kapalı bir makale vardır
- **WHEN** istemci önce token'sız, sonra geçerli token ile `{"comment": {"body": ""}}` gövdesiyle yorum gönderir
- **THEN** ilk istek HTTP status 401 döner
- **AND** ikinci istek HTTP status 403 döner
- **AND** ikinci cevabın gövdesi `{"errors": {"comments": ["closed"]}}` olur

### Requirement: Kapalı makalede mevcut yorumlar
Sistem, makale yorumlara kapatıldığında mevcut yorumları silmemeli ve gizlememelidir (MUST NOT). Mevcut yorumların okunması, düzenlenmesi, silinmesi ve gizlenmesi açık makaledeki kurallarla çalışmaya devam etmelidir (SHALL).

#### Scenario: AC-comments-055 Mevcut yorumlar kalır
- **GIVEN** bir kullanıcının yorum yaptığı makale sonradan yorumlara kapatılmıştır
- **WHEN** istemci oturumsuz `GET /api/articles/:slug/comments` çağırır
- **THEN** HTTP status 200 döner
- **AND** `comments` dizisinde bu yorum bulunur

#### Scenario: AC-comments-056 Kapalı makalede yorum yönetimi
- **GIVEN** bir kullanıcının yorum yaptığı makale sonradan yorumlara kapatılmıştır
- **WHEN** yorum sahibi yorumu düzenler, makale yazarı gizler ve sonra yorum sahibi siler
- **THEN** düzenleme isteği HTTP status 200 döner
- **AND** gizleme isteği HTTP status 200 döner
- **AND** silme isteği HTTP status 204 döner

### Requirement: Article cevabında commentsClosed alanı
Sistem, Article döndüren bütün cevaplarda (liste öğeleri dahil) boolean `commentsClosed` alanını döndürmelidir (SHALL). Yeni makale ve bu işten önce eklenmiş makale yorumlara açık olmalıdır (MUST).

#### Scenario: AC-comments-057 Yeni makale yorumlara açıktır
- **GIVEN** yeni bir kullanıcı giriş yapmıştır
- **WHEN** kullanıcı makale oluşturur
- **THEN** `article.commentsClosed` alanı `false` olur
- **AND** `GET /api/articles?author=<username>` cevabında `articles[0].commentsClosed` alanı `false` olur

### Requirement: Makale sayfasından yorumları kapatma
Web uygulaması, yayımlanmış makalenin sayfasında yalnızca yazarına, yorumlar açıkken `Close Comments`, kapalıyken `Open Comments` düğmesini göstermelidir (SHALL). Düğme sayfa yenilenmeden çalışmalıdır (MUST).

#### Scenario: AC-comments-058 Yazar yorumları sayfadan kapatır
- **GIVEN** yazar yorumlara açık makalesinin sayfasındadır
- **WHEN** `Close Comments` düğmesine basar
- **THEN** sayfada yenilenmeden `Comments are closed` metni görünür
- **AND** `textarea[placeholder="Write a comment..."]` alanı kalkar
- **AND** `Close Comments` yerine `Open Comments` düğmesi görünür
- **AND** `GET /api/articles/:slug` cevabında `article.commentsClosed` alanı `true` olur

#### Scenario: AC-comments-059 Yazar yorumları sayfadan açar
- **GIVEN** yazar yorumları kapalı makalesinin sayfasındadır
- **WHEN** `Open Comments` düğmesine basar
- **THEN** `textarea[placeholder="Write a comment..."]` alanı sayfa yenilenmeden görünür
- **AND** `Comments are closed` metni kalkar
- **AND** `GET /api/articles/:slug` cevabında `article.commentsClosed` alanı `false` olur

#### Scenario: AC-comments-060 Başkası düğmeyi görmez
- **GIVEN** yorumlara açık bir makale vardır
- **WHEN** oturumsuz ziyaretçi ve yazar olmayan bir kullanıcı makale sayfasını ayrı ayrı açar
- **THEN** sayfada `Close Comments` düğmesi bulunmaz
- **AND** sayfada `Open Comments` düğmesi bulunmaz

### Requirement: Kapalı makalenin sayfası
Web uygulaması, yorumları kapalı makalenin sayfasında ziyaretçiye ve oturumlu kullanıcıya yorum formu ve giriş linkleri yerine `Comments are closed` metnini göstermeli, mevcut yorumları listelemeye devam etmelidir (SHALL).

#### Scenario: AC-comments-061 Kapalı makaleyi okuma
- **GIVEN** bir yorumu olan makale yorumlara kapatılmıştır
- **WHEN** oturumsuz ziyaretçi ve yazar olmayan bir kullanıcı makale sayfasını ayrı ayrı açar
- **THEN** sayfada `Comments are closed` metni görünür
- **AND** `textarea[placeholder="Write a comment..."]` alanı bulunmaz
- **AND** `.article-page` içinde yorum eklemek için `/login` ya da `/register` linki gösteren paragraf bulunmaz
- **AND** `.card:not(.comment-form) .card-block` mevcut yorumun metnini gösterir

#### Scenario: AC-comments-062 Sayfa açıkken kapatılan makaleye yorum
- **GIVEN** bir kullanıcı makale sayfasındayken yazar yorumları kapatmıştır
- **WHEN** kullanıcı yorum alanına `geç kaldım` yazıp `Post Comment` butonuna basar
- **THEN** `.error-messages` listesinde `comments closed` görünür
- **AND** yorum alanında `geç kaldım` metni durur
- **AND** `GET /api/articles/:slug/comments` cevabında bu yorum bulunmaz

## MODIFIED Requirements

### Requirement: Yorum ekleme
Sistem, geçerli token taşıyan ve `comment` nesnesinde `body` bulunan `POST /api/articles/:slug/comments` isteğiyle yorum oluşturmalı ve 201 ile Comment döndürmelidir (SHALL). Yorumları kapalı makale bunun istisnasıdır.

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
Sistem, `POST /api/articles/:slug/comments` isteğinde token yoksa ya da geçersizse 401, makale yoksa 404, makale yorumlara kapalıysa 403, `body` hatalıysa 422 döndürmeli ve yorum oluşturmamalıdır (SHALL). Kontroller bu sırayla yapılmalıdır (MUST). Eksik, `null` ya da boş string olan `body` için `can't be blank`, string olmayan `body` için `is invalid` dönmelidir (MUST).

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

### Requirement: Makale sayfasından yorum ekleme
Web uygulaması, oturumlu kullanıcıya `textarea[placeholder="Write a comment..."]` alanı ve `Post Comment` butonu içeren `.comment-form` formunu sunmalı, eklenen yorumu sayfayı yenilemeden göstermeli ve alanı boşaltmalıdır (SHALL). API yorumu reddederse hata `.error-messages` listesinde `<alan> <mesaj>` biçiminde gösterilmelidir (MUST). Yorumları kapalı makalede form sunulmaz.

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

### Requirement: Oturumsuz ziyaretçiye yorum formu yerine linkler
Web uygulaması, oturumsuz ziyaretçiye yorum formu yerine `/login` ve `/register` adreslerine giden linkleri göstermelidir (SHALL). Yorumları kapalı makalede bu linkler gösterilmez.

#### Scenario: AC-comments-025 Giriş ve kayıt linkleri
- **GIVEN** `localStorage`'da `jwtToken` yoktur ve bir makale vardır
- **WHEN** ziyaretçi `/article/<slug>` adresini açar
- **THEN** sayfada `textarea[placeholder="Write a comment..."]` alanı bulunmaz
- **AND** `.article-page` içinde `href` değeri `/login` olan bir link vardır
- **AND** `.article-page` içinde `href` değeri `/register` olan bir link vardır
