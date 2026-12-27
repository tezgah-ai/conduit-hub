## MODIFIED Requirements

### Requirement: Yorum ekleme
Sistem, geçerli token taşıyan ve `comment` nesnesinde `body` bulunan `POST /api/articles/:slug/comments` isteğiyle yorum oluşturmalı ve 201 ile Comment döndürmelidir (SHALL). Yorumları kapalı makale ve makale yazarının engellediği kullanıcı bunun istisnasıdır.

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
