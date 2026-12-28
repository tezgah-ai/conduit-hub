## MODIFIED Requirements

### Requirement: Eski makale adresleri
Sistem, makalenin eski bir `slug` değeriyle gelen `/api/articles/:slug` ve alt adres isteklerini güncel `slug` ile gelmiş gibi yanıtlamalı, makale cevabında güncel `slug` değerini döndürmelidir (SHALL). Eski `slug` başka makaleye verilmemelidir (MUST NOT). Silinen makalenin `slug` değerleri kalıcı silmeye kadar ayrılmış kalmalıdır (MUST).

#### Scenario: AC-articles-061 Eski adres başka makaleye verilmez
- **GIVEN** bir makalenin başlığı `Eski <benzersiz ek>` iken değiştirilmiştir
- **WHEN** giriş yapmış bir kullanıcı `Eski <benzersiz ek>` başlığıyla yeni bir makale oluşturur
- **THEN** yeni makalenin `slug` değeri ilk makalenin eski `slug` değerinden farklıdır
- **AND** eski `slug` ile `GET /api/articles/:slug` ilk makaleyi döner

#### Scenario: AC-articles-062 Eski başlığa geri dönme
- **GIVEN** yazarın makalesinin başlığı bir kez değiştirilmiştir
- **WHEN** yazar `title` değerini yeniden ilk başlık yapar
- **THEN** `article.slug` alanı makalenin ilk `slug` değeri olur
- **AND** ara `slug` ile `GET /api/articles/:slug` 200 döner
- **AND** bu cevapta `article.slug` alanı ilk `slug` değeridir

#### Scenario: AC-articles-063 Eski adresle işlem yapma
- **GIVEN** yorumlu bir makalenin başlığı değiştirilmiştir
- **WHEN** yazar eski `slug` ile yorumları okur, makaleyi favorilerine ekler ve `body` alanını günceller
- **THEN** `GET /api/articles/:slug/comments` aynı yorumları döner
- **AND** `POST /api/articles/:slug/favorite` 200 ve güncel `slug` döner
- **AND** `PUT /api/articles/:slug` 200 ve güncel `slug` döner

#### Scenario: AC-articles-064 Silinen makalenin adresleri
- **GIVEN** yazarın başlığı değiştirilmiş bir makalesi vardır
- **WHEN** yazar eski `slug` ile `DELETE /api/articles/:slug` çağırır
- **THEN** HTTP status 204 döner
- **AND** eski `slug` ile `GET /api/articles/:slug` 404 döner
- **AND** son `slug` ile `GET /api/articles/:slug` 404 döner

#### Scenario: AC-articles-065 Taslağın eski adresi başkasına kapalıdır
- **GIVEN** yazarın başlığı değiştirilmiş bir taslağı vardır
- **WHEN** istemci eski `slug` ile `GET /api/articles/:slug` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"article": ["not found"]}}` olur
