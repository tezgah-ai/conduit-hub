## ADDED Requirements

### Requirement: Okuma listelerini dışa aktarma
`GET /api/user/export` cevabı, `lists` alanında kullanıcının listelerini ilk açılan başta `{name, articles}` öğeleri olarak içermelidir (SHALL). `articles`, silinmemiş yazıların `{slug, title}` öğelerini son eklenen başta taşımalıdır (MUST). Başkalarının listeleri bulunmamalıdır (MUST NOT).

#### Scenario: AC-data-export-025 Listeler dosyada bulunur
- **GIVEN** yeni bir kullanıcının içinde sırayla eklenmiş `A` ve `B` yazıları olan `Tatil` listesi ve boş `İş` listesi vardır, başka bir kullanıcının da bir listesi vardır
- **WHEN** ilk kullanıcı `GET /api/user/export` çağırır
- **THEN** `lists` alanı sırasıyla `Tatil` ve `İş` adlı iki öğeden oluşur
- **AND** `Tatil` öğesinin `articles` alanı sırasıyla `B` ve `A` yazılarının `{"slug": <slug>, "title": <title>}` öğeleridir
- **AND** `İş` öğesinin `articles` alanı `[]` olur
