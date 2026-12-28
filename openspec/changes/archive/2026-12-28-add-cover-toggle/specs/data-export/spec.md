## ADDED Requirements

### Requirement: Kapak tercihini dışa aktarma
`GET /api/user/export` cevabı, kullanıcının kapak tercihini en üst düzeydeki `hideCovers` alanında `true` ya da `false` olarak içermelidir (SHALL).

#### Scenario: AC-data-export-017 Kapak tercihi dosyada bulunur
- **GIVEN** kullanıcı `hideCovers` değerini `true` olarak kaydetmiştir
- **WHEN** kullanıcı `GET /api/user/export` çağırır
- **THEN** HTTP status 200 döner
- **AND** `hideCovers` alanı `true` olur
