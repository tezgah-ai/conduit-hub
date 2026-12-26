## MODIFIED Requirements

### Requirement: Makale okuma
Sistem, `GET /api/articles/:slug` isteğine oturum istemeden 200 ve Article döndürmeli, `Authorization` header'ı cevabı hataya çevirmemeli, olmayan `slug` için 404 döndürmelidir (SHALL). Taslak makale bunun istisnasıdır ve `drafts` capability'sindeki kurallara göre yalnızca yazarına dönmelidir (MUST).

#### Scenario: AC-articles-011 Oturumsuz okuma
- **GIVEN** `jake` kullanıcısının bir makalesi vardır
- **WHEN** istemci `GET /api/articles/:slug` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 200 döner
- **AND** `article` nesnesi oluşturma cevabındaki `article` nesnesine eşittir

#### Scenario: AC-articles-012 Geçersiz token ile okuma
- **GIVEN** bir makale vardır
- **WHEN** istemci `GET /api/articles/:slug` isteğini `Authorization: Token abc.def.ghi` header'ı ile gönderir
- **THEN** HTTP status 200 döner

#### Scenario: AC-articles-013 Olmayan makale
- **GIVEN** `no-such-article` slug'lı bir makale yoktur
- **WHEN** istemci `GET /api/articles/no-such-article` çağırır
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"article": ["not found"]}}` olur

### Requirement: Makale güncelleme
Sistem, yazarın `PUT /api/articles/:slug` isteğinde yalnızca `article` nesnesinde gönderilen `title`, `description`, `body`, `tagList` ve `draft` alanlarını değiştirmeli ve 200 ile güncel Article döndürmelidir (SHALL). `slug`, başlık değişse de değişmemelidir (MUST NOT). Gönderilen `tagList` eskisinin yerine geçmelidir (MUST). Alan doğrulaması oluşturmadaki kurallarla yapılmalı ve reddedilen istek hiçbir alanı değiştirmemelidir (MUST). `draft` alanı `drafts` capability'sindeki yayımlama kurallarına uymalıdır (MUST).

#### Scenario: AC-articles-014 Yalnızca gönderilen alan değişir
- **GIVEN** `jake` kullanıcısının etiketli bir makalesi vardır
- **WHEN** yazar `PUT /api/articles/:slug` isteğini `{"article": {"body": "yeni gövde"}}` gövdesiyle gönderir
- **THEN** HTTP status 200 döner
- **AND** `article.body` alanı `yeni gövde` olur
- **AND** `article.title`, `article.description` ve `article.tagList` alanları önceki değerleridir
- **AND** `article.createdAt` alanı değişmez
- **AND** `article.updatedAt` alanı önceki `updatedAt` değerinden sonraki bir zamandır

#### Scenario: AC-articles-015 Başlık değişince slug korunur
- **GIVEN** yazarın bir makalesi vardır
- **WHEN** yazar yalnızca yeni bir `title` ile `PUT /api/articles/:slug` çağırır
- **THEN** `article.title` alanı yeni başlık olur
- **AND** `article.slug` alanı değişmez
- **AND** eski `slug` ile `GET /api/articles/:slug` yeni başlığı döner

#### Scenario: AC-articles-016 Etiketleri değiştirme
- **GIVEN** yazarın `["a", "b"]` etiketli bir makalesi vardır
- **WHEN** yazar `PUT /api/articles/:slug` isteğini `{"article": {"tagList": []}}` gövdesiyle gönderir
- **THEN** HTTP status 200 döner
- **AND** `GET /api/articles/:slug` cevabında `article.tagList` alanı `[]` olur

#### Scenario: AC-articles-017 Geçersiz güncelleme kısmen uygulanmaz
- **GIVEN** yazarın bir makalesi vardır
- **WHEN** yazar `PUT /api/articles/:slug` isteğini `{"article": {"body": "yeni", "title": "", "tagList": null}}` gövdesiyle gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"title": ["can't be blank"], "tagList": ["is invalid"]}}` olur
- **AND** `GET /api/articles/:slug` cevabında `article.body` alanı önceki değeridir

### Requirement: Makaleyi yalnızca yazarı değiştirir
Sistem, `PUT` ve `DELETE /api/articles/:slug` isteklerinde token yoksa ya da geçersizse 401, makale yoksa 404, istek yapan yazar değilse 403 döndürmeli ve makaleyi değiştirmemelidir (SHALL). Kontroller bu sırayla ve alan doğrulamasından önce yapılmalıdır (MUST). Taslak makalede yazar olmayan kullanıcıya 403 yerine 404 dönmelidir (MUST).

#### Scenario: AC-articles-019 Başkasının güncellemesi
- **GIVEN** `jake` kullanıcısının bir makalesi vardır ve başka bir kullanıcı giriş yapmıştır
- **WHEN** öteki kullanıcı `PUT /api/articles/:slug` isteğini `{"article": {"title": ""}}` gövdesiyle gönderir
- **THEN** HTTP status 403 döner
- **AND** gövde `{"errors": {"article": ["forbidden"]}}` olur
- **AND** `GET /api/articles/:slug` eski başlığı döner

#### Scenario: AC-articles-020 Başkasının silmesi
- **GIVEN** `jake` kullanıcısının bir makalesi vardır ve başka bir kullanıcı giriş yapmıştır
- **WHEN** öteki kullanıcı `DELETE /api/articles/:slug` çağırır
- **THEN** HTTP status 403 döner
- **AND** gövde `{"errors": {"article": ["forbidden"]}}` olur
- **AND** `GET /api/articles/:slug` 200 döner

#### Scenario: AC-articles-021 Oturumsuz güncelleme
- **GIVEN** bir makale vardır
- **WHEN** istemci `PUT /api/articles/:slug` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is missing"]}}` olur

#### Scenario: AC-articles-022 Oturumsuz silme
- **GIVEN** bir makale vardır
- **WHEN** istemci `DELETE /api/articles/:slug` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 401 döner
- **AND** `GET /api/articles/:slug` 200 döner

#### Scenario: AC-articles-023 Olmayan makaleyi güncelleme
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** `PUT /api/articles/no-such-article` çağırır
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"article": ["not found"]}}` olur

#### Scenario: AC-articles-024 Olmayan makaleyi silme
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** `DELETE /api/articles/no-such-article` çağırır
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"article": ["not found"]}}` olur
