## MODIFIED Requirements

### Requirement: Makale sayfası
Web uygulaması, `/article/:slug` adresinde oturum istemeden `.article-page` içinde makalenin başlığını, yazarını, etiketlerini ve `.article-content` içinde Markdown'dan üretilmiş HTML gövdesini göstermelidir (SHALL). Gövdedeki HTML ve script çalıştırılmamalıdır (MUST NOT). Olmayan `slug` için `Sayfa bulunamadı` ekranı gösterilmelidir (MUST).

#### Scenario: AC-articles-037 Markdown gövde
- **GIVEN** gövdesi `## Başlık` satırı ve `**kalın**` metni içeren, `dragons` etiketli bir makale vardır
- **WHEN** oturumsuz ziyaretçi `/article/<slug>` adresini açar
- **THEN** `.article-content` içinde `Başlık` metinli bir `h2` öğesi vardır
- **AND** `.article-content` içinde `kalın` metinli bir `strong` öğesi vardır
- **AND** sayfada makalenin başlığı görünür
- **AND** sayfada yazarın username'i görünür
- **AND** sayfada `dragons` etiketi görünür

#### Scenario: AC-articles-038 Gövdedeki HTML ve script çalışmaz
- **GIVEN** gövdesi `<script>window.__xss = 1</script>` ve `<img src="x" onerror="window.__xss = 2">` içeren bir makale vardır
- **WHEN** `/article/<slug>` adresi açılır
- **THEN** `window.__xss` tanımsız kalır
- **AND** `.article-content` içinde `script` öğesi bulunmaz
- **AND** `.article-content` içinde `onerror` attribute'u taşıyan öğe bulunmaz

#### Scenario: AC-articles-039 javascript linki etkisizdir
- **GIVEN** gövdesi `[tıkla](javascript:window.__xss=3)` olan bir makale vardır
- **WHEN** `/article/<slug>` adresi açılır
- **THEN** `.article-content` içinde `href` değeri `javascript:` ile başlayan link bulunmaz

#### Scenario: AC-articles-040 Olmayan makalenin sayfası
- **GIVEN** `no-such-article` slug'lı bir makale yoktur
- **WHEN** ziyaretçi `/article/no-such-article` adresini açar
- **THEN** `.not-found-page` içinde `Sayfa bulunamadı` metni görünür
- **AND** `.not-found-page` içinde `Ana sayfaya dön` linki görünür
