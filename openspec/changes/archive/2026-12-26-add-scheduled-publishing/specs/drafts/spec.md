## MODIFIED Requirements

### Requirement: Taslak oluşturma ve draft alanı
Sistem, `POST /api/articles` isteğinde isteğe bağlı boolean `draft` alanını kabul etmeli, alan gönderilmezse ve makale `publishAt` ile zamanlanmıyorsa makaleyi yayımlamalı ve Article döndüren bütün cevaplarda (liste öğeleri dahil) `draft` alanını taşımalıdır (SHALL). Boolean olmayan `draft` (`null` dahil) 422 `is invalid` almalıdır (MUST). Taslak, yayımlanan makaleyle aynı alan doğrulamasından geçmelidir (MUST). `drafts` değeri makale `slug`'ı olarak kullanılmamalıdır (MUST NOT).

#### Scenario: AC-drafts-001 Taslak oluşturma
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** istemci `draft` değeri `true` olan geçerli bir `POST /api/articles` isteği gönderir
- **THEN** HTTP status 201 döner
- **AND** `article.draft` alanı `true` olur

#### Scenario: AC-drafts-002 draft gönderilmeyen makale yayımlanır
- **GIVEN** yeni bir kullanıcı giriş yapmıştır
- **WHEN** istemci `draft` alanı olmayan geçerli bir `POST /api/articles` isteği gönderir
- **THEN** HTTP status 201 döner
- **AND** `article.draft` alanı `false` olur
- **AND** `GET /api/articles?author=<username>` cevabında `articlesCount` alanı `1` olur

#### Scenario: AC-drafts-003 draft false ile oluşturma
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** istemci `draft` değeri `false` olan geçerli bir `POST /api/articles` isteği gönderir
- **THEN** HTTP status 201 döner
- **AND** `article.draft` alanı `false` olur

#### Scenario: AC-drafts-004 Geçersiz draft değeri
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** istemci `draft` değeri `"true"` ya da `null` olan, öteki alanları geçerli bir `POST /api/articles` isteği gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"draft": ["is invalid"]}}` olur

#### Scenario: AC-drafts-005 Boş alanlı taslak reddedilir
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** istemci `{"article": {"draft": true}}` gövdesiyle `POST /api/articles` çağırır
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"title": ["can't be blank"], "description": ["can't be blank"], "body": ["can't be blank"]}}` olur

#### Scenario: AC-drafts-006 Liste ve akış öğeleri draft alanını taşır
- **GIVEN** kullanıcının takip ettiği yeni bir yazarın yayımlanmış tek bir makalesi vardır
- **WHEN** istemci kullanıcının token'ı ile `GET /api/articles?author=<yazar>` ve `GET /api/articles/feed` çağırır
- **THEN** iki cevapta da `articles[0].draft` alanı `false` olur

#### Scenario: AC-drafts-007 drafts slug'ı ayrılmıştır
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** istemci `title` değeri `Drafts` olan geçerli bir `POST /api/articles` isteği gönderir
- **THEN** HTTP status 201 döner
- **AND** `article.slug` alanı `drafts` değerinden farklıdır
