## ADDED Requirements

### Requirement: Gönderilen yazı önerilerini dışa aktarma
`GET /api/user/export` cevabı, `recommendations` alanında kullanıcının gönderdiği, silinmemiş makalelerdeki bütün yazı önerilerini `{recipient, note, createdAt, article: {slug, title}}` öğeleri olarak, en eski başta içermelidir (SHALL). Başkalarının gönderdiği öneriler bu alanda bulunmamalıdır (MUST NOT).

#### Scenario: AC-data-export-035 Gönderilen yazı önerileri dosyada bulunur
- **GIVEN** `ali` bir makaleyi takipçisi `veli` için `Oku` notuyla önermiş, `veli` de takipçisi `ali` için başka bir öneri göndermiştir
- **WHEN** `ali` `GET /api/user/export` çağırır
- **THEN** `recommendations` alanında tek öğe bulunur
- **AND** öğenin `recipient` değeri `<veli>`, `note` değeri `Oku` olur
- **AND** öğenin `article` alanı `{"slug": <slug>, "title": <title>}` olur

## MODIFIED Requirements

### Requirement: Dışa aktarmada bildirim tercihleri
`GET /api/user/export` cevabı, kullanıcının bildirim tercihlerini en üst düzeydeki `notificationPreferences` nesnesinde sekiz boolean alanla içermelidir (SHALL).

#### Scenario: AC-data-export-021 Tercihler dışa aktarılır
- **GIVEN** kullanıcı yalnızca `favorite` türünü kapatmıştır
- **WHEN** kullanıcı `GET /api/user/export` çağırır
- **THEN** `notificationPreferences.favorite` alanı `false` olur
- **AND** `follow`, `comment`, `reply`, `mention`, `article`, `announcement` ve `recommendation` alanları `true` olur
