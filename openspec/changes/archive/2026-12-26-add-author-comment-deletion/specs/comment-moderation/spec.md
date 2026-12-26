## REMOVED Requirements

### Requirement: Gizli yorumun görünürlüğü
**Reason**: Makale yazarı artık gizli yorumu silebiliyor; `AC-comment-moderation-017` başlığı ve gereksinim metni yanlış kalıyor.
**Migration**: Senaryolar aynı ID'lerle "Gizli yorumu görme ve silme" gereksinimine taşındı.

## ADDED Requirements

### Requirement: Gizli yorumu görme ve silme
Sistem, gizli yorumu `GET /api/articles/:slug/comments` cevabında yalnızca makalenin yazarına ve yorumun sahibine döndürmelidir (SHALL). Öteki kullanıcılara, ziyaretçiye ve geçersiz token taşıyan isteğe döndürmemelidir (MUST NOT). Gizli yorumu hem sahibi hem makalenin yazarı silebilmelidir (MUST).

#### Scenario: AC-comment-moderation-012 Ziyaretçi gizli yorumu görmez
- **GIVEN** bir makalede `açık` ve `gizli` metinli iki yorum vardır ve yazar `gizli` yorumunu gizlemiştir
- **WHEN** istemci yorumları `Authorization` header'ı olmadan ve geçersiz token ile ister
- **THEN** iki istek de HTTP status 200 döner
- **AND** iki cevapta da `body` değerleri yalnızca `açık` olur

#### Scenario: AC-comment-moderation-013 Başka kullanıcı gizli yorumu görmez
- **GIVEN** bir yorum gizlenmiştir ve ne makalenin yazarı ne de yorumun sahibi olan bir kullanıcı giriş yapmıştır
- **WHEN** bu kullanıcı `GET /api/articles/:slug/comments` çağırır
- **THEN** `comments` dizisinde bu yorum bulunmaz

#### Scenario: AC-comment-moderation-014 Makale yazarı gizli yorumu görür
- **GIVEN** yazar başka bir kullanıcının yorumunu gizlemiştir
- **WHEN** yazar `GET /api/articles/:slug/comments` çağırır
- **THEN** `comments` dizisinde bu yorum bulunur
- **AND** yorumun `hidden` alanı `true` olur

#### Scenario: AC-comment-moderation-015 Yorum sahibi gizli yorumunu görür
- **GIVEN** bir kullanıcının yorumu makale yazarı tarafından gizlenmiştir
- **WHEN** yorum sahibi `GET /api/articles/:slug/comments` çağırır
- **THEN** `comments` dizisinde bu yorum bulunur
- **AND** yorumun `hidden` alanı `true` olur

#### Scenario: AC-comment-moderation-016 Sahibi gizli yorumu siler
- **GIVEN** bir kullanıcının yorumu makale yazarı tarafından gizlenmiştir
- **WHEN** yorum sahibi `DELETE /api/articles/:slug/comments/:id` çağırır
- **THEN** HTTP status 204 döner
- **AND** yazarın yorum listesinde bu `id` bulunmaz

#### Scenario: AC-comment-moderation-017 Yazar gizli yorumu siler
- **GIVEN** yazar başka bir kullanıcının yorumunu gizlemiştir
- **WHEN** yazar `DELETE /api/articles/:slug/comments/:id` çağırır
- **THEN** HTTP status 204 döner
- **AND** yorum sahibinin yorum listesinde bu `id` bulunmaz
