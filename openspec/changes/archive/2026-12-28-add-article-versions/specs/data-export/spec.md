## ADDED Requirements

### Requirement: Eski sürümleri dışa aktarma
`GET /api/user/export` cevabı, `articles` alanındaki her makalede `versions` alanını o makalenin eski sürümleri (`savedAt`, `title`, `description`, `body`, `tagList`) olarak, en yeni önce içermelidir (SHALL). Eski sürümü olmayan makalede alan boş dizi olmalıdır (MUST).

#### Scenario: AC-data-export-022 Eski sürümler dosyada bulunur
- **GIVEN** kullanıcının `body` değeri `birinci` iken `ikinci` yapılmış bir makalesi ve hiç güncellenmemiş bir makalesi vardır
- **WHEN** kullanıcı `GET /api/user/export` çağırır
- **THEN** ilk makalenin `versions` alanında `body` değeri `birinci` olan tek öğe bulunur
- **AND** bu öğede `savedAt`, `title`, `description` ve `tagList` alanları vardır
- **AND** ikinci makalenin `versions` alanı `[]` olur
