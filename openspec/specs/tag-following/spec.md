# tag-following Specification

## Purpose

Oturumlu kullanıcının bir etiketi API ve web uygulaması üzerinden takip etmesini ve o etiketi taşıyan yazıları kişisel akışında görmesini tanımlar.

## Requirements

### Requirement: Etiketi takip etme ve takibi bırakma
Sistem, geçerli token'lı `POST /api/tags/:tag/follow` ile etiketi takip ettirmeli, `DELETE` ile takibi bırakmalı ve 200 ile `{"tag": {"name": <etiket>, "following": <bool>}}` döndürmelidir (SHALL). Tekrarlanan istek aynı sonucu vermelidir (MUST). `GET /api/tags/followed` token sahibinin takip ettiği etiketleri alfabetik sırayla `tags` dizisinde döndürmelidir (MUST). Hiçbir yazıda geçmeyen etiket de takip edilebilmelidir (MUST).

#### Scenario: AC-tag-following-001 Etiketi takip etme
- **GIVEN** yeni bir kullanıcı ve `t-<benzersiz>` etiketli bir makale vardır
- **WHEN** kullanıcı `POST /api/tags/t-<benzersiz>/follow` çağırır
- **THEN** HTTP status 200 döner
- **AND** gövde `{"tag": {"name": "t-<benzersiz>", "following": true}}` olur
- **AND** kullanıcının `GET /api/tags/followed` cevabı `{"tags": ["t-<benzersiz>"]}` olur

#### Scenario: AC-tag-following-002 Takibi bırakma
- **GIVEN** kullanıcı yalnızca `t` etiketini takip etmektedir ve başka bir yazarın `t` etiketli bir makalesi vardır
- **WHEN** kullanıcı `DELETE /api/tags/<t>/follow` çağırır
- **THEN** HTTP status 200 döner
- **AND** `tag.following` alanı `false` olur
- **AND** kullanıcının `GET /api/tags/followed` cevabı `{"tags": []}` olur
- **AND** kullanıcının `GET /api/articles/feed` cevabında `articlesCount` alanı `0` olur

#### Scenario: AC-tag-following-003 Tekrarlanan istekler
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** `/api/tags/<t>/follow` adresine sırayla iki kez `POST`, sonra iki kez `DELETE` gönderir
- **THEN** dört istek de HTTP status 200 döner
- **AND** `tag.following` değerleri sırasıyla `true`, `true`, `false`, `false` olur

#### Scenario: AC-tag-following-004 Liste alfabetiktir ve kullanıcıya özeldir
- **GIVEN** yeni `ali` ve `veli` kullanıcıları vardır ve `ali` sırayla `b-<benzersiz>`, `a-<benzersiz>` etiketlerini takip etmiştir
- **WHEN** ikisi de `GET /api/tags/followed` çağırır
- **THEN** `ali` kullanıcısının cevabında `tags` alanı `["a-<benzersiz>", "b-<benzersiz>"]` olur
- **AND** `veli` kullanıcısının cevabında `tags` alanı `[]` olur

#### Scenario: AC-tag-following-005 Henüz kullanılmayan etiket
- **GIVEN** kullanıcı hiçbir makalede geçmeyen `t` etiketini takip etmiştir
- **WHEN** başka bir yazar `t` etiketli bir makale yayımlar ve kullanıcı `GET /api/articles/feed` çağırır
- **THEN** `articles` alanındaki tek makale bu makaledir

#### Scenario: AC-tag-following-006 Özel karakterli etiket
- **GIVEN** başka bir yazarın `c#/.net <benzersiz>` etiketli bir makalesi vardır
- **WHEN** kullanıcı etiketi URL kodlamasıyla `POST /api/tags/:tag/follow` adresine gönderir
- **THEN** `tag.name` alanı `c#/.net <benzersiz>` olur
- **AND** kullanıcının `GET /api/articles/feed` cevabında `articlesCount` alanı `1` olur

### Requirement: Etiket takibi isteği kontrolleri
Sistem, `POST`, `DELETE /api/tags/:tag/follow` ve `GET /api/tags/followed` isteklerinde token yoksa ya da geçersizse 401 döndürmelidir (SHALL). 100 karakterden uzun ya da NUL karakteri içeren etiket 422 döndürmeli, takip oluşturmamalıdır (MUST).

#### Scenario: AC-tag-following-007 Oturumsuz istekler
- **GIVEN** API çalışıyor
- **WHEN** istemci `Authorization` header'ı olmadan `/api/tags/x/follow` adresine `POST` ve `DELETE`, `/api/tags/followed` adresine `GET` gönderir
- **THEN** üç istek de HTTP status 401 döner
- **AND** üç cevabın gövdesi `{"errors": {"token": ["is missing"]}}` olur

#### Scenario: AC-tag-following-008 Çok uzun ve saklanamayan etiket
- **GIVEN** yeni bir kullanıcı vardır
- **WHEN** 100 karakterlik bir etiketi, 101 karakterlik bir etiketi ve `a%00b` etiketini `POST /api/tags/:tag/follow` ile takip etmeyi dener
- **THEN** ilk istek HTTP status 200 döner
- **AND** ikinci istek 422 ile `{"errors": {"tag": ["is too long (maximum is 100 characters)"]}}` döner
- **AND** üçüncü istek 422 ile `{"errors": {"tag": ["is invalid"]}}` döner
- **AND** `GET /api/tags/followed` cevabındaki `tags` dizisinde yalnızca ilk etiket bulunur

### Requirement: Akışta takip edilen etiketler
Sistem, `GET /api/articles/feed` cevabına takip edilen etiketlerden birini taşıyan yayımlanmış makaleleri de eklemelidir (SHALL). Eşleşme birebir ve büyük/küçük harfe duyarlı olmalıdır (MUST). Her makale bir kez dönmeli ve bir kez sayılmalıdır (MUST). Token sahibinin kendi makaleleri ve engellediği kullanıcıların makaleleri dönmemelidir (MUST NOT).

#### Scenario: AC-tag-following-009 Yazar ve etiket yazıları birlikte sıralanır
- **GIVEN** kullanıcı `x` yazarını ve `t` etiketini takip etmektedir; sırayla `x` etiketsiz `A`, takip edilmeyen `y` `t` etiketli `B`, `x` `C` makalesini yayımlamıştır
- **WHEN** kullanıcı `GET /api/articles/feed` çağırır
- **THEN** `articles` alanındaki başlıklar sırasıyla `C`, `B`, `A` olur
- **AND** `articlesCount` alanı `3` olur
- **AND** `B` makalesinde `author.following` alanı `false` olur

#### Scenario: AC-tag-following-010 Yazı iki kez çıkmaz
- **GIVEN** kullanıcı `x` yazarını, `t` ve `u` etiketlerini takip etmektedir ve `x` hem `t` hem `u` etiketli tek bir makale yayımlamıştır
- **WHEN** kullanıcı `GET /api/articles/feed` çağırır
- **THEN** `articles` alanında tek öğe bulunur
- **AND** `articlesCount` alanı `1` olur

#### Scenario: AC-tag-following-011 Engellenen kullanıcının yazısı gelmez
- **GIVEN** kullanıcı `t` etiketini takip etmektedir, `veli` ve `ayse` `t` etiketli birer makale yayımlamıştır ve kullanıcı `veli` kullanıcısını engellemiştir
- **WHEN** kullanıcı `GET /api/articles/feed` çağırır
- **THEN** `articles` alanında yalnızca `ayse` kullanıcısının makalesi bulunur
- **AND** `articlesCount` alanı `1` olur

#### Scenario: AC-tag-following-012 Engel kalkınca yazı geri gelir
- **GIVEN** kullanıcı `t` etiketini takip etmektedir, `t` etiketli makalesi olan `veli` kullanıcısını engellemiş, sonra engeli kaldırmıştır
- **WHEN** kullanıcı `GET /api/articles/feed` çağırır
- **THEN** `articles` alanında `veli` kullanıcısının makalesi bulunur

#### Scenario: AC-tag-following-013 Kendi yazısı ve taslaklar gelmez
- **GIVEN** kullanıcı `t` etiketini takip etmektedir, kendisi `t` etiketli bir makale yayımlamış ve başka bir yazar `t` etiketli bir taslak kaydetmiştir
- **WHEN** kullanıcı `GET /api/articles/feed` çağırır
- **THEN** gövde `{"articles": [], "articlesCount": 0}` olur

#### Scenario: AC-tag-following-014 Harf farkı ayrı etikettir
- **GIVEN** kullanıcı `t-<benzersiz>` etiketini takip etmektedir ve başka bir yazarın yalnızca `T-<benzersiz>` etiketli bir makalesi vardır
- **WHEN** kullanıcı `GET /api/articles/feed` çağırır
- **THEN** `articlesCount` alanı `0` olur

#### Scenario: AC-tag-following-015 Etiketi kaldırılan yazı akıştan çıkar
- **GIVEN** kullanıcının takip ettiği `t` etiketi, takip etmediği bir yazarın tek makalesinde vardır
- **WHEN** yazar makalenin `tagList` değerini `[]` yapar ve kullanıcı `GET /api/articles/feed` çağırır
- **THEN** `articlesCount` alanı `0` olur

### Requirement: Etiket sayfasında takip düğmesi
Web uygulaması, `/tag/:tag` sayfasında duruma göre `Takip et: {etiket}` ya da `Takibi bırak: {etiket}` düğmesini göstermelidir (SHALL). Düğme sayfa yenilenmeden çalışmalıdır (MUST). Ziyaretçi `Takip et: {etiket}` düğmesine basınca `/login` açılmalıdır (MUST). İstek başarısızsa düğme değişmemeli, `İstek tamamlanamadı` görünmelidir (MUST).

#### Scenario: AC-tag-following-016 Etiket sayfasından takip
- **GIVEN** oturumlu kullanıcı takip etmediği `t` etiketinin `/tag/<t>` sayfasındadır
- **WHEN** `Takip et: <t>` düğmesine basar
- **THEN** sayfa yenilenmeden `Takibi bırak: <t>` düğmesi görünür
- **AND** sayfa yenilendikten sonra `Takibi bırak: <t>` düğmesi görünür

#### Scenario: AC-tag-following-017 Etiket sayfasından takibi bırakma
- **GIVEN** oturumlu kullanıcı takip ettiği `t` etiketinin `/tag/<t>` sayfasındadır
- **WHEN** `Takibi bırak: <t>` düğmesine basar
- **THEN** `Takip et: <t>` düğmesi görünür
- **AND** kullanıcının `GET /api/tags/followed` cevabında `tags` alanı `[]` olur

#### Scenario: AC-tag-following-018 Ziyaretçi düğmeye basar
- **GIVEN** ziyaretçi `/tag/<t>` sayfasındadır
- **WHEN** `Takip et: <t>` düğmesine basar
- **THEN** adres `/login` olur

#### Scenario: AC-tag-following-019 Takip isteği başarısız olur
- **GIVEN** oturumlu kullanıcı `/tag/<t>` sayfasındadır ve takip isteği 500 döner
- **WHEN** `Takip et: <t>` düğmesine basar
- **THEN** sayfada `İstek tamamlanamadı` metni görünür
- **AND** `Takip et: <t>` düğmesi görünür

### Requirement: Akışım sayfasında takip edilen etiketler
Web uygulaması, `/?feed=following` adresinde kullanıcının takip ettiği etiketleri `.followed-tags` içinde, her biri o etiketin `/tag/:tag` sayfasını açan link olarak göstermelidir (SHALL). Takip edilen etiket yoksa `.followed-tags` gösterilmemelidir (MUST NOT).

#### Scenario: AC-tag-following-020 Akışım etiket yazısını ve etiketi gösterir
- **GIVEN** oturumlu kullanıcı `t` etiketini takip etmektedir ve takip etmediği bir yazarın `t` etiketli bir makalesi vardır
- **WHEN** `/?feed=following` adresini açar
- **THEN** sayfada yalnızca bu makalenin `.article-preview` kartı görünür
- **AND** `.followed-tags` içinde `<t>` metinli link görünür
- **AND** linke tıklayınca adres `/tag/<t>` olur

#### Scenario: AC-tag-following-021 Etiket takip etmeyen kullanıcı
- **GIVEN** oturumlu yeni kullanıcı hiçbir etiketi takip etmemektedir
- **WHEN** `/?feed=following` adresini açar
- **THEN** `.empty-feed-message` görünür
- **AND** sayfada `.followed-tags` öğesi bulunmaz

### Requirement: Akışım kartında etiket notu
Web uygulaması, `/?feed=following` adresinde takip edilmeyen yazarın makale kartında `.feed-reason` içinde `{etiket} etiketinden` notunu göstermelidir (SHALL). `{etiket}`, makalenin `tagList` sırasında takip edilen ilk etikettir. Takip edilen yazarın kartında ve diğer listelerde not bulunmamalıdır (MUST NOT).

#### Scenario: AC-tag-following-022 Etiketten gelen kartta not
- **GIVEN** oturumlu kullanıcı yalnızca `t-<benzersiz>` etiketini takip etmektedir ve takip etmediği bir yazarın bu etiketli bir makalesi vardır
- **WHEN** `/?feed=following` adresini açar
- **THEN** makalenin `.article-preview` kartındaki `.feed-reason` metni `t-<benzersiz> etiketinden` olur

#### Scenario: AC-tag-following-023 Takip edilen yazarın kartında not çıkmaz
- **GIVEN** oturumlu kullanıcı `x` yazarını ve `t` etiketini takip etmektedir; `x` ve takip edilmeyen `y` `t` etiketli birer makale yayımlamıştır
- **WHEN** `/?feed=following` adresini açar
- **THEN** `x` yazarının kartında `.feed-reason` öğesi bulunmaz
- **AND** `y` yazarının kartındaki `.feed-reason` metni `<t> etiketinden` olur

#### Scenario: AC-tag-following-024 Birden çok takip edilen etikette tek not
- **GIVEN** oturumlu kullanıcı sırayla `a-<benzersiz>` ve `b-<benzersiz>` etiketlerini takip etmektedir; takip etmediği bir yazarın makalesinin `tagList` değeri `["c-<benzersiz>", "b-<benzersiz>", "a-<benzersiz>"]` olur
- **WHEN** `/?feed=following` adresini açar
- **THEN** kartta tek bir `.feed-reason` öğesi bulunur
- **AND** bu öğenin metni `b-<benzersiz> etiketinden` olur

#### Scenario: AC-tag-following-025 Diğer listelerde not çıkmaz
- **GIVEN** oturumlu kullanıcı `t` etiketini takip etmektedir ve takip etmediği bir yazarın `t` etiketli makalesi en yeni makaledir
- **WHEN** `/` ve `/tag/<t>` adreslerini sırayla açar
- **THEN** `/` sayfasında makalenin kartında `.feed-reason` öğesi bulunmaz
- **AND** `/tag/<t>` sayfasında makalenin kartında `.feed-reason` öğesi bulunmaz

#### Scenario: AC-tag-following-026 Telefonda uzun etiket notu
- **GIVEN** ekran 360x740 px'tir, oturumlu kullanıcı 100 karakterlik boşluksuz bir etiketi takip etmektedir ve takip etmediği bir yazarın bu etiketli bir makalesi vardır
- **WHEN** `/?feed=following` adresini açar
- **THEN** kartta `.feed-reason` görünür
- **AND** sayfa yatay kaydırılamaz
