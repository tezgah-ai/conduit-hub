## MODIFIED Requirements

### Requirement: Yorumları okuma
Sistem, `GET /api/articles/:slug/comments` isteğine oturum istemeden 200 ile yalnızca o makalenin isteği yapanın görebildiği yorumlarını `comments` dizisinde, en yeniden eskiye sıralı döndürmeli, `Authorization` header'ı cevabı hataya çevirmemeli, olmayan makale için 404 döndürmelidir (SHALL). Gizli olmayan yorumu herkes, gizli yorumu yalnızca makalenin yazarı ve yorumun sahibi görebilmelidir (MUST).

#### Scenario: AC-comments-007 Oturumsuz listeleme ve sıra
- **GIVEN** bir makaleye sırayla `ilk` ve `ikinci` yorumları eklenmiştir ve başka bir makaleye `öteki` yorumu eklenmiştir
- **WHEN** istemci ilk makale için `GET /api/articles/:slug/comments` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 200 döner
- **AND** `comments` dizisindeki `body` değerleri sırasıyla `ikinci`, `ilk` olur
- **AND** dizinin her öğesi o yorumun oluşturma cevabındaki `comment` nesnesine eşittir

#### Scenario: AC-comments-008 Yorumsuz makale
- **GIVEN** yorumu olmayan bir makale vardır
- **WHEN** istemci `GET /api/articles/:slug/comments` çağırır
- **THEN** HTTP status 200 döner
- **AND** gövde `{"comments": []}` olur

#### Scenario: AC-comments-009 Geçersiz token ile okuma
- **GIVEN** bir makale vardır
- **WHEN** istemci `GET /api/articles/:slug/comments` isteğini `Authorization: Token abc.def.ghi` header'ı ile gönderir
- **THEN** HTTP status 200 döner

#### Scenario: AC-comments-010 Olmayan makalenin yorumları
- **GIVEN** `no-such-article` slug'lı bir makale yoktur
- **WHEN** istemci `GET /api/articles/no-such-article/comments` çağırır
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"article": ["not found"]}}` olur

### Requirement: Makale sayfasında yorumları gösterme
Web uygulaması, `/article/:slug` sayfasında oturum istemeden makalenin, ziyaretçinin ya da kullanıcının görebildiği yorumlarını en yeniden eskiye göstermelidir (SHALL). Her yorum `.card` içinde, metni `.card-block` içinde, sahibinin username'i ve `.comment-author-img` avatarı ile gösterilmelidir (MUST). Yorum metni düz metin olarak gösterilmeli, içindeki HTML çalıştırılmamalıdır (MUST NOT).

#### Scenario: AC-comments-019 Ziyaretçi yorumları görür
- **GIVEN** bir makalede `jake` kullanıcısının `image` değeri olmadan eklediği bir yorum vardır
- **WHEN** oturumsuz ziyaretçi `/article/<slug>` adresini açar
- **THEN** `.card:not(.comment-form) .card-block` yorum metnini gösterir
- **AND** yorum kartında `jake` username'i görünür
- **AND** `.comment-author-img` öğesinin `src` değeri `default-avatar.svg` içerir

#### Scenario: AC-comments-020 Yorumdaki HTML çalışmaz
- **GIVEN** metni `<img src="x" onerror="window.__xss = 1">` olan bir yorum vardır
- **WHEN** makale sayfası açılır
- **THEN** yorum kartında bu metin yazıldığı gibi görünür
- **AND** `window.__xss` tanımsız kalır
