## MODIFIED Requirements

### Requirement: Ana sayfada Global Feed
Web uygulaması, `/` adresinde oturum istemeden `.feed-toggle` içinde etkin `Genel Akış` sekmesini, en yeniden eskiye `.article-preview` kartlarını ve `.sidebar` içinde API'den gelen etiketleri göstermelidir (SHALL). Kart yazarın avatarını ve username'ini, tarihi, başlığı, açıklamayı ve etiketleri göstermeli, `.preview-link` makale sayfasını açmalıdır (MUST).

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
- **GIVEN** en az 51 makale vardır ve ziyaretçi `/?feed=popular` sayfasındadır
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
