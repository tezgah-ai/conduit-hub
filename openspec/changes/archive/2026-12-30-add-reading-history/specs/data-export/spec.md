## ADDED Requirements

### Requirement: Okuma geçmişini dışa aktarma
`GET /api/user/export` cevabı, `readingHistory` alanında silinmemiş yazıların geçmiş kayıtlarını `{slug, title, readAt}` öğeleri olarak son okunan başta, geçmiş ayarını da `keepReadingHistory` boolean alanında içermelidir (SHALL). Başkalarının geçmişi bulunmamalıdır (MUST NOT).

#### Scenario: AC-data-export-033 Okuma geçmişi dosyada bulunur
- **GIVEN** yeni `ali` kullanıcısı sırayla `A` ve `B` yazılarını okumuş, sonra geçmiş tutmayı kapatmış, başka bir kullanıcı da `C` yazısını okumuştur
- **WHEN** `ali` `GET /api/user/export` çağırır
- **THEN** `readingHistory` alanı sırasıyla `B` ve `A` yazılarının `slug`, `title` ve `readAt` değerlerini taşıyan iki öğeden oluşur
- **AND** `keepReadingHistory` alanı `false` olur
