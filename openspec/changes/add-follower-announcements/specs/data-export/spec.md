## MODIFIED Requirements

### Requirement: Dışa aktarmada bildirim tercihleri
`GET /api/user/export` cevabı, kullanıcının bildirim tercihlerini en üst düzeydeki `notificationPreferences` nesnesinde yedi boolean alanla içermelidir (SHALL).

#### Scenario: AC-data-export-021 Tercihler dışa aktarılır
- **GIVEN** kullanıcı yalnızca `favorite` türünü kapatmıştır
- **WHEN** kullanıcı `GET /api/user/export` çağırır
- **THEN** `notificationPreferences.favorite` alanı `false` olur
- **AND** `follow`, `comment`, `reply`, `mention`, `article` ve `announcement` alanları `true` olur

## ADDED Requirements

### Requirement: Duyuruları dışa aktarma
`GET /api/user/export` cevabı, en üst düzeydeki `announcements` alanında kullanıcının silinmemiş bütün duyurularını `{body, createdAt}` öğeleri olarak, en yeni başta içermelidir (SHALL). Başkalarının duyuru metinleri cevapta bulunmamalıdır (MUST NOT).

#### Scenario: AC-data-export-032 Duyurular dosyada bulunur
- **GIVEN** yeni `ali` kullanıcısının bir duyurusu vardır, takip ettiği `ayse` kullanıcısı da duyuru yayımlamıştır
- **WHEN** `ali` `GET /api/user/export` çağırır
- **THEN** `announcements` alanında yalnızca `ali` kullanıcısının duyurusu `body` ve `createdAt` alanlarıyla bulunur
- **AND** cevap metninde `ayse` kullanıcısının duyuru metni geçmez
