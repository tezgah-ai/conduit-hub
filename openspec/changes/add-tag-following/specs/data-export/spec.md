## ADDED Requirements

### Requirement: Takip edilen etiketleri dışa aktarma
Sistem, `GET /api/user/export` cevabında kullanıcının takip ettiği etiketleri `followedTags` dizisinde alfabetik sırayla içermelidir (SHALL).

#### Scenario: AC-data-export-020 Takip edilen etiketler dosyada
- **GIVEN** yeni bir kullanıcı sırayla `b-<benzersiz>` ve `a-<benzersiz>` etiketlerini takip etmiştir
- **WHEN** kullanıcı `GET /api/user/export` çağırır
- **THEN** `followedTags` alanı `["a-<benzersiz>", "b-<benzersiz>"]` olur
