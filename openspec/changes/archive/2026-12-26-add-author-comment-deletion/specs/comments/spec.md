## ADDED Requirements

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

## MODIFIED Requirements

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
