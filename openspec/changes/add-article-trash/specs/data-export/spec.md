## MODIFIED Requirements

### Requirement: Okuma ilerlemesini dışa aktarma
`GET /api/user/export` cevabı, `readingProgress` alanında kullanıcının ilerlemesi `0`'dan büyük olan, silinmemiş bütün makaleleri `{slug, title, progress}` öğeleri olarak içermelidir (SHALL). Başkalarının ilerlemesi bulunmamalıdır (MUST NOT).

#### Scenario: AC-data-export-016 Okuma ilerlemesi
- **GIVEN** yeni bir kullanıcının bir makaledeki ilerlemesi `40` değeridir ve başka bir kullanıcının başka bir makalede ilerlemesi vardır
- **WHEN** ilk kullanıcı `GET /api/user/export` çağırır
- **THEN** `readingProgress` alanı yalnızca `{"slug": <slug>, "title": <title>, "progress": 40}` öğesini içerir

### Requirement: Hesap bilgilerini ve yazılanları dışa aktarma
Sistem, geçerli token'lı `GET /api/user/export` isteğine 200 ile `exportedAt`, `user` (`username`, `email`, `bio`, `image`), `articles` ve `comments` alanlarını döndürmelidir (SHALL). `articles` taslaklar dahil kullanıcının silinmemiş bütün makalelerini, `comments` gizlenenler dahil, silinmemiş makalelerdeki bütün yorumlarını içermelidir (MUST). Şifre, şifre özeti ve token bulunmamalıdır (MUST NOT).

#### Scenario: AC-data-export-001 Hesap bilgileri
- **GIVEN** `bio` ve `image` değerleri dolu yeni bir kullanıcı vardır
- **WHEN** istemci kullanıcının token'ı ile `GET /api/user/export` çağırır
- **THEN** HTTP status 200 döner
- **AND** `user` alanı yalnızca kullanıcının `username`, `email`, `bio` ve `image` değerlerini içeren bir nesnedir
- **AND** `exportedAt` alanı ISO 8601 biçiminde bir zamandır
- **AND** cevap metninde kullanıcının şifresi geçmez
- **AND** cevap metninde kullanıcının token'ı geçmez

#### Scenario: AC-data-export-002 Taslak ve zamanlanmış makaleler dahil
- **GIVEN** kullanıcının etiketli bir yayımlanmış makalesi, bir taslağı ve ileri tarihe zamanlanmış bir makalesi vardır
- **WHEN** kullanıcı `GET /api/user/export` çağırır
- **THEN** `articles` alanında bu üç makale bulunur
- **AND** her makalede `slug`, `title`, `description`, `body`, `tagList`, `draft`, `publishAt`, `commentsClosed`, `createdAt` ve `updatedAt` alanları o makalenin değerleridir

#### Scenario: AC-data-export-003 Gizlenen yorum dahil
- **GIVEN** kullanıcı başka bir yazarın makalesine bir yorum ve bu yoruma bir cevap yazmış, yazar da ilk yorumu gizlemiştir
- **WHEN** kullanıcı `GET /api/user/export` çağırır
- **THEN** `comments` alanında iki yorum da bulunur
- **AND** her yorumda `id`, `body`, `createdAt`, `updatedAt`, `editedAt` ve `hidden` alanları o yorumun değerleridir
- **AND** her yorumun `article` alanı `{"slug": <slug>, "title": <title>}` olur
- **AND** cevabın `parentId` alanı ilk yorumun `id` değeridir
- **AND** ilk yorumun `parentId` alanı `null` olur

### Requirement: Etkileşimleri dışa aktarma
Aynı cevap `favorites`, `readArticles` ve `readLaterArticles` (`{slug, title}`), `following`, `followers` ve `blockedUsers` (username), `notifications` (`type`, `actor`, `article`, `createdAt`, `read`) ile `pinnedArticle` (`{slug, title}` ya da `null`) alanlarını içermelidir (SHALL). Listeler sayfalanmadan, silinen makalelerinkiler dışında bütün kayıtları taşımalı (MUST), dışa aktarma bildirimleri okunmuş yapmamalıdır (MUST NOT).

#### Scenario: AC-data-export-004 Favoriler ve takipler
- **GIVEN** yeni bir kullanıcı `ali`, `veli` kullanıcısının makalesini favorilemiş ve `veli` kullanıcısını takip etmiştir, `ayse` de `ali` kullanıcısını takip etmiştir
- **WHEN** `ali` `GET /api/user/export` çağırır
- **THEN** `favorites` alanı yalnızca `{"slug": <slug>, "title": <title>}` öğesini içerir
- **AND** `following` alanı `["<veli>"]` olur
- **AND** `followers` alanı `["<ayse>"]` olur

#### Scenario: AC-data-export-005 Bildirimler okunmamış kalır
- **GIVEN** yeni bir kullanıcının makalesine başka bir kullanıcı yorum yazmıştır
- **WHEN** kullanıcı `GET /api/user/export` çağırır
- **THEN** `notifications` alanında `type` değeri `comment`, `actor` değeri yorumu yazanın username'i, `read` değeri `false` olan tek öğe bulunur
- **AND** bu öğenin `article` alanı `{"slug": <slug>, "title": <title>}` olur
- **AND** sonraki `GET /api/notifications` cevabında `unreadCount` alanı `1` olur

#### Scenario: AC-data-export-006 Okunan ve sabitlenen makale
- **GIVEN** kullanıcı başka bir yazarın makalesi için `POST /api/articles/:slug/reads` çağırmış ve kendi makalelerinden birini profiline sabitlemiştir
- **WHEN** kullanıcı `GET /api/user/export` çağırır
- **THEN** `readArticles` alanı yalnızca okunan makalenin `slug` ve `title` değerlerini içerir
- **AND** `pinnedArticle` alanı sabitlenen makalenin `slug` ve `title` değerleridir

#### Scenario: AC-data-export-007 Hiç verisi olmayan kullanıcı
- **GIVEN** yeni kayıt olmuş bir kullanıcı vardır
- **WHEN** kullanıcı `GET /api/user/export` çağırır
- **THEN** HTTP status 200 döner
- **AND** `articles`, `comments`, `favorites`, `following`, `followers`, `blockedUsers`, `notifications`, `readArticles` ve `readLaterArticles` alanları `[]` olur
- **AND** `pinnedArticle` alanı `null` olur

#### Scenario: AC-data-export-008 Listeler kesilmez
- **GIVEN** kullanıcının 21 makalesi vardır
- **WHEN** kullanıcı `GET /api/user/export` çağırır
- **THEN** `articles` alanında 21 öğe bulunur

#### Scenario: AC-data-export-014 Okuma listesi
- **GIVEN** yeni bir kullanıcı okuma listesine sırayla `A` ve `B` makalelerini eklemiş, başka bir kullanıcı da `C` makalesini eklemiştir
- **WHEN** ilk kullanıcı `GET /api/user/export` çağırır
- **THEN** `readLaterArticles` alanı sırasıyla `B` ve `A` makalelerinin `{"slug": <slug>, "title": <title>}` öğelerinden oluşur

#### Scenario: AC-data-export-015 Engellenen kullanıcılar
- **GIVEN** yeni `ali` kullanıcısı `veli` kullanıcısını, yeni `ayse` kullanıcısı da `ali` kullanıcısını engellemiştir
- **WHEN** `ali` `GET /api/user/export` çağırır
- **THEN** `blockedUsers` alanı `["<veli>"]` olur
- **AND** cevap metninde `ayse` kullanıcısının username'i geçmez
