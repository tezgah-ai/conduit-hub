## ADDED Requirements

### Requirement: İçerik uyarısını dışa aktarma
`GET /api/user/export` cevabı, `articles` alanındaki her makalede `contentWarning` alanını makalenin uyarı metni ya da uyarısızsa `null` olarak içermelidir (SHALL).

#### Scenario: AC-data-export-034 Uyarı dosyada bulunur
- **GIVEN** kullanıcının biri uyarılı, biri uyarısız iki makalesi vardır
- **WHEN** kullanıcı `GET /api/user/export` çağırır
- **THEN** uyarılı makalenin `contentWarning` değeri uyarı metnidir
- **AND** öteki makalenin `contentWarning` değeri `null` olur
