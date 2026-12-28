## ADDED Requirements

### Requirement: Seri adını dışa aktarma
`GET /api/user/export` cevabı, `articles` alanındaki her makalede `series` alanını makalenin seri adı ya da serisizse `null` olarak içermelidir (SHALL).

#### Scenario: AC-data-export-019 Seri adı dosyada bulunur
- **GIVEN** kullanıcının `series` değeri `Go dersleri` olan bir makalesi ve serisiz bir makalesi vardır
- **WHEN** kullanıcı `GET /api/user/export` çağırır
- **THEN** ilk makalenin `series` alanı `Go dersleri` olur
- **AND** ikinci makalenin `series` alanı `null` olur
