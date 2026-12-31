## ADDED Requirements

### Requirement: En sevilen yazılar alanında tek çizgi ve eşit boşluk
Web uygulaması, `.top-articles` alanı ile ilk yazı kartı arasında yalnızca bir yatay ayırıcı çizgi göstermelidir (SHALL). İçerik uyarılı öğenin altındaki boşluk, uyarısız öğenin altındaki boşlukla aynı olmalıdır (MUST).

#### Scenario: AC-author-top-articles-012 Alanın altında tek çizgi
- **GIVEN** yazarın üç yayımlanmış yazısı vardır
- **WHEN** ziyaretçi `/profile/<yazar>` adresini 1280 px ve 360 px genişlikteki ekranlarda açar
- **THEN** iki genişlikte de `.top-articles` alanının görünen bir alt kenar çizgisi yoktur
- **AND** iki genişlikte de ilk `.article-preview` kartının üst kenarında 1 px'lik bir çizgi görünür

#### Scenario: AC-author-top-articles-013 Aradaki uyarılı yazının altındaki boşluk
- **GIVEN** yazarın favorisiz üç yazısından alanda ortada duranında içerik uyarısı vardır
- **WHEN** ziyaretçi `/profile/<yazar>` adresini açar
- **THEN** `.top-articles` içindeki birinci ve ikinci öğe arasındaki dikey boşluk 8 px'tir
- **AND** ikinci (uyarılı) ve üçüncü öğe arasındaki dikey boşluk 8 px'tir

#### Scenario: AC-author-top-articles-014 Sondaki uyarılı yazının altındaki boşluk
- **GIVEN** üçer yazısı olan iki yazar vardır; yalnızca birincisinin alanındaki son öğede içerik uyarısı vardır
- **WHEN** ziyaretçi iki yazarın `/profile/<yazar>` adreslerini aynı genişlikte açar
- **THEN** alanın son öğesinin alt kenarı ile ilk `.article-preview` kartının üst kenarı arasındaki dikey mesafe iki profilde aynıdır
