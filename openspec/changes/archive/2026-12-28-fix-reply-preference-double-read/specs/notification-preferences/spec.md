## MODIFIED Requirements

### Requirement: Yorumda açık kalan bildirim türü
Sistem, bir yorum bir kişi için birden çok türe uyuyorsa `comment`, `reply`, `mention` sırasındaki ilk açık türde tek bildirim oluşturmalıdır (SHALL). Uyan türlerin hepsi kapalıysa bildirim oluşmamalıdır (MUST NOT). Tercih cevap yazılırken değişse de `comment` ve `reply` kararları aynı `comment` değerinden verilmelidir (MUST).

#### Scenario: AC-notification-preferences-008 Yorum kapalıyken makale yazarı etiketlenir
- **GIVEN** yazar `comment` türünü kapatmıştır, `mention` türü açıktır
- **WHEN** başka bir kullanıcı yazarın makalesine `@<yazar>` metinli yorum yazar ve yazar `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `1` olur
- **AND** `notifications[0].type` alanı `mention` olur

#### Scenario: AC-notification-preferences-009 Cevap kapalıyken yorum sahibi etiketlenir
- **GIVEN** `ali` `reply` türünü kapatmıştır, `mention` türü açıktır ve üçüncü bir yazarın makalesinde yorumu vardır
- **WHEN** `veli` bu yoruma `@<ali> haklısın` metinli cevap yazar ve `ali` `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `1` olur
- **AND** `notifications[0].type` alanı `mention` olur

#### Scenario: AC-notification-preferences-014 Yorum kapalıyken makale yazarının yorumuna cevap
- **GIVEN** yeni bir yazar `comment` türünü kapatmıştır, `reply` ve `mention` türleri açıktır ve kendi makalesinde yorumu vardır
- **WHEN** `veli` bu yoruma `@<yazar> haklısın` metinli cevap yazar ve yazar `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `1` olur
- **AND** `notifications[0].type` alanı `reply` olur
