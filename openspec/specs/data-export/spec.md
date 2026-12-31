# data-export Specification

## Purpose

Giriş yapmış kullanıcının sitede kendisiyle ilgili tutulan verileri API ve `/settings` sayfası üzerinden tek bir JSON dosyası olarak almasını tanımlar.

## Requirements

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

### Requirement: Dışa aktarma yalnızca sahibine aittir
Sistem, `GET /api/user/export` isteğinde token yoksa ya da geçersizse veya hesabı silinmişse 401 döndürmelidir (SHALL). Hesap veriler okunurken silinirse de cevap 401 olmalı, yarım veriyle 200 ya da sunucu hatası dönmemelidir (MUST). Cevap başkalarının e-postasını, taslaklarını, makale gövdelerini ve yorum metinlerini içermemelidir (MUST NOT).

#### Scenario: AC-data-export-009 Başkasının içeriği bulunmaz
- **GIVEN** `veli` kullanıcısının bir taslağı ve yayımlanmış bir makalesi vardır, `ali` bu makaleyi favorilemiş ve `veli` de `ali` kullanıcısının makalesine yorum yazmıştır
- **WHEN** `ali` `GET /api/user/export` çağırır
- **THEN** cevap metninde `veli` kullanıcısının e-postası geçmez
- **AND** cevap metninde `veli` kullanıcısının taslağının başlığı geçmez
- **AND** cevap metninde `veli` kullanıcısının makale gövdesi geçmez
- **AND** cevap metninde `veli` kullanıcısının yorum metni geçmez

#### Scenario: AC-data-export-010 Token'sız ve geçersiz token'lı istek
- **GIVEN** API çalışıyor
- **WHEN** istemci `GET /api/user/export` isteğini önce `Authorization` header'ı olmadan, sonra `Authorization: Token abc.def.ghi` ile gönderir
- **THEN** iki cevapta da HTTP status 401 döner
- **AND** ilk gövde `{"errors": {"token": ["is missing"]}}` olur
- **AND** ikinci gövde `{"errors": {"token": ["is invalid"]}}` olur

#### Scenario: AC-data-export-011 Silinen hesabın token'ı
- **GIVEN** kullanıcı hesabını silmiştir
- **WHEN** istemci eski token ile `GET /api/user/export` çağırır
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is invalid"]}}` olur

#### Scenario: AC-data-export-023 Dışa aktarma sırasında hesap silinir
- **GIVEN** yeni bir kullanıcının bir makalesi ve bu makalede bir yorumu vardır
- **WHEN** kullanıcı `GET /api/user/export` çağırırken aynı anda hesabını siler
- **THEN** dışa aktarma isteği HTTP status 200 ya da 401 döner
- **AND** 200 döndüğünde `articles` ve `comments` alanlarında makale ile yorum bulunur
- **AND** 401 döndüğünde gövde `{"errors": {"token": ["is invalid"]}}` olur
- **AND** hesap silme isteği HTTP status 204 döner

### Requirement: Ayarlar sayfasından veri indirme
Web uygulaması, `/settings` sayfasında `Verilerimi İndir` butonu sunmalı ve basılınca dışa aktarma cevabını `conduit-verilerim.json` adlı dosya olarak indirmelidir (SHALL). İstek başarısızsa dosya inmemeli ve `.error-messages` listesinde `İstek tamamlanamadı` görünmelidir (MUST).

#### Scenario: AC-data-export-012 Dosyayı indirme
- **GIVEN** makalesi olan `jake` kullanıcısı `/settings` sayfasındadır
- **WHEN** `Verilerimi İndir` butonuna basar
- **THEN** `conduit-verilerim.json` adlı bir dosya iner
- **AND** dosya, `user.username` değeri `jake` olan geçerli bir JSON'dur
- **AND** dosyanın `articles` alanında makalenin başlığı bulunur
- **AND** adres `/settings` olarak kalır

#### Scenario: AC-data-export-013 İndirme başarısız olur
- **GIVEN** kullanıcı `/settings` sayfasındadır ve `GET /api/user/export` isteği 500 döner
- **WHEN** `Verilerimi İndir` butonuna basar
- **THEN** `.error-messages` listesinde `İstek tamamlanamadı` görünür
- **AND** dosya inmez
- **AND** `Verilerimi İndir` butonu yeniden basılabilir durumdadır

### Requirement: Okuma ilerlemesini dışa aktarma
`GET /api/user/export` cevabı, `readingProgress` alanında kullanıcının ilerlemesi `0`'dan büyük olan, silinmemiş bütün makaleleri `{slug, title, progress}` öğeleri olarak içermelidir (SHALL). Başkalarının ilerlemesi bulunmamalıdır (MUST NOT).

#### Scenario: AC-data-export-016 Okuma ilerlemesi
- **GIVEN** yeni bir kullanıcının bir makaledeki ilerlemesi `40` değeridir ve başka bir kullanıcının başka bir makalede ilerlemesi vardır
- **WHEN** ilk kullanıcı `GET /api/user/export` çağırır
- **THEN** `readingProgress` alanı yalnızca `{"slug": <slug>, "title": <title>, "progress": 40}` öğesini içerir

### Requirement: Kapak tercihini dışa aktarma
`GET /api/user/export` cevabı, kullanıcının kapak tercihini en üst düzeydeki `hideCovers` alanında `true` ya da `false` olarak içermelidir (SHALL).

#### Scenario: AC-data-export-017 Kapak tercihi dosyada bulunur
- **GIVEN** kullanıcı `hideCovers` değerini `true` olarak kaydetmiştir
- **WHEN** kullanıcı `GET /api/user/export` çağırır
- **THEN** HTTP status 200 döner
- **AND** `hideCovers` alanı `true` olur

### Requirement: Yorum beğenilerini dışa aktarma
`GET /api/user/export` cevabı, `likedComments` alanında kullanıcının beğendiği, silinmemiş makalelerdeki bütün yorumları `{id, article: {slug, title}}` öğeleri olarak içermelidir (SHALL). Yorum metni ve başkalarının beğenileri bulunmamalıdır (MUST NOT).

#### Scenario: AC-data-export-018 Beğenilen yorumlar
- **GIVEN** yeni `ali` kullanıcısı `veli` kullanıcısının bir yorumunu beğenmiş, `ayse` de başka bir yorumu beğenmiştir
- **WHEN** `ali` `GET /api/user/export` çağırır
- **THEN** `likedComments` alanı yalnızca `{"id": <id>, "article": {"slug": <slug>, "title": <title>}}` öğesini içerir
- **AND** cevap metninde beğenilen yorumun metni geçmez

### Requirement: Seri adını dışa aktarma
`GET /api/user/export` cevabı, `articles` alanındaki her makalede `series` alanını makalenin seri adı ya da serisizse `null` olarak içermelidir (SHALL).

#### Scenario: AC-data-export-019 Seri adı dosyada bulunur
- **GIVEN** kullanıcının `series` değeri `Go dersleri` olan bir makalesi ve serisiz bir makalesi vardır
- **WHEN** kullanıcı `GET /api/user/export` çağırır
- **THEN** ilk makalenin `series` alanı `Go dersleri` olur
- **AND** ikinci makalenin `series` alanı `null` olur

### Requirement: Eski sürümleri dışa aktarma
`GET /api/user/export` cevabı, `articles` alanındaki her makalede `versions` alanını o makalenin eski sürümleri (`savedAt`, `title`, `description`, `body`, `tagList`) olarak, en yeni önce içermelidir (SHALL). Eski sürümü olmayan makalede alan boş dizi olmalıdır (MUST).

#### Scenario: AC-data-export-022 Eski sürümler dosyada bulunur
- **GIVEN** kullanıcının `body` değeri `birinci` iken `ikinci` yapılmış bir makalesi ve hiç güncellenmemiş bir makalesi vardır
- **WHEN** kullanıcı `GET /api/user/export` çağırır
- **THEN** ilk makalenin `versions` alanında `body` değeri `birinci` olan tek öğe bulunur
- **AND** bu öğede `savedAt`, `title`, `description` ve `tagList` alanları vardır
- **AND** ikinci makalenin `versions` alanı `[]` olur

### Requirement: Takip edilen etiketleri dışa aktarma
Sistem, `GET /api/user/export` cevabında kullanıcının takip ettiği etiketleri `followedTags` dizisinde alfabetik sırayla içermelidir (SHALL).

#### Scenario: AC-data-export-020 Takip edilen etiketler dosyada
- **GIVEN** yeni bir kullanıcı sırayla `b-<benzersiz>` ve `a-<benzersiz>` etiketlerini takip etmiştir
- **WHEN** kullanıcı `GET /api/user/export` çağırır
- **THEN** `followedTags` alanı `["a-<benzersiz>", "b-<benzersiz>"]` olur

### Requirement: Dışa aktarmada bildirim tercihleri
`GET /api/user/export` cevabı, kullanıcının bildirim tercihlerini en üst düzeydeki `notificationPreferences` nesnesinde, `goal` dahil dokuz boolean alanla içermelidir (SHALL).

#### Scenario: AC-data-export-021 Tercihler dışa aktarılır
- **GIVEN** kullanıcı yalnızca `favorite` türünü kapatmıştır
- **WHEN** kullanıcı `GET /api/user/export` çağırır
- **THEN** `notificationPreferences.favorite` alanı `false` olur
- **AND** `follow`, `comment`, `reply`, `mention`, `article`, `announcement`, `recommendation` ve `goal` alanları `true` olur

### Requirement: Okuma listelerini dışa aktarma
`GET /api/user/export` cevabı, `lists` alanında kullanıcının listelerini ilk açılan başta `{name, articles}` öğeleri olarak içermelidir (SHALL). `articles`, silinmemiş yazıların `{slug, title}` öğelerini son eklenen başta taşımalıdır (MUST). Başkalarının listeleri bulunmamalıdır (MUST NOT).

#### Scenario: AC-data-export-025 Listeler dosyada bulunur
- **GIVEN** yeni bir kullanıcının içinde sırayla eklenmiş `A` ve `B` yazıları olan `Tatil` listesi ve boş `İş` listesi vardır, başka bir kullanıcının da bir listesi vardır
- **WHEN** ilk kullanıcı `GET /api/user/export` çağırır
- **THEN** `lists` alanı sırasıyla `Tatil` ve `İş` adlı iki öğeden oluşur
- **AND** `Tatil` öğesinin `articles` alanı sırasıyla `B` ve `A` yazılarının `{"slug": <slug>, "title": <title>}` öğeleridir
- **AND** `İş` öğesinin `articles` alanı `[]` olur

### Requirement: Yorum şikâyetlerini dışa aktarma
`GET /api/user/export` cevabı, `commentReports` alanında kullanıcının gönderdiği, silinmemiş makalelerdeki bütün şikâyetleri `{commentId, reason, article: {slug, title}}` öğeleri olarak içermelidir (SHALL). Yorum metni ve başkalarının şikâyetleri bulunmamalıdır (MUST NOT).

#### Scenario: AC-data-export-024 Gönderilen şikâyetler dosyada bulunur
- **GIVEN** yeni `ali` kullanıcısı `veli` kullanıcısının bir yorumunu `insult` nedeniyle şikâyet etmiş, `ayse` de başka bir yorumu şikâyet etmiştir
- **WHEN** `ali` `GET /api/user/export` çağırır
- **THEN** `commentReports` alanı yalnızca `{"commentId": <id>, "reason": "insult", "article": {"slug": <slug>, "title": <title>}}` öğesini içerir
- **AND** cevap metninde şikâyet edilen yorumun metni geçmez

### Requirement: Susturulan etiketleri dışa aktarma
Sistem, `GET /api/user/export` cevabında kullanıcının susturduğu etiketleri `mutedTags` dizisinde alfabetik sırayla içermelidir (SHALL).

#### Scenario: AC-data-export-026 Susturulan etiketler dosyada
- **GIVEN** yeni bir kullanıcı sırayla `b-<benzersiz>` ve `a-<benzersiz>` etiketlerini susturmuştur
- **WHEN** kullanıcı `GET /api/user/export` çağırır
- **THEN** `mutedTags` alanı `["a-<benzersiz>", "b-<benzersiz>"]` olur

### Requirement: Yazı notlarını dışa aktarma
`GET /api/user/export` cevabı, `articleNotes` alanında kullanıcının silinmemiş makalelerdeki bütün notlarını `{slug, title, body}` öğeleri olarak makalenin `slug` sırasıyla içermelidir (SHALL). Başkalarının notları bulunmamalıdır (MUST NOT).

#### Scenario: AC-data-export-029 Notlar dosyada bulunur
- **GIVEN** yeni `ali` kullanıcısının bir makalede notu vardır, `ayse` kullanıcısının da `ali` kullanıcısının makalesinde notu vardır
- **WHEN** `ali` `GET /api/user/export` çağırır
- **THEN** `articleNotes` alanı yalnızca `{"slug": <slug>, "title": <title>, "body": <metin>}` öğesini içerir
- **AND** cevap metninde `ayse` kullanıcısının not metni geçmez

### Requirement: Anketleri ve oyları dışa aktarma
`GET /api/user/export` cevabı, `articles` alanındaki her makalede `poll` alanını `{question, options}` ya da `null` olarak, `pollVotes` alanında da kullanıcının silinmemiş makalelerdeki oylarını `{question, option, article: {slug, title}}` olarak içermelidir (SHALL). Başkalarının oyları bulunmamalıdır (MUST NOT).

#### Scenario: AC-data-export-027 Anket ve oy dosyada bulunur
- **GIVEN** yeni `ali` kullanıcısının `Go`, `Rust` seçenekli anketli bir makalesi vardır ve `ali`, `veli` kullanıcısının anketinde `Evet` seçeneğine oy vermiştir
- **WHEN** `ali` `GET /api/user/export` çağırır
- **THEN** `ali` makalesinin `poll.options` alanı `["Go", "Rust"]` olur
- **AND** `pollVotes` alanı yalnızca `veli` anketinin sorusunu, `Evet` seçeneğini ve makalenin `slug` ile `title` değerlerini içeren tek öğedir

### Requirement: Yazım önerilerini dışa aktarma
`GET /api/user/export` cevabı, `typoSuggestions` alanında kullanıcının gönderdiği, silinmemiş makalelerdeki bütün yazım önerilerini `{original, correction, status, createdAt, article: {slug, title}}` öğeleri olarak içermelidir (SHALL). Başkalarının gönderdiği öneriler bulunmamalıdır (MUST NOT).

#### Scenario: AC-data-export-028 Gönderilen öneriler dosyada bulunur
- **GIVEN** yeni `ali` kullanıcısı `veli` kullanıcısının makalesine bir öneri göndermiş, `ayse` de `ali` kullanıcısının makalesine bir öneri göndermiştir
- **WHEN** `ali` `GET /api/user/export` çağırır
- **THEN** `typoSuggestions` alanında yalnızca `ali` kullanıcısının gönderdiği öneri bulunur
- **AND** bu öğenin `original`, `correction` ve `status` alanları o önerinin değerleridir
- **AND** bu öğenin `article` alanı `{"slug": <slug>, "title": <title>}` olur

### Requirement: Yazı kaynaklarını dışa aktarma
`GET /api/user/export` cevabında `articles` alanındaki her makale, kaynaklarını kayıtlı sırayla `sources` dizisinde (`name`, `url`) taşımalıdır (SHALL).

#### Scenario: AC-data-export-030 Kaynaklar dışa aktarılır
- **GIVEN** kullanıcının iki kaynaklı bir makalesi ve kaynaksız bir makalesi vardır
- **WHEN** kullanıcı `GET /api/user/export` çağırır
- **THEN** ilk makalenin `sources` dizisi iki kaynağın `name` ve `url` değerlerini kayıtlı sırayla içerir
- **AND** ikinci makalenin `sources` değeri boş bir dizidir

### Requirement: Saklanan cümleleri dışa aktarma
`GET /api/user/export` cevabı, `highlights` alanında kullanıcının silinmemiş makalelerde sakladığı bütün cümleleri `{slug, title, text}` öğeleri olarak, makalenin `slug` ve sonra saklanma sırasıyla içermelidir (SHALL). Başkalarının sakladıkları bulunmamalıdır (MUST NOT).

#### Scenario: AC-data-export-031 Saklanan cümleler dosyada bulunur
- **GIVEN** yeni `ali` kullanıcısı bir makaleden cümle saklamış, yazar sonra cümleyi gövdeden çıkarmış, `ayse` de başka bir cümle saklamıştır
- **WHEN** `ali` `GET /api/user/export` çağırır
- **THEN** `highlights` alanı yalnızca `{"slug": <slug>, "title": <title>, "text": <cümle>}` öğesini içerir
- **AND** cevap metninde `ayse` kullanıcısının sakladığı cümle geçmez

### Requirement: Duyuruları dışa aktarma
`GET /api/user/export` cevabı, en üst düzeydeki `announcements` alanında kullanıcının silinmemiş bütün duyurularını `{body, createdAt}` öğeleri olarak, en yeni başta içermelidir (SHALL). Başkalarının duyuru metinleri cevapta bulunmamalıdır (MUST NOT).

#### Scenario: AC-data-export-032 Duyurular dosyada bulunur
- **GIVEN** yeni `ali` kullanıcısının bir duyurusu vardır, takip ettiği `ayse` kullanıcısı da duyuru yayımlamıştır
- **WHEN** `ali` `GET /api/user/export` çağırır
- **THEN** `announcements` alanında yalnızca `ali` kullanıcısının duyurusu `body` ve `createdAt` alanlarıyla bulunur
- **AND** cevap metninde `ayse` kullanıcısının duyuru metni geçmez

### Requirement: Okuma geçmişini dışa aktarma
`GET /api/user/export` cevabı, `readingHistory` alanında silinmemiş yazıların geçmiş kayıtlarını `{slug, title, readAt}` öğeleri olarak son okunan başta, geçmiş ayarını da `keepReadingHistory` boolean alanında içermelidir (SHALL). Başkalarının geçmişi bulunmamalıdır (MUST NOT).

#### Scenario: AC-data-export-033 Okuma geçmişi dosyada bulunur
- **GIVEN** yeni `ali` kullanıcısı sırayla `A` ve `B` yazılarını okumuş, sonra geçmiş tutmayı kapatmış, başka bir kullanıcı da `C` yazısını okumuştur
- **WHEN** `ali` `GET /api/user/export` çağırır
- **THEN** `readingHistory` alanı sırasıyla `B` ve `A` yazılarının `slug`, `title` ve `readAt` değerlerini taşıyan iki öğeden oluşur
- **AND** `keepReadingHistory` alanı `false` olur

### Requirement: İçerik uyarısını dışa aktarma
`GET /api/user/export` cevabı, `articles` alanındaki her makalede `contentWarning` alanını makalenin uyarı metni ya da uyarısızsa `null` olarak içermelidir (SHALL).

#### Scenario: AC-data-export-034 Uyarı dosyada bulunur
- **GIVEN** kullanıcının biri uyarılı, biri uyarısız iki makalesi vardır
- **WHEN** kullanıcı `GET /api/user/export` çağırır
- **THEN** uyarılı makalenin `contentWarning` değeri uyarı metnidir
- **AND** öteki makalenin `contentWarning` değeri `null` olur

### Requirement: Gönderilen yazı önerilerini dışa aktarma
`GET /api/user/export` cevabı, `recommendations` alanında kullanıcının gönderdiği, silinmemiş makalelerdeki bütün yazı önerilerini `{recipient, note, createdAt, article: {slug, title}}` öğeleri olarak, en eski başta içermelidir (SHALL). Başkalarının gönderdiği öneriler bu alanda bulunmamalıdır (MUST NOT).

#### Scenario: AC-data-export-035 Gönderilen yazı önerileri dosyada bulunur
- **GIVEN** `ali` bir makaleyi takipçisi `veli` için `Oku` notuyla önermiş, `veli` de takipçisi `ali` için başka bir öneri göndermiştir
- **WHEN** `ali` `GET /api/user/export` çağırır
- **THEN** `recommendations` alanında tek öğe bulunur
- **AND** öğenin `recipient` değeri `<veli>`, `note` değeri `Oku` olur
- **AND** öğenin `article` alanı `{"slug": <slug>, "title": <title>}` olur

### Requirement: Okuma hedefini dışa aktarma
`GET /api/user/export` cevabı, en üst düzeydeki `weeklyReadingGoal` alanında kullanıcının haftalık okuma hedefini, hedef yoksa `null` olarak içermelidir (SHALL).

#### Scenario: AC-data-export-036 Hedef dosyada bulunur
- **GIVEN** yeni `ali` kullanıcısının hedefi `5` değeridir, yeni `ayse` kullanıcısının hedefi yoktur
- **WHEN** ikisi de `GET /api/user/export` çağırır
- **THEN** `ali` cevabında `weeklyReadingGoal` `5` olur
- **AND** `ayse` cevabında `weeklyReadingGoal` `null` olur

### Requirement: Profil adreslerini dışa aktarma
`GET /api/user/export` cevabı, en üst düzeydeki `links` alanında kullanıcının profil adreslerini kayıtlı sırayla `{name, url}` öğeleri olarak içermelidir (SHALL). Adresi olmayan kullanıcıda alan boş dizi olmalıdır (MUST).

#### Scenario: AC-data-export-038 Profil adresleri dosyada bulunur
- **GIVEN** yeni `ali` kullanıcısının iki profil adresi vardır, yeni `veli` kullanıcısının hiç adresi yoktur
- **WHEN** iki kullanıcı da `GET /api/user/export` çağırır
- **THEN** `ali` cevabındaki `links` alanı iki adresin `name` ve `url` değerlerini kayıtlı sırayla içerir
- **AND** `veli` cevabındaki `links` alanı `[]` olur

### Requirement: Yazı tepkilerini dışa aktarma
`GET /api/user/export` cevabı, `reactions` alanında kullanıcının silinmemiş makalelere verdiği bütün tepkileri `{type, article: {slug, title}}` öğeleri olarak içermelidir (SHALL). Başkalarının tepkileri bu alanda bulunmamalıdır (MUST NOT).

#### Scenario: AC-data-export-037 Tepkiler dosyada bulunur
- **GIVEN** `ali`, `veli` kullanıcısının makalesine `moved` tepkisi, `ayse` de aynı makaleye `funny` tepkisi vermiştir
- **WHEN** `ali` `GET /api/user/export` çağırır
- **THEN** `reactions` alanında tek öğe bulunur
- **AND** öğenin `type` değeri `moved` olur
- **AND** öğenin `article` alanı `{"slug": <slug>, "title": <title>}` olur

### Requirement: Sessize alınan yazarları dışa aktarma
Sistem, `GET /api/user/export` cevabında kullanıcının sessize aldığı yazarların username'lerini `mutedAuthors` dizisinde alfabetik sırayla içermelidir (SHALL).

#### Scenario: AC-data-export-039 Sessize alınan yazarlar dosyada
- **GIVEN** yeni `ali` kullanıcısı önce adı `b`, sonra adı `a` ile başlayan iki yazarı sessize almıştır
- **WHEN** `ali` ve `a` yazarı `GET /api/user/export` çağırır
- **THEN** `ali` cevabında `mutedAuthors` alanı `["<a>", "<b>"]` olur
- **AND** `a` yazarının cevabında `mutedAuthors` alanı `[]` olur

### Requirement: Yazar gruplarını dışa aktarma
Sistem, `GET /api/user/export` cevabının `followGroups` alanında kullanıcının gruplarını ilk açılan başta, `{name, authors}` öğeleri ve alfabetik username'lerle içermelidir (SHALL). Başkalarının grupları bulunmamalıdır (MUST NOT).

#### Scenario: AC-data-export-040 Yazar grupları dosyada
- **GIVEN** yeni `ali` kullanıcısı sırayla `Yemek` ve `Yazılım` gruplarını açmış, takip ettiği `veli` yazarını `Yemek` grubuna koymuştur
- **WHEN** `ali` ve `veli` `GET /api/user/export` çağırır
- **THEN** `ali` cevabında `followGroups` alanı `[{"name": "Yemek", "authors": ["<veli>"]}, {"name": "Yazılım", "authors": []}]` olur
- **AND** `veli` cevabında `followGroups` alanı `[]` olur
