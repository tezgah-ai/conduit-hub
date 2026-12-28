## MODIFIED Requirements

### Requirement: Manşet kendi kapak rengini taşır
Web uygulaması, `hideCovers` açık değilse, `.lead-article` zeminini o makalenin kapak renginde göstermeli (SHALL); manşetteki yazıların bu zemine WCAG kontrast oranı iki temada da en az 4.5 olmalıdır (MUST).

#### Scenario: AC-magazine-home-017 Manşet iki temada da kapak rengindedir
- **GIVEN** en az bir yayımlanmış makale vardır
- **WHEN** ziyaretçi `/` adresini önce açık, sonra koyu temada açar
- **THEN** iki temada da `.lead-article` görünen zemini içindeki `.cover` zemin rengiyle aynıdır
- **AND** iki temada da manşetin başlığı, açıklaması ve yazar adının görünen zemine kontrast oranı en az `4.5` olur
