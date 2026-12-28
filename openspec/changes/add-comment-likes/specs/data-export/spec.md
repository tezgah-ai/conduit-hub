## ADDED Requirements

### Requirement: Yorum beğenilerini dışa aktarma
`GET /api/user/export` cevabı, `likedComments` alanında kullanıcının beğendiği, silinmemiş makalelerdeki bütün yorumları `{id, article: {slug, title}}` öğeleri olarak içermelidir (SHALL). Yorum metni ve başkalarının beğenileri bulunmamalıdır (MUST NOT).

#### Scenario: AC-data-export-018 Beğenilen yorumlar
- **GIVEN** yeni `ali` kullanıcısı `veli` kullanıcısının bir yorumunu beğenmiş, `ayse` de başka bir yorumu beğenmiştir
- **WHEN** `ali` `GET /api/user/export` çağırır
- **THEN** `likedComments` alanı yalnızca `{"id": <id>, "article": {"slug": <slug>, "title": <title>}}` öğesini içerir
- **AND** cevap metninde beğenilen yorumun metni geçmez
