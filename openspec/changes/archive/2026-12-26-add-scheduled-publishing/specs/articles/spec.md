## MODIFIED Requirements

### Requirement: Makale güncelleme
Sistem, yazarın `PUT /api/articles/:slug` isteğinde yalnızca `article` nesnesinde gönderilen `title`, `description`, `body`, `tagList`, `draft` ve `publishAt` alanlarını değiştirmeli ve 200 ile güncel Article döndürmelidir (SHALL). `slug`, başlık değişse de değişmemelidir (MUST NOT). Gönderilen `tagList` eskisinin yerine geçmelidir (MUST). Alan doğrulaması oluşturmadaki kurallarla yapılmalı ve reddedilen istek hiçbir alanı değiştirmemelidir (MUST).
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
