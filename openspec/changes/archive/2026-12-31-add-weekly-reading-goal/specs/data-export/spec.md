## ADDED Requirements

### Requirement: Okuma hedefini dışa aktarma
`GET /api/user/export` cevabı, en üst düzeydeki `weeklyReadingGoal` alanında kullanıcının haftalık okuma hedefini, hedef yoksa `null` olarak içermelidir (SHALL).

#### Scenario: AC-data-export-036 Hedef dosyada bulunur
- **GIVEN** yeni `ali` kullanıcısının hedefi `5` değeridir, yeni `ayse` kullanıcısının hedefi yoktur
- **WHEN** ikisi de `GET /api/user/export` çağırır
- **THEN** `ali` cevabında `weeklyReadingGoal` `5` olur
- **AND** `ayse` cevabında `weeklyReadingGoal` `null` olur
