## ADDED Requirements

### Requirement: Makale gövdesinde kod zemini
Web uygulaması makale gövdesindeki kod bloğunu ve satır içi kodu sayfadan ayrılan hafif bir zeminde göstermelidir (SHALL). Zemin açık temada `#f1f3f0`, koyu temada `#1d211f`, kâğıt zeminde `#ebe2cd` olmalıdır (MUST). Kod yazısı zeminine en az 4.5 kontrastla okunmalıdır (MUST).

#### Scenario: AC-articles-075 Açık ve koyu temada kod zemini
- **GIVEN** gövdesinde bir paragraf içinde satır içi kod ve ayrıca bir kod bloğu olan bir makale vardır, kâğıt zemin seçili değildir
- **WHEN** ziyaretçi makale sayfasını açık temada ve koyu temada görür
- **THEN** açık temada `pre` ve satır içi `code` öğelerinin hesaplanan `background-color` değeri `rgb(241, 243, 240)` olur
- **AND** koyu temada bu iki öğenin hesaplanan `background-color` değeri `rgb(29, 33, 31)` olur
- **AND** iki temada da bu iki öğenin yazısının kendi zeminine kontrast oranı en az 4.5 olur
- **AND** `pre code` öğesinin hesaplanan `background-color` değeri `rgba(0, 0, 0, 0)` olur

#### Scenario: AC-articles-076 Kâğıt zeminde kod zemini
- **GIVEN** gövdesinde satır içi kod ve bir kod bloğu olan bir makalenin sayfasında açık temadaki ziyaretçi okuma ayarları panelini açmıştır
- **WHEN** `Kâğıt` butonuna basar
- **THEN** `pre` ve satır içi `code` öğelerinin hesaplanan `background-color` değeri `rgb(235, 226, 205)` olur
- **AND** bu iki öğenin yazısının kendi zeminine kontrast oranı en az 4.5 olur

### Requirement: Uzun kod ekranın içinde kalır
Web uygulaması makale gövdesindeki kod bloğunun uzun satırını alt satıra sarmadan bloğun içinde yana kaydırmalıdır (SHALL). Uzun satır içi kod alt satıra sarılmalıdır (MUST). İkisi de sayfayı yana kaydırmamalıdır (MUST NOT).

#### Scenario: AC-articles-077 Uzun satır blok içinde kayar
- **GIVEN** gövdesinde 300 karakterlik tek satırlı bir kod bloğu olan bir makale vardır ve ekran 1280x720 px'tir
- **WHEN** ziyaretçi makale sayfasını açar
- **THEN** `pre` öğesinin `scrollWidth` değeri `clientWidth` değerinden büyüktür
- **AND** `pre code` öğesindeki metin tek satırda durur
- **AND** sayfanın `scrollWidth` değeri 1280'i aşmaz

#### Scenario: AC-articles-078 Telefonda uzun satır içi kod
- **GIVEN** gövdesindeki bir paragrafta 200 karakterlik boşluksuz satır içi kod olan bir makale vardır ve ekran 360x740 px'tir
- **WHEN** ziyaretçi makale sayfasını açar
- **THEN** satır içi `code` öğesi birden çok satıra sarılır
- **AND** sayfanın `scrollWidth` değeri 360'ı aşmaz
