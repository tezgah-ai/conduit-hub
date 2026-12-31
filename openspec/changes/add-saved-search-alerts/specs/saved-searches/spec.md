## MODIFIED Requirements

### Requirement: Kayıtlı aramaları dışa aktarma
`GET /api/user/export` cevabı, en üst düzeydeki `savedSearches` alanında kullanıcının kayıtlı aramalarını ilk kaydedilen başta `{name, q, period, sort, notify}` öğeleri olarak içermelidir (SHALL). Başkalarının aramaları bulunmamalıdır (MUST NOT).

#### Scenario: AC-saved-searches-011 Kayıtlı aramalar dosyada bulunur
- **GIVEN** yeni `ali` kullanıcısı sırayla `B` (`q` `golang`, `period` `week`, `sort` `favorites`) ve `A` (`q` `rust`) aramalarını kaydetmiş, yeni `veli` kullanıcısının araması yoktur
- **WHEN** ikisi de `GET /api/user/export` çağırır
- **THEN** `ali` cevabındaki `savedSearches` alanı `[{"name": "B", "q": "golang", "period": "week", "sort": "favorites", "notify": false}, {"name": "A", "q": "rust", "period": null, "sort": null, "notify": false}]` olur
- **AND** `veli` cevabındaki `savedSearches` alanı `[]` olur
