## ADDED Requirements

### Requirement: Susturulan etiketleri dışa aktarma
Sistem, `GET /api/user/export` cevabında kullanıcının susturduğu etiketleri `mutedTags` dizisinde alfabetik sırayla içermelidir (SHALL).

#### Scenario: AC-data-export-026 Susturulan etiketler dosyada
- **GIVEN** yeni bir kullanıcı sırayla `b-<benzersiz>` ve `a-<benzersiz>` etiketlerini susturmuştur
- **WHEN** kullanıcı `GET /api/user/export` çağırır
- **THEN** `mutedTags` alanı `["a-<benzersiz>", "b-<benzersiz>"]` olur
