# comment-moderation Specification

## Purpose

Makale yazarının, makalesinin altındaki yorumları API ve web uygulaması üzerinden gizleyip yeniden açmasını ve gizli yorumları kimin göreceğini tanımlar.

## Requirements

### Requirement: Yorumu gizleme ve yeniden açma
Sistem, makalenin yazarının `POST /api/articles/:slug/comments/:id/hide` isteğiyle yorumu gizlemeli, aynı adrese `DELETE` isteğiyle yeniden açmalı ve iki durumda da 200 ile güncel Comment döndürmelidir (SHALL). Tekrarlanan istek aynı sonucu vermelidir (MUST). Gizleme ve açma yorumun `body`, `createdAt` ve `updatedAt` değerlerini değiştirmemelidir (MUST NOT). Cevaptaki `author.following` istek yapan kullanıcıya göre dönmelidir (MUST).

#### Scenario: AC-comment-moderation-001 Yazar yorumu gizler
- **GIVEN** yazarın makalesinde başka bir kullanıcının yorumu vardır ve yazar yorum sahibini takip eder
- **WHEN** yazar `POST /api/articles/:slug/comments/:id/hide` çağırır
- **THEN** HTTP status 200 döner
- **AND** `comment.hidden` alanı `true` olur
- **AND** `comment.id`, `comment.body`, `comment.createdAt` ve `comment.updatedAt` oluşturma cevabındaki değerlerle aynıdır
- **AND** `comment.author.following` alanı `true` olur

#### Scenario: AC-comment-moderation-002 Gizli yorumu tekrar gizleme
- **GIVEN** yazar bir yorumu gizlemiştir
- **WHEN** yazar aynı `POST .../hide` isteğini tekrar gönderir
- **THEN** HTTP status 200 döner
- **AND** `comment.hidden` alanı `true` olur

#### Scenario: AC-comment-moderation-003 Yazar yorumu yeniden açar
- **GIVEN** yazar bir yorumu gizlemiştir
- **WHEN** yazar `DELETE /api/articles/:slug/comments/:id/hide` çağırır
- **THEN** HTTP status 200 döner
- **AND** `comment.hidden` alanı `false` olur
- **AND** oturumsuz `GET /api/articles/:slug/comments` cevabında yorum bulunur

#### Scenario: AC-comment-moderation-004 Gizli olmayan yorumu açma
- **GIVEN** yazarın makalesinde gizli olmayan bir yorum vardır
- **WHEN** yazar `DELETE /api/articles/:slug/comments/:id/hide` çağırır
- **THEN** HTTP status 200 döner
- **AND** `comment.hidden` alanı `false` olur

### Requirement: Gizleme isteklerinin kontrolleri
Sistem, `POST` ve `DELETE /api/articles/:slug/comments/:id/hide` isteklerinde token yoksa ya da geçersizse 401, makale yoksa 404, o makalede bu `id` ile yorum yoksa 404, istek yapan makalenin yazarı değilse 403 döndürmeli ve yorumun gizlilik durumunu değiştirmemelidir (SHALL). Kontroller bu sırayla yapılmalıdır (MUST).

#### Scenario: AC-comment-moderation-005 Oturumsuz gizleme ve açma
- **GIVEN** bir makalede gizli olmayan bir yorum vardır
- **WHEN** istemci `Authorization` header'ı olmadan `.../hide` adresine `POST` ve `DELETE` gönderir
- **THEN** iki istek de HTTP status 401 döner
- **AND** iki cevabın gövdesi `{"errors": {"token": ["is missing"]}}` olur
- **AND** oturumsuz yorum listesinde yorum durur

#### Scenario: AC-comment-moderation-006 Yorum sahibi gizleyemez ve açamaz
- **GIVEN** yazarın gizlediği bir yorum vardır ve yorum sahibi makalenin yazarı değildir
- **WHEN** yorum sahibi `.../hide` adresine `POST` ve `DELETE` gönderir
- **THEN** iki istek de HTTP status 403 döner
- **AND** iki cevabın gövdesi `{"errors": {"comment": ["forbidden"]}}` olur
- **AND** yorum gizli kalır

#### Scenario: AC-comment-moderation-007 Başka kullanıcı gizleyemez
- **GIVEN** bir yorum vardır ve ne makalenin yazarı ne de yorumun sahibi olan bir kullanıcı giriş yapmıştır
- **WHEN** bu kullanıcı `POST .../hide` çağırır
- **THEN** HTTP status 403 döner
- **AND** gövde `{"errors": {"comment": ["forbidden"]}}` olur
- **AND** oturumsuz yorum listesinde yorum durur

#### Scenario: AC-comment-moderation-008 Olmayan makale
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** `POST /api/articles/no-such-article/comments/1/hide` çağırır
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"article": ["not found"]}}` olur

#### Scenario: AC-comment-moderation-009 Olmayan yorum
- **GIVEN** bir makale vardır ve makalenin yazarı olmayan bir kullanıcı giriş yapmıştır
- **WHEN** kullanıcı var olmayan bir sayısal `id` ve `abc` için `POST .../hide` çağırır
- **THEN** iki istek de HTTP status 404 döner
- **AND** iki cevabın gövdesi `{"errors": {"comment": ["not found"]}}` olur

#### Scenario: AC-comment-moderation-010 Başka makalenin yorum id'si
- **GIVEN** yazarın A ve B makaleleri ve A makalesinde bir yorum vardır
- **WHEN** yazar bu yorumun `id` değeriyle B makalesi için `POST .../hide` çağırır
- **THEN** HTTP status 404 döner
- **AND** A makalesinin oturumsuz yorum listesinde yorum durur

### Requirement: Comment cevabında hidden alanı
Sistem, bütün Comment cevaplarında boolean `hidden` alanını döndürmelidir (SHALL). Yeni yorum ve bu işten önce eklenmiş yorum gizli olmamalıdır (MUST NOT).

#### Scenario: AC-comment-moderation-011 Yeni yorum açıktır
- **GIVEN** bir makale vardır ve kullanıcı giriş yapmıştır
- **WHEN** kullanıcı yorum ekler
- **THEN** `comment.hidden` alanı `false` olur
- **AND** `GET /api/articles/:slug/comments` cevabında yorumun `hidden` alanı `false` olur

### Requirement: Makale sayfasında yorum moderasyonu
Web uygulaması, makale sayfasında makalenin yazarına her açık yorumda `Gizle`, her gizli yorumda `Göster` düğmesini göstermeli ve düğme sayfa yenilenmeden çalışmalıdır (SHALL). Başkasına bu düğmeler gösterilmemelidir (MUST NOT). Gizli yorum, onu görebilenlere yorum kartında `Gizli` yazısıyla gösterilmelidir (MUST). API isteği reddederse hata `.error-messages` listesinde Türkçe gösterilmelidir (MUST).

#### Scenario: AC-comment-moderation-018 Yazar yorumu sayfadan gizler
- **GIVEN** makale yazarı, başka bir kullanıcının açık yorumu olan makale sayfasındadır
- **WHEN** yorum kartındaki `Gizle` düğmesine basar
- **THEN** yorum kartında sayfa yenilenmeden `Gizli` yazısı görünür
- **AND** yorum kartında `Gizle` yerine `Göster` düğmesi görünür
- **AND** oturumsuz `GET /api/articles/:slug/comments` cevabında yorum bulunmaz

#### Scenario: AC-comment-moderation-019 Yazar yorumu sayfadan açar
- **GIVEN** makale yazarı, gizli bir yorumu olan makalenin sayfasını açmıştır
- **WHEN** yorum kartındaki `Göster` düğmesine basar
- **THEN** `Gizli` yazısı sayfa yenilenmeden kalkar
- **AND** yorum kartında `Göster` yerine `Gizle` düğmesi görünür
- **AND** oturumsuz `GET /api/articles/:slug/comments` cevabında yorum bulunur

#### Scenario: AC-comment-moderation-020 Yorum sahibi gizli yorumunu sayfada görür
- **GIVEN** bir kullanıcının yorumu makale yazarı tarafından gizlenmiştir
- **WHEN** yorum sahibi makale sayfasını açar
- **THEN** yorum kartında yorum metni ve `Gizli` yazısı görünür
- **AND** sayfada `Gizle` ya da `Göster` düğmesi bulunmaz

#### Scenario: AC-comment-moderation-021 Ziyaretçi sayfada gizli yorumu ve düğmeleri görmez
- **GIVEN** bir makalede bir açık ve bir gizli yorum vardır
- **WHEN** oturumsuz ziyaretçi makale sayfasını açar
- **THEN** yalnızca açık yorumun kartı görünür
- **AND** sayfada `Gizle` ya da `Göster` düğmesi bulunmaz

#### Scenario: AC-comment-moderation-022 Gizleme hatası
- **GIVEN** makale yazarı makale sayfasındayken yorum sahibi yorumunu silmiştir
- **WHEN** yazar sayfayı yenilemeden o yorumun `Gizle` düğmesine basar
- **THEN** `.error-messages` listesinde `Yorum bulunamadı` görünür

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
