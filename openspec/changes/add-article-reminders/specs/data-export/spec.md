## ADDED Requirements

### Requirement: Hatırlatmaları dışa aktarma
Sistem, `GET /api/user/export` cevabında kullanıcının bekleyen hatırlatmalarını `reminders` dizisinde `{remindAt, article: {slug, title}}` öğeleri olarak içermelidir (SHALL). Silinmiş yazıların ve başkalarının hatırlatmaları bulunmamalıdır (MUST NOT).

#### Scenario: AC-data-export-041 Hatırlatmalar dosyada
- **GIVEN** `ali` bir yazıya, `ayse` başka bir yazıya hatırlatma kurmuştur
- **WHEN** `ali` `GET /api/user/export` çağırır
- **THEN** `reminders` alanında tek öğe bulunur
- **AND** öğenin `remindAt` değeri kurulan andır
- **AND** öğenin `article` alanı `{"slug": <slug>, "title": <title>}` olur

#### Scenario: AC-data-export-042 Zamanı gelen hatırlatma bildirim olarak dosyada
- **GIVEN** kullanıcı birkaç saniye sonrasına hatırlatma kurmuştur
- **WHEN** zaman geçince arada başka istek olmadan `GET /api/user/export` çağırır
- **THEN** `notifications` alanında `type` değeri `reminder` olan tek öğe bulunur
- **AND** `reminders` alanı `[]` olur
