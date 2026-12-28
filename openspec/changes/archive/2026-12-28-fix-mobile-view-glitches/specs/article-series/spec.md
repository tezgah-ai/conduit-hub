## ADDED Requirements

### Requirement: Telefonda seri önerileri görünür kalır
Web uygulaması, 360x740 px ekranda seri alanının öneri listesi açıldığında alanı ve listeyi tamamen görünür alanın içinde tutmalıdır (SHALL). Yayımla çubuğu (`.publish-bar`) alanı ya da önerileri örtmemeli, her öneri dokunularak seçilebilmelidir (MUST).

#### Scenario: AC-article-series-032 Çubuğun hemen üstündeki alanda öneriler
- **GIVEN** yazarın üç serisi vardır, ekran 360x740 px'tir ve `/editor` sayfası `input[name="series"]` alanının alt kenarı yapışık `.publish-bar` çubuğunun üst kenarına gelecek biçimde kaydırılmıştır
- **WHEN** yazar alana tıklar
- **THEN** alan ve `.series-suggestions` listesi tamamen ekranın içindedir
- **AND** alanın orta noktasında en üstteki öğe alanın kendisidir
- **AND** üç önerinin her birinin orta noktasında en üstteki öğe o öneridir

#### Scenario: AC-article-series-033 Çubuğun arkasındaki alana odaklanma
- **GIVEN** yazarın üç serisi vardır, ekran 360x740 px'tir ve `/editor` sayfasında `input[name="series"]` alanı yapışık `.publish-bar` çubuğunun arkasında kalacak biçimde kaydırılmıştır
- **WHEN** alan tıklanmadan odaklanır
- **THEN** alanın orta noktasında en üstteki öğe alanın kendisidir
- **AND** `.series-suggestions` listesi tamamen ekranın içindedir
- **AND** üç önerinin her birinin orta noktasında en üstteki öğe o öneridir
