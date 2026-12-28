## ADDED Requirements

### Requirement: Gizleme sürerken silinen yorum
Sistem, `POST` ya da `DELETE .../comments/:id/hide` işlenirken yorum silinirse sunucu hatası döndürmemelidir (MUST NOT). Cevap, istek silmeden önce tamamlanmış gibi 200 ya da yorum yokmuş gibi 404 `{"errors": {"comment": ["not found"]}}` olmalıdır (SHALL). Bu, yorum sahibinin hesabı silindiği için silinen yorumda da geçerlidir (MUST).

#### Scenario: AC-comment-moderation-023 Gizleme ve açma sırasında yorum silinir
- **GIVEN** yazarın makalesinde başka bir kullanıcının iki yorumu vardır
- **WHEN** yazar birinci yorum için `.../hide` adresine `POST` ya da `DELETE` gönderirken yorum sahibi aynı anda o yorumu siler
- **THEN** yazarın isteği HTTP status 200 ya da 404 döner
- **AND** 404 döndüğünde gövde `{"errors": {"comment": ["not found"]}}` olur
- **AND** silme isteği HTTP status 204 döner
- **AND** sonraki yorum listesinde birinci yorum bulunmaz
- **AND** ikinci yorum aynı `body` ve `hidden` değerleriyle listede durur

#### Scenario: AC-comment-moderation-024 Gizleme ve açma sırasında yorum sahibinin hesabı silinir
- **GIVEN** yazarın makalesinde başka bir kullanıcının yorumu vardır
- **WHEN** yazar bu yorum için `.../hide` adresine `POST` ya da `DELETE` gönderirken yorum sahibi aynı anda hesabını siler
- **THEN** yazarın isteği HTTP status 200 ya da 404 döner
- **AND** 404 döndüğünde gövde `{"errors": {"comment": ["not found"]}}` olur
- **AND** hesap silme isteği HTTP status 204 döner
- **AND** sonraki yorum listesinde bu yorum bulunmaz
