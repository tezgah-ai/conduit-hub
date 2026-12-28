## MODIFIED Requirements

### Requirement: Koyu temada okunabilirlik
Koyu temada web uygulaması, sayfa, kart ve form zeminlerini koyu göstermeli (SHALL; `hideCovers` açık değilse manşet, kapaklar ve makale sayfasının başlık bandı kapak rengini korur); metinlerin kendi zeminine WCAG kontrast oranı en az 4.5 olmalıdır (MUST).

#### Scenario: AC-theme-008 Ana sayfada koyu zeminler
- **GIVEN** koyu tema seçilidir ve ana sayfada sayfalama gösterecek kadar makale vardır
- **WHEN** ziyaretçi `/` adresini açar
- **THEN** `.navbar`, seçili feed sekmesi, `.page-link` öğeleri ve `footer` için görünen zeminin WCAG göreli parlaklığı `0.2` değerinden küçük olur
- **AND** `.navbar-brand`, navbar linkleri, makale kartı başlığı ve `.sidebar` içindeki etiketlerin görünen zemine kontrast oranı en az `4.5` olur

#### Scenario: AC-theme-009 Makale sayfasında koyu zeminler ve okunur metin
- **GIVEN** koyu tema seçilidir, giriş yapmış kullanıcının açtığı makalede bir yorum vardır
- **WHEN** kullanıcı `/article/<slug>` adresini açar
- **THEN** yorum kartı, yorum kartının `.card-footer` alanı ve yorum `textarea` alanı için görünen zeminin WCAG göreli parlaklığı `0.2` değerinden küçük olur
- **AND** makale başlığı, makale gövdesi paragrafı ve yorum metninin görünen zemine kontrast oranı en az `4.5` olur
