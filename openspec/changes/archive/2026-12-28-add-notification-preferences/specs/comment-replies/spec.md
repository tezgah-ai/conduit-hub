## MODIFIED Requirements

### Requirement: Cevap bildirimi
Sistem, başkasının yorumuna cevap yazıldığında yorumun sahibine `reply` türünde bildirim oluşturmalıdır (SHALL). Engel ve bildirim tercihi kuralları istisnadır. Yorum sahibi makalenin yazarıysa ve `comment` açıksa yalnızca `comment` oluşmalıdır (MUST). Aynı cevap için `mention` ancak öteki geçerli türler kapalıysa oluşabilir (MUST). Yorum sahibi 10 etiket sınırına sayılmamalıdır (MUST NOT). Cevap silinince bildirimi de silinmelidir (MUST).

#### Scenario: AC-comment-replies-012 Yorum sahibine cevap bildirimi
- **GIVEN** üçüncü bir yazarın makalesinde yeni `ali` kullanıcısının yorumu vardır
- **WHEN** `veli` bu yoruma cevap yazar ve `ali` `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `1` olur
- **AND** `notifications[0].type` alanı `reply` olur
- **AND** `notifications[0].actor.username` alanı `<veli>` olur
- **AND** `notifications[0].article` alanı `{"slug": <slug>, "title": <title>}` olur

#### Scenario: AC-comment-replies-013 Cevapta yorum sahibi etiketlenir
- **GIVEN** üçüncü bir yazarın makalesinde yeni `ali` kullanıcısının yorumu vardır
- **WHEN** `veli` bu yoruma `@<ali> haklısın` metinli cevap yazar
- **THEN** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `1` olur
- **AND** bu bildirimin `type` alanı `reply` olur

#### Scenario: AC-comment-replies-014 Makale yazarının yorumuna ve kendi yorumuna cevap
- **GIVEN** yeni bir yazar kendi makalesine yorum yazmıştır ve yeni `veli` kullanıcısı da aynı makaleye yorum yazmıştır
- **WHEN** `veli` yazarın yorumuna ve kendi yorumuna birer cevap yazar
- **THEN** yazarın `GET /api/notifications` cevabında `reply` türünde bildirim bulunmaz
- **AND** yazarın `notificationsCount` değeri `3` olur ve üçünün `type` alanı `comment` olur
- **AND** `veli` kullanıcısının `notificationsCount` değeri `0` olur

#### Scenario: AC-comment-replies-015 Cevap silinince bildirim silinir
- **GIVEN** `veli`, yeni `ali` kullanıcısının yorumuna cevap yazmıştır
- **WHEN** `veli` cevabını siler
- **THEN** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur
