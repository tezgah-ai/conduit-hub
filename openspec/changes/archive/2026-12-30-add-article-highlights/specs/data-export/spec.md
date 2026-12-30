## ADDED Requirements

### Requirement: Saklanan cümleleri dışa aktarma
`GET /api/user/export` cevabı, `highlights` alanında kullanıcının silinmemiş makalelerde sakladığı bütün cümleleri `{slug, title, text}` öğeleri olarak, makalenin `slug` ve sonra saklanma sırasıyla içermelidir (SHALL). Başkalarının sakladıkları bulunmamalıdır (MUST NOT).

#### Scenario: AC-data-export-031 Saklanan cümleler dosyada bulunur
- **GIVEN** yeni `ali` kullanıcısı bir makaleden cümle saklamış, yazar sonra cümleyi gövdeden çıkarmış, `ayse` de başka bir cümle saklamıştır
- **WHEN** `ali` `GET /api/user/export` çağırır
- **THEN** `highlights` alanı yalnızca `{"slug": <slug>, "title": <title>, "text": <cümle>}` öğesini içerir
- **AND** cevap metninde `ayse` kullanıcısının sakladığı cümle geçmez
