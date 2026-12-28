## MODIFIED Requirements

### Requirement: Makale silinince yorumların silinmesi
Sistem, silinen makalenin yorumlarını okunamaz yapmalıdır (SHALL). Yorumlar yalnızca makale kalıcı olarak silindiğinde silinmelidir (MUST).

#### Scenario: AC-comments-018 Yorumlu makaleyi silme
- **GIVEN** yazarın, başka bir kullanıcının yorum yaptığı bir makalesi vardır
- **WHEN** yazar `DELETE /api/articles/:slug` çağırır
- **THEN** HTTP status 204 döner
- **AND** `GET /api/articles/:slug/comments` 404 döner
