## ADDED Requirements

### Requirement: Sessize alınan yazarları dışa aktarma
Sistem, `GET /api/user/export` cevabında kullanıcının sessize aldığı yazarların username'lerini `mutedAuthors` dizisinde alfabetik sırayla içermelidir (SHALL).

#### Scenario: AC-data-export-039 Sessize alınan yazarlar dosyada
- **GIVEN** yeni `ali` kullanıcısı önce adı `b`, sonra adı `a` ile başlayan iki yazarı sessize almıştır
- **WHEN** `ali` ve `a` yazarı `GET /api/user/export` çağırır
- **THEN** `ali` cevabında `mutedAuthors` alanı `["<a>", "<b>"]` olur
- **AND** `a` yazarının cevabında `mutedAuthors` alanı `[]` olur
