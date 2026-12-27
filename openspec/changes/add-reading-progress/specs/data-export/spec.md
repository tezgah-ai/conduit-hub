## ADDED Requirements

### Requirement: Okuma ilerlemesini dışa aktarma
`GET /api/user/export` cevabı, `readingProgress` alanında kullanıcının ilerlemesi `0`'dan büyük olan bütün makaleleri `{slug, title, progress}` öğeleri olarak içermelidir (SHALL). Başkalarının ilerlemesi bulunmamalıdır (MUST NOT).

#### Scenario: AC-data-export-016 Okuma ilerlemesi
- **GIVEN** yeni bir kullanıcının bir makaledeki ilerlemesi `40` değeridir ve başka bir kullanıcının başka bir makalede ilerlemesi vardır
- **WHEN** ilk kullanıcı `GET /api/user/export` çağırır
- **THEN** `readingProgress` alanı yalnızca `{"slug": <slug>, "title": <title>, "progress": 40}` öğesini içerir
