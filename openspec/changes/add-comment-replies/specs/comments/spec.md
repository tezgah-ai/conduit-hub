## MODIFIED Requirements

### Requirement: Makale sayfasında yorumları gösterme
Web uygulaması, `/article/:slug` sayfasında oturum istemeden makalenin, ziyaretçinin ya da kullanıcının görebildiği yorumlarını göstermeli, üst düzey yorumları en yeniden eskiye sıralamalıdır (SHALL). Her yorum `.card` içinde, metni `.card-block` içinde, sahibinin username'i ve `.comment-author-img` avatarı ile gösterilmelidir (MUST). Yorum metni düz metin olarak gösterilmeli, içindeki HTML çalıştırılmamalıdır (MUST NOT).

#### Scenario: AC-comments-019 Ziyaretçi yorumları görür
- **GIVEN** bir makalede `jake` kullanıcısının `image` değeri olmadan eklediği bir yorum vardır
- **WHEN** oturumsuz ziyaretçi `/article/<slug>` adresini açar
- **THEN** `.card:not(.comment-form) .card-block` yorum metnini gösterir
- **AND** yorum kartında `jake` username'i görünür
- **AND** `.comment-author-img` öğesinin `src` değeri `data:image/svg+xml` ile başlar ve SVG'nin `<text>` metni `J` olur

#### Scenario: AC-comments-020 Yorumdaki HTML çalışmaz
- **GIVEN** metni `<img src="x" onerror="window.__xss = 1">` olan bir yorum vardır
- **WHEN** makale sayfası açılır
- **THEN** yorum kartında bu metin yazıldığı gibi görünür
- **AND** `window.__xss` tanımsız kalır
