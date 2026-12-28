## ADDED Requirements

### Requirement: Dışa aktarmada bildirim tercihleri
`GET /api/user/export` cevabı, kullanıcının bildirim tercihlerini en üst düzeydeki `notificationPreferences` nesnesinde altı boolean alanla içermelidir (SHALL).

#### Scenario: AC-data-export-021 Tercihler dışa aktarılır
- **GIVEN** kullanıcı yalnızca `favorite` türünü kapatmıştır
- **WHEN** kullanıcı `GET /api/user/export` çağırır
- **THEN** `notificationPreferences.favorite` alanı `false` olur
- **AND** `follow`, `comment`, `reply`, `mention` ve `article` alanları `true` olur
