## MODIFIED Requirements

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
