## ADDED Requirements

### Requirement: Makalenin değişmeyen kimliği
Tek makale döndüren `/api/articles` cevapları `article.id` alanında makaleye özgü bir tam sayı vermelidir (SHALL). Değer; yayımlama, zamanlanmış yayım ve başlık değişikliği dahil makale var olduğu sürece değişmemelidir (MUST NOT).

#### Scenario: AC-articles-083 Her makalenin kendi kimliği vardır
- **GIVEN** giriş yapmış yazar `POST /api/articles` ile iki makale oluşturmuştur
- **WHEN** her biri için `GET /api/articles/<slug>` isteği yapılır
- **THEN** her cevabın `article.id` alanı, o makaleyi oluşturan cevaptaki `article.id` ile aynı tam sayıdır
- **AND** iki makalenin `article.id` değerleri birbirinden farklıdır

#### Scenario: AC-articles-084 Yayımlanınca ve başlık değişince kimlik aynı kalır
- **GIVEN** yazarın bir taslağı vardır ve `article.id` ile `article.createdAt` değerleri bilinmektedir
- **WHEN** yazar `PUT /api/articles/<slug>` ile yeni bir başlık ve `draft: false` gönderir
- **THEN** cevaptaki `article.id` öncekiyle aynıdır
- **AND** `article.createdAt` ve `article.slug` öncekinden farklıdır
