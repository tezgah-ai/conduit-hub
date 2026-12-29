## ADDED Requirements

### Requirement: Yazı notlarını dışa aktarma
`GET /api/user/export` cevabı, `articleNotes` alanında kullanıcının silinmemiş makalelerdeki bütün notlarını `{slug, title, body}` öğeleri olarak makalenin `slug` sırasıyla içermelidir (SHALL). Başkalarının notları bulunmamalıdır (MUST NOT).

#### Scenario: AC-data-export-029 Notlar dosyada bulunur
- **GIVEN** yeni `ali` kullanıcısının bir makalede notu vardır, `ayse` kullanıcısının da `ali` kullanıcısının makalesinde notu vardır
- **WHEN** `ali` `GET /api/user/export` çağırır
- **THEN** `articleNotes` alanı yalnızca `{"slug": <slug>, "title": <title>, "body": <metin>}` öğesini içerir
- **AND** cevap metninde `ayse` kullanıcısının not metni geçmez
