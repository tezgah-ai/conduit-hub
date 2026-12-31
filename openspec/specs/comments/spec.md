# comments Specification

## Purpose

Kullanıcının makaleye yorum yazmasını ve kendi yorumunu silmesini, herkesin yorumları API ve web uygulaması üzerinden okumasını tanımlar.

## Requirements

### Requirement: Yorum ekleme
Sistem, geçerli token taşıyan ve `comment` nesnesinde en çok 5000 karakterlik `body` bulunan `POST /api/articles/:slug/comments` isteğiyle yorum oluşturmalı ve 201 ile Comment döndürmelidir (SHALL). Yorumları kapalı makale ve makale yazarının engellediği kullanıcı bunun istisnasıdır.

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
Sistem, yorum sahibinin ya da makale yazarının `DELETE /api/articles/:slug/comments/:id` isteğiyle yorumu silmeli ve gövdesiz 204 döndürmelidir (SHALL). Token yoksa ya da geçersizse 401, makale yoksa 404, o makalede bu `id` ile yorum yoksa 404, istek yapan bu ikisinden biri değilse 403 dönmeli ve hiçbir yorum silinmemelidir (MUST). Kontroller bu sırayla yapılmalıdır (MUST).

#### Scenario: AC-comments-011 Sahibi yorumu siler
- **GIVEN** kullanıcının bir makalede yorumu vardır
- **WHEN** yorum sahibi `DELETE /api/articles/:slug/comments/:id` çağırır
- **THEN** HTTP status 204 döner
- **AND** cevap gövdesi boştur
- **AND** `GET /api/articles/:slug/comments` cevabında bu `id` bulunmaz

#### Scenario: AC-comments-012 Başkasının yorumunu silme
- **GIVEN** bir kullanıcının yorumu vardır ve ne makalenin yazarı ne de yorumun sahibi olan bir kullanıcı giriş yapmıştır
- **WHEN** bu kullanıcı yorum için `DELETE /api/articles/:slug/comments/:id` çağırır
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
Sistem, silinen makalenin yorumlarını okunamaz yapmalıdır (SHALL). Yorumlar yalnızca makale kalıcı olarak silindiğinde silinmelidir (MUST).

#### Scenario: AC-comments-018 Yorumlu makaleyi silme
- **GIVEN** yazarın, başka bir kullanıcının yorum yaptığı bir makalesi vardır
- **WHEN** yazar `DELETE /api/articles/:slug` çağırır
- **THEN** HTTP status 204 döner
- **AND** `GET /api/articles/:slug/comments` 404 döner

### Requirement: Makale sayfasında yorumları gösterme
Web uygulaması, `/article/:slug` sayfasında oturum istemeden makalenin, ziyaretçinin ya da kullanıcının görebildiği yorumlarını göstermeli, öteki üst düzey yorumları en yeniden eskiye sıralamalıdır (SHALL). Her yorum `.card` içinde, metni `.card-block` içinde, sahibinin username'i ve `.comment-author-img` avatarı ile gösterilmelidir (MUST). Yorum metninde link, kalın ve eğik dışında biçim olmamalı, HTML çalışmamalıdır (MUST NOT).

#### Scenario: AC-comments-019 Ziyaretçi yorumları görür
- **GIVEN** bir makalede `jake` kullanıcısının `image` değeri olmadan eklediği bir yorum vardır
- **WHEN** oturumsuz ziyaretçi `/article/<slug>` adresini açar
- **THEN** `.card:not(.comment-form) .card-block` yorum metnini gösterir
- **AND** yorum kartında `jake` username'i görünür
- **AND** `.comment-author-img` öğesinin `src` değeri `data:image/svg+xml` ile başlar ve SVG'nin `<text>` metni `J` olur

#### Scenario: AC-comments-020 Yorumdaki HTML çalışmaz
- **GIVEN** metni `<img src="x" onerror="window.__xss = 1">` olan bir yorum vardır
- **WHEN** makale sayfası açılır
- **THEN** yorum kartında bu metin yazıldığı gibi görünür
- **AND** `window.__xss` tanımsız kalır

### Requirement: Makale sayfasından yorum ekleme
Web uygulaması, oturumlu kullanıcıya `textarea[placeholder="Yorum yazın..."]` alanı ve `Yorum Gönder` butonu içeren `.comment-form` formunu sunmalı, eklenen yorumu sayfayı yenilemeden göstermeli ve alanı boşaltmalıdır (SHALL). API yorumu reddederse hata `.error-messages` listesinde Türkçe gösterilmelidir (MUST). Yorumları kapalı makalede form sunulmaz.

#### Scenario: AC-comments-021 Yorum ekleme
- **GIVEN** giriş yapmış kullanıcı makale sayfasındadır
- **WHEN** yorum alanına `Harika yazı` yazıp `Yorum Gönder` butonuna basar
- **THEN** `.card:not(.comment-form) .card-block` sayfa yenilenmeden `Harika yazı` metnini gösterir
- **AND** yorum alanı boşalır
- **AND** `GET /api/articles/:slug/comments` cevabında bu yorum bulunur

#### Scenario: AC-comments-022 Boş yorum gönderme
- **GIVEN** giriş yapmış kullanıcı yorumu olmayan bir makalenin sayfasındadır
- **WHEN** yorum alanını boş bırakıp `Yorum Gönder` butonuna basar
- **THEN** `.error-messages` listesinde `Metin boş bırakılamaz` görünür
- **AND** sayfada `.card:not(.comment-form)` öğesi bulunmaz

### Requirement: Makale sayfasından yorum silme
Web uygulaması, `.mod-options .ion-trash-a` silme simgesini yorum sahibine kendi yorumunda, makale yazarına makalesindeki her yorumda göstermeli, başkasına göstermemelidir (SHALL). Simgeye tıklandığında yorum silinmeli ve sayfa yenilenmeden listeden çıkmalıdır (MUST).

#### Scenario: AC-comments-023 Sahibi yorumu sayfadan siler
- **GIVEN** yorum sahibi makale sayfasındadır
- **WHEN** yorumundaki `.ion-trash-a` simgesine tıklar
- **THEN** yorum sayfa yenilenmeden listeden kalkar
- **AND** `GET /api/articles/:slug/comments` cevabında yorum bulunmaz

#### Scenario: AC-comments-024 Başkasının yorumunda silme simgesi yoktur
- **GIVEN** ne makalenin yazarı ne de yorumun sahibi olan bir kullanıcı giriş yapmıştır
- **WHEN** makale sayfasını açar
- **THEN** yorum kartında `.ion-trash-a` simgesi bulunmaz

#### Scenario: AC-comments-046 Makale yazarı yorumu sayfadan siler
- **GIVEN** makale yazarı, başka bir kullanıcının yorumu olan makale sayfasındadır
- **WHEN** yorum kartındaki `.ion-trash-a` simgesine tıklar
- **THEN** yorum sayfa yenilenmeden listeden kalkar
- **AND** `GET /api/articles/:slug/comments` cevabında yorum bulunmaz

### Requirement: Oturumsuz ziyaretçiye yorum formu yerine linkler
Web uygulaması, oturumsuz ziyaretçiye yorum formu yerine `/login` ve `/register` adreslerine giden linkleri göstermelidir (SHALL). Yorumları kapalı makalede bu linkler gösterilmez.

#### Scenario: AC-comments-025 Giriş ve kayıt linkleri
- **GIVEN** `localStorage`'da `jwtToken` yoktur ve bir makale vardır
- **WHEN** ziyaretçi `/article/<slug>` adresini açar
- **THEN** sayfada `textarea[placeholder="Yorum yazın..."]` alanı bulunmaz
- **AND** `.article-page` içinde `href` değeri `/login` olan bir link vardır
- **AND** `.article-page` içinde `href` değeri `/register` olan bir link vardır

### Requirement: Yorum düzenleme
Sistem, yorum sahibinin `PUT /api/articles/:slug/comments/:id` isteğindeki `comment.body` ile yorumun metnini değiştirmeli ve 200 ile güncel Comment döndürmelidir (SHALL). Makale yazarının engellediği kullanıcı bunun istisnasıdır. Metin değiştiğinde `editedAt` ve `updatedAt` düzenleme anı olmalı, metin aynıysa ikisi de değişmemelidir (MUST). Yorumun sırası, `createdAt` ve `hidden` değeri değişmemeli, bildirim oluşmamalıdır (MUST NOT).

#### Scenario: AC-comments-026 Sahibi yorumu düzenler
- **GIVEN** kullanıcının bir makalede hiç düzenlenmemiş bir yorumu vardır
- **WHEN** yorum sahibi `PUT /api/articles/:slug/comments/:id` isteğini `{"comment": {"body": "  yeni metin  "}}` gövdesiyle gönderir
- **THEN** HTTP status 200 döner
- **AND** `comment.body` alanı baştaki ve sondaki boşluklarla birlikte `  yeni metin  ` olur
- **AND** `comment.editedAt` alanı `comment.createdAt` değerinden sonraki bir ISO 8601 tarih-saattir
- **AND** `comment.updatedAt` alanı `comment.editedAt` değerine eşittir
- **AND** `comment.id` ve `comment.createdAt` oluşturma cevabındaki değerlerle aynıdır
- **AND** `GET /api/articles/:slug/comments` cevabındaki yorum, düzenleme cevabındaki `comment` nesnesine eşittir

#### Scenario: AC-comments-027 İkinci düzenleme son anı yazar
- **GIVEN** kullanıcı yorumunu bir kez düzenlemiştir
- **WHEN** aynı yorumu farklı bir metinle yeniden düzenler
- **THEN** HTTP status 200 döner
- **AND** `comment.editedAt` alanı ilk düzenlemedeki değerden sonraki bir andır

#### Scenario: AC-comments-028 Aynı metinle kaydetme
- **GIVEN** kullanıcının hiç düzenlenmemiş bir yorumu vardır
- **WHEN** yorum sahibi yorumun mevcut metnini aynen `PUT` ile gönderir
- **THEN** HTTP status 200 döner
- **AND** `comment.editedAt` alanı `null` olur
- **AND** `comment.updatedAt` alanı oluşturma cevabındaki değerle aynıdır

#### Scenario: AC-comments-029 Düzenleme sırayı değiştirmez
- **GIVEN** bir makaleye sırayla `ilk` ve `ikinci` yorumları eklenmiştir
- **WHEN** `ilk` yorumunun sahibi metni `ilk düzeltildi` yapar
- **THEN** `GET /api/articles/:slug/comments` cevabındaki `body` değerleri sırasıyla `ikinci`, `ilk düzeltildi` olur

#### Scenario: AC-comments-030 Gizli yorumu düzenleme
- **GIVEN** bir kullanıcının yorumu makale yazarı tarafından gizlenmiştir
- **WHEN** yorum sahibi yorumu yeni bir metinle düzenler
- **THEN** HTTP status 200 döner
- **AND** `comment.hidden` alanı `true` olur
- **AND** oturumsuz `GET /api/articles/:slug/comments` cevabında yorum bulunmaz

#### Scenario: AC-comments-031 Düzenleme bildirim üretmez
- **GIVEN** bir kullanıcı başka bir yazarın makalesine yorum yapmıştır
- **WHEN** yorum sahibi yorumu düzenler
- **THEN** makale yazarının `GET /api/notifications` cevabındaki `notificationsCount` değeri düzenlemeden öncekiyle aynıdır

### Requirement: Yorum düzenleme kontrolleri
Sistem, `PUT /api/articles/:slug/comments/:id` isteğinde token yoksa ya da geçersizse 401, makale yoksa 404, o makalede bu `id` ile yorum yoksa 404, istek yapan yorumun sahibi değilse 403, `body` hatalıysa 422 döndürmeli ve yorumu değiştirmemelidir (SHALL). Kontroller bu sırayla yapılmalıdır (MUST). `body` kuralları ve hata mesajları yorum eklemeyle aynı olmalıdır (MUST).

#### Scenario: AC-comments-032 Hatalı body ile düzenleme
- **GIVEN** kullanıcının bir yorumu vardır
- **WHEN** yorum sahibi `{"comment": {"body": ""}}`, `{"comment": {}}` ve `{"comment": {"body": 5}}` gövdeleriyle `PUT` gönderir
- **THEN** üç istek de HTTP status 422 döner
- **AND** ilk iki cevabın gövdesi `{"errors": {"body": ["can't be blank"]}}` olur
- **AND** üçüncü cevabın gövdesi `{"errors": {"body": ["is invalid"]}}` olur
- **AND** yorum listesinde yorumun `body` değeri eskisi, `editedAt` değeri `null` olur

#### Scenario: AC-comments-033 Oturumsuz düzenleme
- **GIVEN** bir makalede bir yorum vardır
- **WHEN** istemci `Authorization` header'ı olmadan bu yorum için `PUT` gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is missing"]}}` olur
- **AND** yorum listesinde yorumun `body` değeri değişmemiştir

#### Scenario: AC-comments-034 Başkasının yorumunu düzenleme
- **GIVEN** bir kullanıcının yorumu vardır ve makalenin yazarı olan başka bir kullanıcı giriş yapmıştır
- **WHEN** makalenin yazarı bu yorum için `{"comment": {"body": ""}}` gövdesiyle `PUT` gönderir
- **THEN** HTTP status 403 döner
- **AND** gövde `{"errors": {"comment": ["forbidden"]}}` olur
- **AND** yorum listesinde yorumun `body` değeri değişmemiştir

#### Scenario: AC-comments-035 Olmayan yorumu düzenleme
- **GIVEN** bir makale vardır ve kullanıcı giriş yapmıştır
- **WHEN** kullanıcı var olmayan bir sayısal `id` ve `abc` için `PUT` gönderir
- **THEN** iki istek de HTTP status 404 döner
- **AND** iki cevabın gövdesi `{"errors": {"comment": ["not found"]}}` olur

#### Scenario: AC-comments-036 Başka makalenin yorumunu düzenleme
- **GIVEN** kullanıcının A makalesinde bir yorumu ve ayrıca bir B makalesi vardır
- **WHEN** kullanıcı bu yorumun `id` değeriyle B makalesi için `PUT` gönderir
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"comment": ["not found"]}}` olur
- **AND** A makalesinin yorum listesinde yorumun `body` değeri değişmemiştir

#### Scenario: AC-comments-037 Olmayan makalede düzenleme
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** `PUT /api/articles/no-such-article/comments/1` çağırır
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"article": ["not found"]}}` olur

### Requirement: Comment cevabında editedAt alanı
Sistem, bütün Comment cevaplarında `editedAt` alanını döndürmelidir (SHALL). Alan, hiç düzenlenmemiş yorumda ve bu işten önce eklenmiş yorumda `null`, düzenlenmiş yorumda son düzenleme anının ISO 8601 değeri olmalıdır (MUST).

#### Scenario: AC-comments-038 Yeni yorum düzenlenmemiştir
- **GIVEN** bir makale vardır ve kullanıcı giriş yapmıştır
- **WHEN** kullanıcı yorum ekler
- **THEN** `comment.editedAt` alanı `null` olur
- **AND** `GET /api/articles/:slug/comments` cevabında yorumun `editedAt` alanı `null` olur

### Requirement: Makale sayfasından yorum düzenleme
Web uygulaması `Düzenle` düğmesini yalnızca yorum sahibine göstermeli, düğme kartta metni `textarea` içinde `Kaydet` ve `Vazgeç` düğmeleriyle açmalıdır (SHALL). `Kaydet` sayfa yenilenmeden kaydetmeli, `Vazgeç` istek göndermeden vazgeçmelidir (MUST). API reddederse hata `.error-messages` listesinde Türkçe gösterilmeli ve düzenleme açık kalmalıdır (MUST).

#### Scenario: AC-comments-039 Edit düğmesi yalnızca sahibindedir
- **GIVEN** bir makalede bir kullanıcının yorumu vardır ve makale yazarı başka bir kullanıcıdır
- **WHEN** yorum sahibi, makale yazarı ve oturumsuz ziyaretçi makale sayfasını ayrı ayrı açar
- **THEN** yorum sahibi yorum kartında `Düzenle` düğmesini görür
- **AND** makale yazarının gördüğü yorum kartında `Düzenle` düğmesi bulunmaz
- **AND** ziyaretçinin gördüğü yorum kartında `Düzenle` düğmesi bulunmaz

#### Scenario: AC-comments-040 Yerinde düzenleyip kaydetme
- **GIVEN** yorum sahibi makale sayfasındadır
- **WHEN** `Düzenle` düğmesine basar, yorum kartındaki `textarea` metnini `düzeltilmiş metin` yapıp `Kaydet` düğmesine basar
- **THEN** `.card:not(.comment-form) .card-block` sayfa yenilenmeden `düzeltilmiş metin` gösterir
- **AND** yorum kartında `textarea` kalmaz
- **AND** yorum kartında `Düzenlendi` yazısı görünür
- **AND** `GET /api/articles/:slug/comments` cevabında yorumun `body` değeri `düzeltilmiş metin` olur

#### Scenario: AC-comments-041 Vazgeçme
- **GIVEN** yorum sahibi `Düzenle` düğmesine basmıştır ve yorum kartındaki `textarea` yorumun mevcut metnini gösterir
- **WHEN** metni değiştirip `Vazgeç` düğmesine basar
- **THEN** yorum kartı eski metni gösterir
- **AND** yorum kartında `Düzenlendi` yazısı bulunmaz
- **AND** `GET /api/articles/:slug/comments` cevabında yorumun `body` değeri eskisidir

#### Scenario: AC-comments-042 Boş metni kaydetme
- **GIVEN** yorum sahibi yorumunu düzenlemeye açmıştır
- **WHEN** `textarea` alanını boşaltıp `Kaydet` düğmesine basar
- **THEN** `.error-messages` listesinde `Metin boş bırakılamaz` görünür
- **AND** yorum kartında `textarea` ile `Kaydet` ve `Vazgeç` düğmeleri durur
- **AND** `GET /api/articles/:slug/comments` cevabında yorumun `body` değeri eskisidir

### Requirement: Düzenlenmiş yorum işareti
Web uygulaması, `editedAt` değeri `null` olmayan yorumun kartında herkese `Düzenlendi` yazısını göstermeli, `editedAt` değeri `null` olan yorumda göstermemelidir (SHALL).

#### Scenario: AC-comments-043 Ziyaretçi Edited yazısını görür
- **GIVEN** bir makalede biri düzenlenmiş, biri hiç düzenlenmemiş iki yorum vardır
- **WHEN** oturumsuz ziyaretçi makale sayfasını açar
- **THEN** düzenlenmiş yorumun kartında `Düzenlendi` yazısı görünür
- **AND** öteki yorumun kartında `Düzenlendi` yazısı bulunmaz

### Requirement: Makale yazarının yorum silmesi
Sistem, makalenin yazarının o makaledeki başka bir kullanıcının yorumu için gönderdiği `DELETE /api/articles/:slug/comments/:id` isteğiyle yorumu silmeli ve gövdesiz 204 döndürmelidir (SHALL). Bu yetki başka yazarların makalelerindeki yorumları kapsamamalıdır (MUST NOT).

#### Scenario: AC-comments-044 Makale yazarı başkasının yorumunu siler
- **GIVEN** yeni bir yazarın makalesinde başka bir kullanıcının yorumu vardır
- **WHEN** makalenin yazarı bu yorum için `DELETE /api/articles/:slug/comments/:id` çağırır
- **THEN** HTTP status 204 döner
- **AND** cevap gövdesi boştur
- **AND** yorum sahibinin `GET /api/articles/:slug/comments` cevabında bu `id` bulunmaz
- **AND** yazarın `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur

#### Scenario: AC-comments-045 Yazar başkasının makalesindeki yorumu silemez
- **GIVEN** `ali` kullanıcısının A makalesi ve `ayse` kullanıcısının, üçüncü bir kullanıcının yorum yaptığı B makalesi vardır
- **WHEN** `ali` bu yorumun `id` değeriyle önce A makalesi, sonra B makalesi için `DELETE /api/articles/:slug/comments/:id` çağırır
- **THEN** A makalesi için HTTP status 404 döner
- **AND** B makalesi için HTTP status 403 döner
- **AND** B makalesinin yorum listesinde yorum durur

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
Web uygulaması, yayımlanmış makalenin sayfasında yalnızca yazarına, `Diğer işlemler` menüsünde, yorumlar açıkken `Yorumları Kapat`, kapalıyken `Yorumları Aç` düğmesini göstermelidir (SHALL). Düğme sayfa yenilenmeden çalışmalıdır (MUST).

#### Scenario: AC-comments-058 Yazar yorumları sayfadan kapatır
- **GIVEN** yazar yorumlara açık makalesinin sayfasındadır
- **WHEN** `Diğer işlemler` menüsünü açıp `Yorumları Kapat` düğmesine basar
- **THEN** sayfada yenilenmeden `Yorumlar kapalı` metni görünür
- **AND** `textarea[placeholder="Yorum yazın..."]` alanı kalkar
- **AND** menü yeniden açıldığında `Yorumları Kapat` yerine `Yorumları Aç` düğmesi görünür
- **AND** `GET /api/articles/:slug` cevabında `article.commentsClosed` alanı `true` olur

#### Scenario: AC-comments-059 Yazar yorumları sayfadan açar
- **GIVEN** yazar yorumları kapalı makalesinin sayfasındadır
- **WHEN** `Diğer işlemler` menüsünü açıp `Yorumları Aç` düğmesine basar
- **THEN** `textarea[placeholder="Yorum yazın..."]` alanı sayfa yenilenmeden görünür
- **AND** `Yorumlar kapalı` metni kalkar
- **AND** `GET /api/articles/:slug` cevabında `article.commentsClosed` alanı `false` olur

#### Scenario: AC-comments-060 Başkası düğmeyi görmez
- **GIVEN** yorumlara açık bir makale vardır
- **WHEN** oturumsuz ziyaretçi ve yazar olmayan bir kullanıcı makale sayfasını ayrı ayrı açar
- **THEN** sayfada `Yorumları Kapat` düğmesi bulunmaz
- **AND** sayfada `Yorumları Aç` düğmesi bulunmaz

### Requirement: Kapalı makalenin sayfası
Web uygulaması, yorumları kapalı makalenin sayfasında ziyaretçiye ve oturumlu kullanıcıya yorum formu ve giriş linkleri yerine `Yorumlar kapalı` metnini göstermeli, mevcut yorumları listelemeye devam etmelidir (SHALL).

#### Scenario: AC-comments-061 Kapalı makaleyi okuma
- **GIVEN** bir yorumu olan makale yorumlara kapatılmıştır
- **WHEN** oturumsuz ziyaretçi ve yazar olmayan bir kullanıcı makale sayfasını ayrı ayrı açar
- **THEN** sayfada `Yorumlar kapalı` metni görünür
- **AND** `textarea[placeholder="Yorum yazın..."]` alanı bulunmaz
- **AND** `.article-page` içinde yorum eklemek için `/login` ya da `/register` linki gösteren paragraf bulunmaz
- **AND** `.card:not(.comment-form) .card-block` mevcut yorumun metnini gösterir

#### Scenario: AC-comments-062 Sayfa açıkken kapatılan makaleye yorum
- **GIVEN** bir kullanıcı makale sayfasındayken yazar yorumları kapatmıştır
- **WHEN** kullanıcı yorum alanına `geç kaldım` yazıp `Yorum Gönder` butonuna basar
- **THEN** `.error-messages` listesinde `Yorumlar kapalı` görünür
- **AND** yorum alanında `geç kaldım` metni durur
- **AND** `GET /api/articles/:slug/comments` cevabında bu yorum bulunmaz

### Requirement: Yorumdaki linkler tıklanır
Web uygulaması, yorum metnindeki `http://` ya da `https://` ile başlayan adresleri ve `[metin](adres)` yazımını link olarak göstermelidir (SHALL). `http`, `https`, `mailto` dışında scheme taşıyan adres link olmamalıdır (MUST NOT). `http://` ya da `https://` ile başlamayan çıplak adres kendiliğinden linke dönüşmemelidir (MUST NOT). Çıplak adresin link metni yazıldığı gibi olmalıdır (MUST).

#### Scenario: AC-comments-071 Yazılan adres tıklanır
- **GIVEN** metni `Kaynak: https://example.com/yazi.` olan bir yorum vardır
- **WHEN** oturumsuz ziyaretçi makale sayfasını açar
- **THEN** yorum kartında metni ve `href` değeri `https://example.com/yazi` olan bir link vardır
- **AND** yorum kartında metin `Kaynak: https://example.com/yazi.` olarak okunur ve sondaki nokta linkin dışındadır

#### Scenario: AC-comments-072 Adlandırılmış link
- **GIVEN** metni `[belge](https://example.com/docs) burada` olan bir yorum vardır
- **WHEN** makale sayfası açılır
- **THEN** yorum kartında metni `belge`, `href` değeri `https://example.com/docs` olan bir link vardır
- **AND** yorum kartında metin `belge burada` olarak okunur

#### Scenario: AC-comments-073 Güvensiz adresli link
- **GIVEN** metni `[tıkla](javascript:window.__xss=1) ve [bak](data:text/html,x)` olan bir yorum vardır
- **WHEN** makale sayfası açılır
- **THEN** yorum kartının metin alanında link bulunmaz
- **AND** yorum kartında metin `tıkla ve bak` olarak okunur

#### Scenario: AC-comments-074 Adresin içindeki alt çizgi korunur
- **GIVEN** metni `https://example.com/_ilk_/son_hali ve dosya_adi_son` olan bir yorum vardır
- **WHEN** makale sayfası açılır
- **THEN** yorum kartında metni ve `href` değeri `https://example.com/_ilk_/son_hali` olan bir link vardır
- **AND** yorum kartında `dosya_adi_son` alt çizgileriyle görünür
- **AND** yorum kartında `em` öğesi bulunmaz

#### Scenario: AC-comments-075 Uzun link telefonda taşmaz
- **GIVEN** metni `https://example.com/` adresine boşluksuz 300 karakter eklenerek yazılmış bir yorum vardır
- **WHEN** 360 px genişlikteki ekranda makale sayfası açılır
- **THEN** sayfada yatay kaydırma oluşmaz
- **AND** link yorum kartının içinde kalır

#### Scenario: AC-comments-082 Adres çözülmeden görünür
- **GIVEN** metni `https://example.com/%73ayfa` olan bir yorum vardır
- **WHEN** makale sayfası açılır
- **THEN** yorum kartındaki linkin metni `https://example.com/%73ayfa` olur

### Requirement: Yorumda kalın ve eğik yazı
Web uygulaması, yorum metnindeki `**metin**` ve `__metin__` yazımını kalın, `*metin*` ve `_metin_` yazımını eğik göstermelidir (SHALL). Cevap yorumları da aynı biçimde gösterilmelidir (MUST). Düzenleme alanı metni yazıldığı gibi göstermelidir (MUST).

#### Scenario: AC-comments-076 Kalın ve eğik yazı gönderme
- **GIVEN** giriş yapmış kullanıcı makale sayfasındadır
- **WHEN** yorum alanına `**bir** __iki__ *üç* _dört_` yazıp `Yorum Gönder` butonuna basar
- **THEN** yorum kartında sayfa yenilenmeden `bir` ve `iki` metinli `strong` öğeleri görünür
- **AND** yorum kartında `üç` ve `dört` metinli `em` öğeleri görünür
- **AND** yorum kartında metin `bir iki üç dört` olarak okunur
- **AND** `GET /api/articles/:slug/comments` cevabında yorumun `body` değeri `**bir** __iki__ *üç* _dört_` olur

#### Scenario: AC-comments-077 Düzenlemede yazılan metin görünür
- **GIVEN** yorum sahibinin metni `**eski**` olan bir yorumu vardır ve sahibi makale sayfasındadır
- **WHEN** `Düzenle` düğmesine basar
- **THEN** yorum kartındaki `textarea` değeri `**eski**` olur
- **AND** metin `*yeni*` yapılıp `Kaydet` düğmesine basılınca kartta sayfa yenilenmeden `yeni` metinli bir `em` öğesi görünür

#### Scenario: AC-comments-078 Cevapta biçim
- **GIVEN** bir yoruma `**evet** https://example.com/a` metinli bir cevap yazılmıştır
- **WHEN** makale sayfası açılır
- **THEN** cevap kartında `evet` metinli bir `strong` öğesi vardır
- **AND** cevap kartında `href` değeri `https://example.com/a` olan bir link vardır

### Requirement: Yorumda başka biçim yoktur
Web uygulaması, yorum metninde link, kalın ve eğik dışındaki Markdown yazımlarını biçime çevirmemelidir (SHALL). Yorumda başlık, resim, liste, alıntı, kod, tablo ve üstü çizili öğesi oluşmamalıdır (MUST NOT).

#### Scenario: AC-comments-079 Başlık ve öteki yazımlar düz kalır
- **GIVEN** metni ayrı satırlarda `# Başlık`, `- madde`, `> alıntı`, `~~çizik~~` ve `` `kod` `` olan bir yorum vardır
- **WHEN** makale sayfası açılır
- **THEN** yorum kartında `# Başlık`, `- madde`, `> alıntı`, `~~çizik~~` ve `` `kod` `` metinleri yazıldığı gibi görünür
- **AND** yorum kartının metin alanında `h1`, `ul`, `blockquote`, `del`, `s` ve `code` öğeleri bulunmaz

#### Scenario: AC-comments-080 Resim yazımı resim göstermez
- **GIVEN** metni `![kedi](https://example.com/kedi.png)` olan bir yorum vardır
- **WHEN** makale sayfası açılır
- **THEN** yorum kartının metin alanında `img` öğesi bulunmaz
- **AND** yorum kartında metni `kedi`, `href` değeri `https://example.com/kedi.png` olan bir link vardır

#### Scenario: AC-comments-081 Biçim sayılmayan işaretler
- **GIVEN** metni `2 * 3 * 4, **yarım, \*yıldız\*, www.example.com, notlar.md` olan bir yorum vardır
- **WHEN** makale sayfası açılır
- **THEN** yorum kartında metin `2 * 3 * 4, **yarım, *yıldız*, www.example.com, notlar.md` olarak okunur
- **AND** yorum kartının metin alanında `a`, `strong` ve `em` öğeleri bulunmaz

### Requirement: En çok beğenilen yorumun üstte gösterilmesi
Web uygulaması, makale sayfası açılırken beğenisi olan, gizli olmayan üst düzey yorumlardan en çok beğenileni cevaplarıyla birlikte en üstte, yazarın seçtiği yorum varsa onun hemen altında göstermelidir (SHALL). En çok beğenilen seçili yorumsa başka yorum öne alınmaz. Eşitlikte en yeni yorum seçilmelidir (MUST). Sayfa açıkken beğeni değişse de yorumlar yer değiştirmemelidir (MUST NOT).

#### Scenario: AC-comments-063 En çok beğenilen yorum üsttedir
- **GIVEN** bir makaleye sırayla `eski`, `orta` ve `yeni` yorumları yazılmış, `eski` yorumunu iki, `orta` yorumunu bir kullanıcı beğenmiştir
- **WHEN** oturumsuz ziyaretçi makale sayfasını açar
- **THEN** yorum kartlarının metinleri sırasıyla `eski`, `yeni`, `orta` olur

#### Scenario: AC-comments-064 Eşit beğenide yeni yorum üsttedir
- **GIVEN** bir makaleye sırayla `ilk`, `ikinci` ve `üçüncü` yorumları yazılmış, `ilk` ve `ikinci` yorumlarını birer kullanıcı beğenmiştir
- **WHEN** oturumsuz ziyaretçi makale sayfasını açar
- **THEN** yorum kartlarının metinleri sırasıyla `ikinci`, `üçüncü`, `ilk` olur

#### Scenario: AC-comments-065 Cevaplar üstteki yorumla birlikte taşınır
- **GIVEN** bir makaleye sırayla `ilk` ve `ikinci` yorumları, sonra `ilk` yorumuna `cevap1` ve `cevap2` cevapları yazılmış, `ilk` yorumunu bir kullanıcı beğenmiştir
- **WHEN** oturumsuz ziyaretçi makale sayfasını açar
- **THEN** yorum kartlarının metinleri sırasıyla `ilk`, `cevap1`, `cevap2`, `ikinci` olur

#### Scenario: AC-comments-066 Beğenilen cevap üst yorumundan ayrılmaz
- **GIVEN** bir makaleye sırayla `ilk`, `ikinci` ve `üçüncü` yorumları, sonra `ikinci` yorumuna `cevap` yazılmış, `cevap` metnini iki, `ilk` yorumunu bir kullanıcı beğenmiştir
- **WHEN** oturumsuz ziyaretçi makale sayfasını açar
- **THEN** yorum kartlarının metinleri sırasıyla `ilk`, `üçüncü`, `ikinci`, `cevap` olur

#### Scenario: AC-comments-067 Gizli yorum üste alınmaz
- **GIVEN** bir makaleye sırayla `ilk` ve `ikinci` yorumları yazılmış, `ilk` yorumunu bir kullanıcı beğenmiş, sonra makale yazarı `ilk` yorumunu gizlemiştir
- **WHEN** makale yazarı makale sayfasını açar
- **THEN** yorum kartlarının metinleri sırasıyla `ikinci`, `ilk` olur

#### Scenario: AC-comments-068 Yeni yorum üstteki yorumun altına gelir
- **GIVEN** bir makaleye sırayla `eski` ve `yeni` yorumları yazılmış, `eski` yorumunu bir kullanıcı beğenmiştir ve oturumlu kullanıcı makale sayfasındadır
- **WHEN** yorum alanına `taze` yazıp `Yorum Gönder` butonuna basar
- **THEN** yorum kartlarının metinleri sayfa yenilenmeden sırasıyla `eski`, `taze`, `yeni` olur

#### Scenario: AC-comments-069 Beğenince sıra yenilemeye kadar değişmez
- **GIVEN** bir makaleye sırayla `ilk` ve `ikinci` yorumları yazılmıştır, beğeni yoktur ve başka bir kullanıcı makale sayfasındadır
- **WHEN** `ilk` yorumunu beğenir, beğeninin kaydedildiğini görür ve sonra sayfayı yeniler
- **THEN** yenilemeden önce yorum kartlarının metinleri sırasıyla `ikinci`, `ilk` olur
- **AND** yenilemeden sonra sıra `ilk`, `ikinci` olur

#### Scenario: AC-comments-070 Üst yorumu silinmiş cevap üste alınır
- **GIVEN** bir makaleye `ilk` yorumu, ona `cevap` ve sonra `ikinci` yorumu yazılmış, `cevap` metnini bir kullanıcı beğenmiş ve `ilk` yorumu silinmiştir
- **WHEN** oturumsuz ziyaretçi makale sayfasını açar
- **THEN** yorum kartlarının metinleri sırasıyla `cevap`, `ikinci` olur

### Requirement: Yorum uzunluk sınırı
Sistem, yorum ekleme, cevap yazma ve yorum düzenleme isteklerinde 5000 karakterden uzun `comment.body` için 422 ve `{"errors": {"body": ["is too long (maximum is 5000 characters)"]}}` döndürmeli, yorum oluşturmamalı ve değiştirmemelidir (SHALL). Karakter Unicode code point'tir; boşluk ve satır sonu da sayılır (MUST). Uzun metinde küfür hatası dönmemelidir (MUST NOT).

#### Scenario: AC-comments-083 Tam 5000 karakterlik yorum
- **GIVEN** bir makale vardır ve kullanıcı giriş yapmıştır
- **WHEN** istemci `comment.body` değeri 5000 adet `a` karakteri olan yorum gönderir
- **THEN** HTTP status 201 döner
- **AND** `comment.body` alanı gönderilen 5000 karakterin tamamıdır

#### Scenario: AC-comments-084 5001 karakterlik yorum
- **GIVEN** yorumu olmayan bir makale vardır ve kullanıcı giriş yapmıştır
- **WHEN** istemci `comment.body` değeri 5001 adet `a` karakteri olan yorum gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"body": ["is too long (maximum is 5000 characters)"]}}` olur
- **AND** `GET /api/articles/:slug/comments` cevabında `comments` alanı `[]` olur

#### Scenario: AC-comments-085 Karakterlerin sayılması
- **GIVEN** bir makale vardır ve kullanıcı giriş yapmıştır
- **WHEN** istemci önce 5000 adet `😀` karakterinden oluşan, sonra baştaki bir boşluk, 4999 adet `a` ve sondaki bir satır sonundan oluşan `comment.body` ile iki yorum gönderir
- **THEN** ilk istek HTTP status 201 döner
- **AND** ikinci istek HTTP status 422 döner
- **AND** ikinci gövde `{"errors": {"body": ["is too long (maximum is 5000 characters)"]}}` olur

#### Scenario: AC-comments-086 Cevapta uzunluk sınırı
- **GIVEN** bir makalede bir yorum vardır ve kullanıcı giriş yapmıştır
- **WHEN** kullanıcı bu yoruma önce 5001, sonra 5000 karakterlik cevap gönderir
- **THEN** ilk istek HTTP status 422 döner
- **AND** ilk gövde `{"errors": {"body": ["is too long (maximum is 5000 characters)"]}}` olur
- **AND** ikinci istek HTTP status 201 döner
- **AND** yorum listesinde bu yorumun tek bir cevabı bulunur

#### Scenario: AC-comments-087 Düzenlemede uzunluk sınırı
- **GIVEN** kullanıcının `kısa` metinli, hiç düzenlenmemiş bir yorumu vardır
- **WHEN** yorum sahibi 5001 karakterlik `comment.body` ile `PUT /api/articles/:slug/comments/:id` çağırır
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"body": ["is too long (maximum is 5000 characters)"]}}` olur
- **AND** yorum listesinde yorumun `body` değeri `kısa`, `editedAt` değeri `null` olur
- **AND** aynı yoruma 5000 karakterlik metinle gönderilen `PUT` isteği 200 döner

#### Scenario: AC-comments-088 Hem uzun hem küfürlü metin
- **GIVEN** bir makale vardır ve kullanıcı giriş yapmıştır
- **WHEN** istemci içinde küfür listesindeki bir kelime geçen, 5000 karakterden uzun bir yorum gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"body": ["is too long (maximum is 5000 characters)"]}}` olur

### Requirement: Uzunluk hatasının web uygulamasında gösterilmesi
Web uygulaması, uzunluk sınırı yüzünden reddedilen yorumda, cevapta ya da düzenlemede `.error-messages` listesinde `Metin en fazla 5000 karakter olabilir` göstermeli ve listeyi görünüm alanına getirmelidir (SHALL). Yazılan metnin tamamı, kısaltılmadan alanında kalmalıdır (MUST).

#### Scenario: AC-comments-089 Uzun yorum gönderme
- **GIVEN** giriş yapmış kullanıcı yorumu olmayan bir makalenin sayfasındadır
- **WHEN** yorum alanına 5001 karakter yazıp `Yorum Gönder` butonuna basar
- **THEN** `.error-messages` listesinde `Metin en fazla 5000 karakter olabilir` görünür
- **AND** yorum alanının değeri yazılan 5001 karakterin tamamıdır
- **AND** sayfada `.card:not(.comment-form)` öğesi bulunmaz

#### Scenario: AC-comments-090 Alttaki yoruma uzun cevap
- **GIVEN** on yorumu olan bir makalenin sayfası 360x740 px ekranda açıktır ve kullanıcı giriş yapmıştır
- **WHEN** en alttaki yorumda `Cevapla` düğmesine basar, cevap alanına 5001 karakter yazıp `Cevabı Gönder` butonuna basar
- **THEN** `Metin en fazla 5000 karakter olabilir` yazan `.error-messages` listesi görünüm alanının içindedir
- **AND** cevap alanının değeri yazılan 5001 karakterin tamamıdır

#### Scenario: AC-comments-091 Alttaki yorumu uzun metinle düzenleme
- **GIVEN** on yorumu olan bir makalenin en alttaki yorumunun sahibi sayfayı 360x740 px ekranda açmıştır
- **WHEN** o yorumda `Düzenle` düğmesine basar, metni 5001 karakter yapıp `Kaydet` düğmesine basar
- **THEN** `Metin en fazla 5000 karakter olabilir` yazan `.error-messages` listesi görünüm alanının içindedir
- **AND** düzenleme alanının değeri yazılan 5001 karakterin tamamıdır
- **AND** `GET /api/articles/:slug/comments` cevabında yorumun `body` değeri eskisidir
