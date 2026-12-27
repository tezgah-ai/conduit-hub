## MODIFIED Requirements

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
