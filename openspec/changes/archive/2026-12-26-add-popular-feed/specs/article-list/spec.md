## ADDED Requirements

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

### Requirement: En çok beğenilenler sekmesi
Web uygulaması, ana sayfada herkese `.feed-toggle` içinde `/?feed=popular` adresini açan `Most Favorited` sekmesini göstermelidir (SHALL). Bu adreste sekme etkin olmalı, makaleler beğeni sırasıyla sayfa başına 10 gösterilmelidir (MUST). Sonraki sayfaların adresi `/?feed=popular&page=N` olmalıdır (MUST).

#### Scenario: AC-article-list-033 Ziyaretçi en çok beğenilenleri açar
- **GIVEN** yayımlanmış makaleler vardır ve oturumsuz ziyaretçi `/` sayfasındadır
- **WHEN** `.feed-toggle` içindeki `Most Favorited` linkine tıklar
- **THEN** adres `/?feed=popular` olur
- **AND** `Most Favorited` linki `active` class'ını taşır
- **AND** `Global Feed` linki `active` class'ını taşımaz
- **AND** kartlar `GET /api/articles?sort=favorites&limit=10&offset=0` cevabındaki makaleleri aynı sırayla gösterir

#### Scenario: AC-article-list-034 En çok beğenilenlerde ikinci sayfa
- **GIVEN** en az 11 makale vardır ve ziyaretçi `/?feed=popular` sayfasındadır
- **WHEN** `.pagination` içinde `2` düğmesine tıklar
- **THEN** adres `/?feed=popular&page=2` olur
- **AND** kartlar `GET /api/articles?sort=favorites&limit=10&offset=10` cevabındaki makaleleri aynı sırayla gösterir
- **AND** `2` metinli `.page-item` `active` class'ını taşır

#### Scenario: AC-article-list-035 Ana sayfa on makale gösterir
- **GIVEN** en az 11 makale vardır
- **WHEN** ziyaretçi `/` adresini açar
- **THEN** sayfada 10 `.article-preview` kartı görünür
- **AND** `.pagination` içinde `2` metinli `.page-item` bulunur

#### Scenario: AC-article-list-036 Tam on makalede sayfalama yok
- **GIVEN** yeni `t` etiketli 10 makale vardır
- **WHEN** ziyaretçi `/tag/<t>` adresini açar
- **THEN** sayfada 10 `.article-preview` kartı görünür
- **AND** sayfada `.page-item` öğesi bulunmaz

## MODIFIED Requirements

### Requirement: Ana sayfada sayfalama
Web uygulaması, listede sayfa başına 10 makale göstermeli ve `articlesCount` 10'dan büyükse `.pagination` içinde her sayfa için bir `.page-item` sunmalıdır (SHALL). Etkin sayfanın `.page-item` öğesi `active` class'ını taşımalıdır (MUST). `page` parametresi yoksa ya da pozitif tam sayı değilse ilk sayfa gösterilmelidir (MUST).

#### Scenario: AC-article-list-020 Sayfa adresi ilgili sayfayı açar
- **GIVEN** en az 21 makale vardır
- **WHEN** ziyaretçi `/?page=2` adresini açar
- **THEN** kartlar `GET /api/articles?limit=10&offset=10` cevabındaki makaleleri gösterir
- **AND** `2` metinli `.page-item` `active` class'ını taşır
- **AND** `1` metinli `.page-item` `active` class'ını taşımaz

#### Scenario: AC-article-list-021 Sayfa düğmesine tıklama
- **GIVEN** en az 21 makale vardır ve ziyaretçi `/` sayfasındadır
- **WHEN** `.pagination` içinde `2` düğmesine tıklar
- **THEN** adres `/?page=2` olur
- **AND** `2` metinli `.page-item` `active` class'ını taşır

#### Scenario: AC-article-list-022 Geçersiz page parametresi
- **GIVEN** en az 21 makale vardır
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
- **GIVEN** yeni `t` etiketli 11 makale vardır ve ziyaretçi `/tag/<t>` sayfasındadır
- **WHEN** `.pagination` içinde `2` düğmesine tıklar
- **THEN** adres `/tag/<t>?page=2` olur
- **AND** sayfada yalnızca en eski `t` etiketli makalenin kartı görünür
- **AND** `2` metinli `.page-item` `active` class'ını taşır
