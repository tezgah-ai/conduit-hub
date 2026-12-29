## ADDED Requirements

### Requirement: Yazım önerilerini dışa aktarma
`GET /api/user/export` cevabı, `typoSuggestions` alanında kullanıcının gönderdiği, silinmemiş makalelerdeki bütün yazım önerilerini `{original, correction, status, createdAt, article: {slug, title}}` öğeleri olarak içermelidir (SHALL). Başkalarının gönderdiği öneriler bulunmamalıdır (MUST NOT).

#### Scenario: AC-data-export-028 Gönderilen öneriler dosyada bulunur
- **GIVEN** yeni `ali` kullanıcısı `veli` kullanıcısının makalesine bir öneri göndermiş, `ayse` de `ali` kullanıcısının makalesine bir öneri göndermiştir
- **WHEN** `ali` `GET /api/user/export` çağırır
- **THEN** `typoSuggestions` alanında yalnızca `ali` kullanıcısının gönderdiği öneri bulunur
- **AND** bu öğenin `original`, `correction` ve `status` alanları o önerinin değerleridir
- **AND** bu öğenin `article` alanı `{"slug": <slug>, "title": <title>}` olur
