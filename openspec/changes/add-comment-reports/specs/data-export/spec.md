## ADDED Requirements

### Requirement: Yorum şikâyetlerini dışa aktarma
`GET /api/user/export` cevabı, `commentReports` alanında kullanıcının gönderdiği, silinmemiş makalelerdeki bütün şikâyetleri `{commentId, reason, article: {slug, title}}` öğeleri olarak içermelidir (SHALL). Yorum metni ve başkalarının şikâyetleri bulunmamalıdır (MUST NOT).

#### Scenario: AC-data-export-024 Gönderilen şikâyetler dosyada bulunur
- **GIVEN** yeni `ali` kullanıcısı `veli` kullanıcısının bir yorumunu `insult` nedeniyle şikâyet etmiş, `ayse` de başka bir yorumu şikâyet etmiştir
- **WHEN** `ali` `GET /api/user/export` çağırır
- **THEN** `commentReports` alanı yalnızca `{"commentId": <id>, "reason": "insult", "article": {"slug": <slug>, "title": <title>}}` öğesini içerir
- **AND** cevap metninde şikâyet edilen yorumun metni geçmez
