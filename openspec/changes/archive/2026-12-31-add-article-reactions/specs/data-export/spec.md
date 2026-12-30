## ADDED Requirements

### Requirement: Yazı tepkilerini dışa aktarma
`GET /api/user/export` cevabı, `reactions` alanında kullanıcının silinmemiş makalelere verdiği bütün tepkileri `{type, article: {slug, title}}` öğeleri olarak içermelidir (SHALL). Başkalarının tepkileri bu alanda bulunmamalıdır (MUST NOT).

#### Scenario: AC-data-export-037 Tepkiler dosyada bulunur
- **GIVEN** `ali`, `veli` kullanıcısının makalesine `moved` tepkisi, `ayse` de aynı makaleye `funny` tepkisi vermiştir
- **WHEN** `ali` `GET /api/user/export` çağırır
- **THEN** `reactions` alanında tek öğe bulunur
- **AND** öğenin `type` değeri `moved` olur
- **AND** öğenin `article` alanı `{"slug": <slug>, "title": <title>}` olur
