## MODIFIED Requirements

### Requirement: Taslağın makale sayfası
Web uygulaması, taslağın makale sayfasını yalnızca yazarına göstermeli ve sayfada `Taslak` yazmalıdır (SHALL). Taslak sayfasında yorum formu, yorum listesi ve favori düğmesi gösterilmemelidir (MUST NOT).

#### Scenario: AC-drafts-040 Yazar taslağın sayfasını görür
- **GIVEN** yazarın bir taslağı vardır
- **WHEN** yazar `/article/<slug>` adresini açar
- **THEN** `.article-page` içinde metni `Taslak` olan bir öğe görünür
- **AND** sayfada `textarea[placeholder="Yorum yazın..."]` alanı bulunmaz
- **AND** sayfada `Favorilere Ekle` metinli düğme bulunmaz
- **AND** sayfada `.error-messages` öğesi bulunmaz
- **AND** sayfada `İstek tamamlanamadı` metni bulunmaz

#### Scenario: AC-drafts-041 Başkası taslağın sayfasını açar
- **GIVEN** yazarın bir taslağı vardır
- **WHEN** oturumsuz ziyaretçi ya da başka bir kullanıcı `/article/<slug>` adresini açar
- **THEN** `.not-found-page` içinde `Sayfa bulunamadı` metni görünür
- **AND** sayfada taslağın başlığı görünmez

#### Scenario: AC-drafts-042 Yayımlanmış makalede Draft yazmaz
- **GIVEN** yazarın yayımlanmış bir makalesi vardır
- **WHEN** yazar `/article/<slug>` adresini açar
- **THEN** `.article-page` içinde metni `Taslak` olan bir öğe bulunmaz
