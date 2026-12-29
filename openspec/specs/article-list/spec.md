# article-list Specification

## Purpose

Herkesin makaleleri API ve web uygulaması üzerinden en yeniden eskiye listelemesini, sayfalar arasında gezmesini ve etikete ya da yazara göre süzmesini tanımlar.

## Requirements

### Requirement: Makale listesi
Sistem, `GET /api/articles` isteğine oturum istemeden 200 ile `articles` ve `articlesCount` alanlarını döndürmelidir (SHALL). Makaleler `createdAt` değerine göre en yeniden eskiye sıralanmalıdır (MUST). Listedeki her makale Multiple Articles biçiminde olmalı ve `body` alanı taşımamalıdır (MUST). `Authorization` header'ı cevabı hataya çevirmemelidir (MUST NOT).

#### Scenario: AC-article-list-001 Liste en yeniden eskiye döner
- **GIVEN** yeni bir `jake` kullanıcısı sırayla `A` ve `B` başlıklı iki makale yayımlamıştır
- **WHEN** istemci `GET /api/articles?author=<jake>` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 200 döner
- **AND** `articles` alanındaki başlıklar sırasıyla `B`, `A` olur
- **AND** `articlesCount` alanı `2` olur

#### Scenario: AC-article-list-002 Listedeki makalenin alanları
- **GIVEN** yeni bir kullanıcının etiketli tek bir makalesi vardır
- **WHEN** istemci `GET /api/articles?author=<username>` çağırır
- **THEN** `articles[0]` nesnesinin `slug`, `title`, `description`, `tagList`, `createdAt`, `updatedAt`, `favorited`, `favoritesCount` ve `author` alanları `GET /api/articles/:slug` cevabındaki değerlere eşittir
- **AND** `articles[0]` nesnesinde `body` alanı bulunmaz

#### Scenario: AC-article-list-003 Güncelleme sırayı değiştirmez
- **GIVEN** yeni bir kullanıcı sırayla `A` ve `B` makalelerini yayımlamış, sonra `A` makalesini güncellemiştir
- **WHEN** istemci `GET /api/articles?author=<username>` çağırır
- **THEN** `articles` alanındaki başlıklar sırasıyla `B`, `A` olur

#### Scenario: AC-article-list-004 Geçersiz token ile listeleme
- **GIVEN** API çalışıyor
- **WHEN** istemci `GET /api/articles` isteğini `Authorization: Token abc.def.ghi` header'ı ile gönderir
- **THEN** HTTP status 200 döner

### Requirement: Listede sayfalama
Sistem, `GET /api/articles` isteğinde `limit` (varsayılan 20) ve `offset` (varsayılan 0) parametrelerini uygulamalı, `articlesCount` alanında `limit` ve `offset`'ten bağımsız olarak süzgece uyan toplam makale sayısını döndürmelidir (SHALL). Negatif ya da tam sayı olmayan `limit` ve `offset` 422 döndürmelidir (MUST).

#### Scenario: AC-article-list-005 Varsayılan limit ve offset
- **GIVEN** yeni bir kullanıcının 21 makalesi vardır
- **WHEN** istemci `GET /api/articles?author=<username>` çağırır
- **THEN** `articles` alanında en yeni 20 makale döner
- **AND** `articlesCount` alanı `21` olur

#### Scenario: AC-article-list-006 limit ve offset uygulanır
- **GIVEN** yeni bir kullanıcının sırayla yayımlanmış `A`, `B`, `C` makaleleri vardır
- **WHEN** istemci `GET /api/articles?author=<username>&limit=1&offset=1` çağırır
- **THEN** `articles` alanındaki tek makalenin başlığı `B` olur
- **AND** `articlesCount` alanı `3` olur

#### Scenario: AC-article-list-007 Toplamı aşan offset ve sıfır limit
- **GIVEN** yeni bir kullanıcının 2 makalesi vardır
- **WHEN** istemci `GET /api/articles?author=<username>` adresine `offset=2` ya da `limit=0` ekleyerek çağırır
- **THEN** `articles` alanı `[]` olur
- **AND** `articlesCount` alanı `2` olur

#### Scenario: AC-article-list-008 Geçersiz limit ve offset
- **GIVEN** API çalışıyor
- **WHEN** istemci `GET /api/articles?limit=-1&offset=abc` çağırır
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"limit": ["is invalid"], "offset": ["is invalid"]}}` olur

### Requirement: Listeyi süzme
Sistem, `GET /api/articles` isteğinde `tag` parametresiyle yalnızca o etiketi taşıyan, `author` parametresiyle yalnızca o username'in yazdığı makaleleri döndürmelidir (SHALL). Eşleşme birebir ve büyük/küçük harfe duyarlı olmalıdır (MUST). İki parametre birlikte gönderilirse ikisine de uyan makaleler dönmelidir (MUST).

#### Scenario: AC-article-list-009 Etikete göre süzme
- **GIVEN** yalnızca birinde yeni ve benzersiz `t` etiketi bulunan iki makale vardır
- **WHEN** istemci `GET /api/articles?tag=<t>` çağırır
- **THEN** `articles` alanında yalnızca `t` etiketli makale döner
- **AND** `articlesCount` alanı `1` olur

#### Scenario: AC-article-list-010 Yazara göre süzme
- **GIVEN** iki yeni kullanıcının birer makalesi vardır
- **WHEN** istemci `GET /api/articles?author=<ilk kullanıcının username'i>` çağırır
- **THEN** `articles` alanında yalnızca ilk kullanıcının makalesi döner
- **AND** `articlesCount` alanı `1` olur

#### Scenario: AC-article-list-011 tag ve author birlikte
- **GIVEN** yeni `t` etiketi ilk kullanıcının bir makalesinde ve ikinci kullanıcının bir makalesinde vardır, ilk kullanıcının etiketsiz bir makalesi daha vardır
- **WHEN** istemci `GET /api/articles?tag=<t>&author=<ilk kullanıcı>` çağırır
- **THEN** `articles` alanında yalnızca ilk kullanıcının `t` etiketli makalesi döner
- **AND** `articlesCount` alanı `1` olur

#### Scenario: AC-article-list-012 Eşleşmeyen süzgeç
- **GIVEN** `nobody-<benzersiz>` username'li bir kullanıcı yoktur
- **WHEN** istemci `GET /api/articles?author=nobody-<benzersiz>` çağırır
- **THEN** HTTP status 200 döner
- **AND** gövde `{"articles": [], "articlesCount": 0}` olur

#### Scenario: AC-article-list-013 Etiket eşleşmesi birebirdir
- **GIVEN** yeni `tag-<benzersiz>` etiketli bir makale vardır
- **WHEN** istemci `GET /api/articles?tag=TAG-<benzersiz>` çağırır
- **THEN** `articlesCount` alanı `0` olur

### Requirement: Etiket listesi
Sistem, `GET /api/tags` isteğine oturum istemeden 200 ile mevcut makalelerde kullanılan bütün etiketleri `tags` dizisinde, her birini bir kez döndürmelidir (SHALL). Etiketler kullanan makale sayısına göre çoktan aza, eşitlikte alfabetik sıralanmalıdır (MUST).

#### Scenario: AC-article-list-014 Kullanılan etiketler bir kez döner
- **GIVEN** yeni `t` etiketini taşıyan iki makale vardır
- **WHEN** istemci `GET /api/tags` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 200 döner
- **AND** `tags` dizisi `t` etiketini tam olarak bir kez içerir

#### Scenario: AC-article-list-015 Kullanılmayan etiket dönmez
- **GIVEN** yeni `t` etiketi yalnızca bir makalede vardır
- **WHEN** o makale silindikten sonra istemci `GET /api/tags` çağırır
- **THEN** `tags` dizisi `t` etiketini içermez

#### Scenario: AC-article-list-016 Etiket sırası
- **GIVEN** yeni `b-<benzersiz>` etiketi iki makalede, yeni `a-<benzersiz>` ve `c-<benzersiz>` etiketleri birer makalede vardır
- **WHEN** istemci `GET /api/tags` çağırır
- **THEN** `tags` dizisinde bu üç etiketin birbirine göre sırası `b-<benzersiz>`, `a-<benzersiz>`, `c-<benzersiz>` olur

### Requirement: Ana sayfada Global Feed
Web uygulaması, `/` adresinde oturum istemeden `.feed-toggle` içinde etkin `Genel Akış` sekmesini, `.article-preview` kartlarını en yeniden eskiye (ilk sayfada manşet en üste alınarak) ve `.sidebar` içinde API'den gelen etiketleri göstermelidir (SHALL). Kart yazarın avatarını ve username'ini, tarihi, başlığı, açıklamayı ve etiketleri göstermeli, `.preview-link` makale sayfasını açmalıdır (MUST).

#### Scenario: AC-article-list-017 Ana sayfa makaleleri ve etiketleri gösterir
- **GIVEN** az önce yayımlanmış, yeni `t` etiketli bir makale vardır
- **WHEN** oturumsuz ziyaretçi `/` adresini açar
- **THEN** `.feed-toggle` içinde `Genel Akış` linki `active` class'ını taşır
- **AND** makalenin `.article-preview` kartında başlığı, açıklaması, yazarın username'i ve `t` etiketi görünür
- **AND** `.sidebar` içindeki `.tag-list` `GET /api/tags` cevabındaki etiketleri, her birini `tagCounts` değeriyle `<etiket> (<sayı>)` biçiminde gösterir

#### Scenario: AC-article-list-018 Kart makale sayfasını açar
- **GIVEN** ziyaretçi `/` sayfasında bir makale kartı görmektedir
- **WHEN** kartın `.preview-link` linkine tıklar
- **THEN** adres `/article/<slug>` olur
- **AND** `.article-page` içinde makalenin başlığı görünür

#### Scenario: AC-article-list-019 Resmi olmayan yazarın avatarı
- **GIVEN** `image` değeri `null` olan bir yazarın az önce yayımlanmış bir makalesi vardır
- **WHEN** ziyaretçi `/` adresini açar
- **THEN** makale kartındaki `.article-meta img` öğesinin `src` değeri `data:image/svg+xml` ile başlar ve SVG'nin `<text>` metni yazarın username'inin büyük harfli ilk karakteridir

### Requirement: Ana sayfada sayfalama
Web uygulaması, listede sayfa başına 50 makale göstermeli ve `articlesCount` 50'den büyükse `.pagination` içinde her sayfa için bir `.page-item` sunmalıdır (SHALL). Etkin sayfanın `.page-item` öğesi `active` class'ını taşımalıdır (MUST). `page` parametresi yoksa ya da pozitif tam sayı değilse ilk sayfa gösterilmelidir (MUST).

#### Scenario: AC-article-list-020 Sayfa adresi ilgili sayfayı açar
- **GIVEN** en az 51 makale vardır
- **WHEN** ziyaretçi `/?page=2` adresini açar
- **THEN** kartlar `GET /api/articles?limit=50&offset=50` cevabındaki makaleleri gösterir
- **AND** `2` metinli `.page-item` `active` class'ını taşır
- **AND** `1` metinli `.page-item` `active` class'ını taşımaz

#### Scenario: AC-article-list-021 Sayfa düğmesine tıklama
- **GIVEN** en az 51 makale vardır ve ziyaretçi `/` sayfasındadır
- **WHEN** `.pagination` içinde `2` düğmesine tıklar
- **THEN** adres `/?page=2` olur
- **AND** `2` metinli `.page-item` `active` class'ını taşır

#### Scenario: AC-article-list-022 Geçersiz page parametresi
- **GIVEN** en az 51 makale vardır
- **WHEN** ziyaretçi `/?page=abc` adresini açar
- **THEN** `1` metinli `.page-item` `active` class'ını taşır

#### Scenario: AC-article-list-023 Tek sayfalık listede sayfalama yok
- **GIVEN** yeni `t` etiketli tek bir makale vardır
- **WHEN** ziyaretçi `/tag/<t>` adresini açar
- **THEN** sayfada `.page-item` öğesi bulunmaz

### Requirement: Etiket sayfası
Web uygulaması, `/tag/:tag` adresinde yalnızca o etiketi taşıyan makaleleri ana sayfadaki sayfalama kurallarıyla göstermeli ve `.feed-toggle` içinde etiket adını taşıyan etkin bir sekme sunmalıdır (SHALL). `.sidebar` içindeki bir etikete tıklamak o etiketin `/tag/:tag` sayfasını açmalıdır (MUST).

#### Scenario: AC-article-list-024 Etiket sayfası yalnızca o etiketi gösterir
- **GIVEN** yalnızca birinde yeni `t` etiketi bulunan iki makale vardır
- **WHEN** ziyaretçi `/tag/<t>` adresini açar
- **THEN** sayfada yalnızca `t` etiketli makalenin `.article-preview` kartı görünür
- **AND** `.feed-toggle` içinde `t` metinli link `active` class'ını taşır

#### Scenario: AC-article-list-025 Kenar çubuğundan etiket seçme
- **GIVEN** yeni `t` etiketli bir makale vardır ve ziyaretçi `/` sayfasındadır
- **WHEN** `.sidebar` içinde `t` etiketine tıklar
- **THEN** adres `/tag/<t>` olur
- **AND** sayfada `t` etiketli makalenin kartı görünür

#### Scenario: AC-article-list-026 Etiket sayfası sayfalanır
- **GIVEN** yeni `t` etiketli 51 makale vardır ve ziyaretçi `/tag/<t>` sayfasındadır
- **WHEN** `.pagination` içinde `2` düğmesine tıklar
- **THEN** adres `/tag/<t>?page=2` olur
- **AND** sayfada yalnızca en eski `t` etiketli makalenin kartı görünür
- **AND** `2` metinli `.page-item` `active` class'ını taşır

### Requirement: Boş ve alınamayan liste
Web uygulaması, API boş liste döndürdüğünde `.empty-feed-message` öğesini göstermelidir (SHALL). Liste isteği başarısız olursa `İstek tamamlanamadı` metni gösterilmeli ve `.empty-feed-message` gösterilmemelidir (MUST).

#### Scenario: AC-article-list-027 Boş liste
- **GIVEN** `no-tag-<benzersiz>` etiketli makale yoktur
- **WHEN** ziyaretçi `/tag/no-tag-<benzersiz>` adresini açar
- **THEN** `.empty-feed-message` görünür
- **AND** sayfada `.article-preview` öğesi bulunmaz

#### Scenario: AC-article-list-028 Liste alınamaz
- **GIVEN** `GET /api/articles` isteği 500 döner
- **WHEN** ziyaretçi `/` adresini açar
- **THEN** sayfada `İstek tamamlanamadı` metni görünür
- **AND** sayfada `.empty-feed-message` öğesi bulunmaz

### Requirement: Beğeniye göre sıralama
Sistem, `GET /api/articles` isteğinde `sort=favorites` gönderildiğinde makaleleri `favoritesCount` değerine göre çoktan aza, eşitlikte en yeniden eskiye sıralamalıdır (SHALL). Başka bir `sort` değeri yok sayılmalıdır (MUST).

#### Scenario: AC-article-list-029 En çok beğenilen önce döner
- **GIVEN** yeni bir kullanıcı sırayla `A`, `B`, `C` makalelerini yayımlamıştır; `A` bir kullanıcı, `B` iki kullanıcı tarafından favorilenmiştir, `C` favorilenmemiştir
- **WHEN** istemci `GET /api/articles?author=<username>&sort=favorites` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 200 döner
- **AND** `articles` alanındaki başlıklar sırasıyla `B`, `A`, `C` olur

#### Scenario: AC-article-list-030 Eşit beğenide yeni makale önce gelir
- **GIVEN** yeni bir kullanıcı sırayla `A`, `B`, `C` makalelerini yayımlamıştır; `A` ve `B` birer kez favorilenmiştir, `C` favorilenmemiştir
- **WHEN** istemci `GET /api/articles?author=<username>&sort=favorites` çağırır
- **THEN** `articles` alanındaki başlıklar sırasıyla `B`, `A`, `C` olur

#### Scenario: AC-article-list-031 Sıralı listede sayfalama
- **GIVEN** yeni bir kullanıcı sırayla `A`, `B`, `C` makalelerini yayımlamıştır; `A` iki kez, `B` bir kez favorilenmiştir
- **WHEN** istemci `GET /api/articles?author=<username>&sort=favorites&limit=1&offset=1` çağırır
- **THEN** `articles` alanındaki tek makalenin başlığı `B` olur
- **AND** `articlesCount` alanı `3` olur

#### Scenario: AC-article-list-032 Tanınmayan sort değeri yok sayılır
- **GIVEN** yeni bir kullanıcı sırayla `A` ve `B` makalelerini yayımlamıştır ve yalnızca `A` favorilenmiştir
- **WHEN** istemci `GET /api/articles?author=<username>&sort=abc` çağırır
- **THEN** HTTP status 200 döner
- **AND** `articles` alanındaki başlıklar sırasıyla `B`, `A` olur

### Requirement: Most Favorited sekmesi
Web uygulaması, ana sayfada herkese `.feed-toggle` içinde `/?feed=popular` adresini açan `En Beğenilenler` sekmesini göstermelidir (SHALL). Bu adreste sekme etkin olmalı, makaleler beğeni sırasıyla sayfa başına 50 gösterilmelidir (MUST). Sonraki sayfaların adresi `/?feed=popular&page=N` olmalıdır (MUST).

#### Scenario: AC-article-list-033 Ziyaretçi en çok beğenilenleri açar
- **GIVEN** yayımlanmış makaleler vardır ve oturumsuz ziyaretçi `/` sayfasındadır
- **WHEN** `.feed-toggle` içindeki `En Beğenilenler` linkine tıklar
- **THEN** adres `/?feed=popular` olur
- **AND** `En Beğenilenler` linki `active` class'ını taşır
- **AND** `Genel Akış` linki `active` class'ını taşımaz
- **AND** kartlar `GET /api/articles?sort=favorites&limit=50&offset=0` cevabındaki makaleleri aynı sırayla gösterir

#### Scenario: AC-article-list-034 En çok beğenilenlerde ikinci sayfa
- **GIVEN** yeni bir kullanıcı sırayla 51 makale yayımlamış ve yalnızca ilki (en eskisi) bir kez favorilenmiştir, `GET /api/articles?limit=50&offset=50` ile `GET /api/articles?sort=favorites&limit=50&offset=50` cevaplarındaki makale sıraları birbirinden farklıdır ve ziyaretçi `/?feed=popular` sayfasındadır
- **WHEN** `.pagination` içinde `2` düğmesine tıklar
- **THEN** adres `/?feed=popular&page=2` olur
- **AND** kartlar `GET /api/articles?sort=favorites&limit=50&offset=50` cevabındaki makaleleri aynı sırayla gösterir
- **AND** `2` metinli `.page-item` `active` class'ını taşır

#### Scenario: AC-article-list-035 Ana sayfa elli makale gösterir
- **GIVEN** en az 51 makale vardır
- **WHEN** ziyaretçi `/` adresini açar
- **THEN** sayfada 50 `.article-preview` kartı görünür
- **AND** `.pagination` içinde `2` metinli `.page-item` bulunur

#### Scenario: AC-article-list-036 Tam elli makalede sayfalama yok
- **GIVEN** yeni `t` etiketli 50 makale vardır
- **WHEN** ziyaretçi `/tag/<t>` adresini açar
- **THEN** sayfada 50 `.article-preview` kartı görünür
- **AND** sayfada `.page-item` öğesi bulunmaz

### Requirement: Etiket başına yazı sayısı
Sistem, `GET /api/tags` cevabında `tags` alanının yanında `tagCounts` nesnesini döndürmelidir (SHALL). Nesne, `tags` dizisindeki her etiketi o etiketi taşıyan yayımlanmış makale sayısına eşlemeli, başka anahtar taşımamalıdır (MUST).

#### Scenario: AC-article-list-037 Etiketlerin yazı sayısı döner
- **GIVEN** yeni `t` etiketi iki yayımlanmış makalede, yeni `u` etiketi bir yayımlanmış makalede vardır
- **WHEN** istemci `GET /api/tags` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** `tagCounts` nesnesinde `t` anahtarının değeri `2` olur
- **AND** `tagCounts` nesnesinde `u` anahtarının değeri `1` olur
- **AND** `tagCounts` nesnesinin anahtarları `tags` dizisindeki etiketlerle birebir aynıdır

#### Scenario: AC-article-list-038 Taslaklar sayılmaz
- **GIVEN** yazarın yeni `t` etiketli bir yayımlanmış makalesi ve bir taslağı, yalnızca taslakta kullanılan yeni bir `d` etiketi vardır
- **WHEN** yazar kendi token'ı ile `GET /api/tags` çağırır
- **THEN** `tagCounts` nesnesinde `t` anahtarının değeri `1` olur
- **AND** `tagCounts` nesnesinde `d` anahtarı bulunmaz

#### Scenario: AC-article-list-039 Silinen makale sayıdan düşer
- **GIVEN** yeni `t` etiketli iki yayımlanmış makale vardır
- **WHEN** makalelerden biri silindikten sonra istemci `GET /api/tags` çağırır
- **THEN** `tagCounts` nesnesinde `t` anahtarının değeri `1` olur

### Requirement: Popüler etiketlerde yazı sayısı
Web uygulaması, ana sayfanın `.sidebar` bölümündeki her etiket linkinde etiket adını ve parantez içinde `GET /api/tags` cevabındaki yazı sayısını `dragons (3)` biçiminde göstermelidir (SHALL).

#### Scenario: AC-article-list-040 Kenar çubuğunda yazı sayısı
- **GIVEN** yeni `t` etiketli iki yayımlanmış makale vardır
- **WHEN** oturumsuz ziyaretçi `/` adresini açar
- **THEN** `.sidebar` içindeki `t` etiketinin `.tag-pill` linkinin metni `t (2)` olur

#### Scenario: AC-article-list-041 Sayılı etikete tıklama
- **GIVEN** yeni `t` etiketli bir yayımlanmış makale vardır ve ziyaretçi `/` sayfasındadır
- **WHEN** `.sidebar` içinde `t (1)` metinli linke tıklar
- **THEN** adres `/tag/<t>` olur
- **AND** `.feed-toggle` içinde `t` metinli link `active` class'ını taşır

### Requirement: Kenar çubuğunda etiket tek parçadır
Web uygulaması, `.sidebar` içindeki her etiket linkinde adı ve sayıyı tek satırda, kutunun içinde göstermelidir (SHALL). Satırın kalanına sığmayan etiket bütün olarak alt satıra geçmelidir (MUST). Tek başına kutudan uzun etikette adın sonu `…` ile kısaltılmalı, sayı tam görünmeli ve linkin `title` değeri tam ad olmalıdır (MUST).

#### Scenario: AC-article-list-042 Etiketin adı ve sayısı aynı satırdadır
- **GIVEN** `etiket-<8 rastgele karakter>` biçiminde yeni bir etiket ve boşlukla ayrılmış üç kelimeden oluşan, en çok 24 karakterlik yeni bir etiket birer yayımlanmış makalede vardır
- **WHEN** ziyaretçi `/` adresini sırayla 360 px, 900 px ve 1280 px genişlikte açar
- **THEN** her genişlikte iki etiketin link metni tek satırdadır
- **AND** her genişlikte iki etiketin linki yatayda tamamen `.sidebar` içindedir
- **AND** her genişlikte iki linkin metni `<etiket> (1)` olur

#### Scenario: AC-article-list-043 Kutudan uzun ad kısaltılır
- **GIVEN** 80 karakterlik boşluksuz yeni bir etiket bir yayımlanmış makalede vardır
- **WHEN** ziyaretçi `/` adresini sırayla 360 px, 900 px ve 1280 px genişlikte açar
- **THEN** her genişlikte etiketin adı tek satırda kesilir ve `…` ile biter
- **AND** her genişlikte `(1)` adla aynı satırda ve tamamen görünür
- **AND** her genişlikte etiketin linki yatayda tamamen `.sidebar` içindedir
- **AND** her genişlikte `document.documentElement.scrollWidth` değeri `clientWidth` değerini aşmaz
- **AND** linkin `title` değeri etiketin tam adıdır

#### Scenario: AC-article-list-044 Kısaltılmış etiket kendi sayfasını açar
- **GIVEN** 80 karakterlik boşluksuz yeni bir etiket bir yayımlanmış makalede vardır ve ziyaretçi `/` sayfasını 900 px genişlikte açmıştır
- **WHEN** `.sidebar` içinde bu etiketin linkine tıklar
- **THEN** adres etiketin tam adını taşıyan `/tag/<etiket>` olur
