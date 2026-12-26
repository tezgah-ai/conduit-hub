## MODIFIED Requirements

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

## REMOVED Requirements

### Requirement: En çok beğenilenler sekmesi
**Reason**: Sayfa boyu 10'dan 50'ye çıkıyor ve iki senaryonun başlığı ("on makale") yanlış kalıyor.
**Migration**: Senaryolar aynı ID'lerle `Most Favorited sekmesi` gereksinimine taşınır.

## ADDED Requirements

### Requirement: Most Favorited sekmesi
Web uygulaması, ana sayfada herkese `.feed-toggle` içinde `/?feed=popular` adresini açan `Most Favorited` sekmesini göstermelidir (SHALL). Bu adreste sekme etkin olmalı, makaleler beğeni sırasıyla sayfa başına 50 gösterilmelidir (MUST). Sonraki sayfaların adresi `/?feed=popular&page=N` olmalıdır (MUST).

#### Scenario: AC-article-list-033 Ziyaretçi en çok beğenilenleri açar
- **GIVEN** yayımlanmış makaleler vardır ve oturumsuz ziyaretçi `/` sayfasındadır
- **WHEN** `.feed-toggle` içindeki `Most Favorited` linkine tıklar
- **THEN** adres `/?feed=popular` olur
- **AND** `Most Favorited` linki `active` class'ını taşır
- **AND** `Global Feed` linki `active` class'ını taşımaz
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
