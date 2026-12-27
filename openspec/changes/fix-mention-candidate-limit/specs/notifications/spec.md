## MODIFIED Requirements

### Requirement: Etiket bildiriminin sınırları
Sistem, bir yorum için aynı kullanıcıya en çok bir bildirim oluşturmalı ve yorumu yazana etiket bildirimi oluşturmamalıdır (MUST). Makalenin yazarı etiketlendiğinde yalnızca `comment` bildirimi oluşmalıdır (MUST). Metinde geçiş sırasıyla en çok 10 farklı kullanıcıya etiket bildirimi oluşmalıdır (SHALL). Yorumu yazan ve makalenin yazarı bu sayıya girmez. Öndeki eşleşmeyen etiketler sonrakileri düşürmemelidir (MUST NOT).

#### Scenario: AC-notifications-040 Aynı yorumda tekrarlanan etiket
- **GIVEN** yazarın yayımlanmış bir makalesi ve `ali` kullanıcısı vardır
- **WHEN** üçüncü bir kullanıcı `@<ali> @<ali>` metinli yorum yazar ve `ali` `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `1` olur

#### Scenario: AC-notifications-041 Kendini etiketleme
- **GIVEN** yazarın yayımlanmış bir makalesi ve `ali` kullanıcısı vardır
- **WHEN** `ali` `not: @<ali>` metinli yorum yazar ve `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `0` olur

#### Scenario: AC-notifications-042 Makale yazarını etiketleme
- **GIVEN** yeni bir yazarın yayımlanmış bir makalesi vardır
- **WHEN** başka bir kullanıcı `@<yazar>` metinli yorum yazar ve yazar `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `1` olur
- **AND** `notifications[0].type` alanı `comment` olur

#### Scenario: AC-notifications-043 On kişi sınırı
- **GIVEN** yazarın yayımlanmış bir makalesi ve 11 ayrı kullanıcı vardır
- **WHEN** başka bir kullanıcı 11 kullanıcının hepsini sırayla etiketleyen bir yorum yazar
- **THEN** HTTP status 201 döner
- **AND** ilk 10 kullanıcının her birinin `notificationsCount` değeri `1` olur
- **AND** on birinci kullanıcının `notificationsCount` değeri `0` olur

#### Scenario: AC-notifications-071 Çok sayıda eşleşmeyen etiketten sonraki etiket
- **GIVEN** yazarın yayımlanmış bir makalesi ve `ali` kullanıcısı vardır
- **WHEN** üçüncü bir kullanıcı, boşlukla ayrılmış 110 farklı eşleşmeyen etiketin (`@x1` … `@x110`, her birinin hemen ardında 97 nokta) sonunda `@<ali>` geçen bir yorum yazar
- **THEN** HTTP status 201 döner
- **AND** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `1` olur
