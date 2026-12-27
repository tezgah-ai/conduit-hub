## ADDED Requirements

### Requirement: Kâğıt zeminde kenarlık ve ayraçlar
Web uygulaması, kâğıt zemin görünürken okuma ayarları panelinin kenarlığını ve makale sayfasının banner, yorum bölümü ve footer ayraçlarını `#e3d9c0` renginde çizmelidir (SHALL). Beyaz ve Gece zeminlerinde bu çizgiler kâğıt tonunu almamalıdır (MUST NOT).

#### Scenario: AC-reading-preferences-018 Kâğıt zeminde çizgiler kâğıt tonundadır
- **GIVEN** giriş yapmış kullanıcı açık temada, yorumu olan yayımlanmış bir makalede paneli açmıştır
- **WHEN** `Kâğıt` butonuna basar
- **THEN** okuma ayarları panelinin hesaplanan `border-top-color` değeri `rgb(227, 217, 192)` olur
- **AND** `.banner` öğesinin `border-top-color` ve `border-bottom-color` değerleri `rgb(227, 217, 192)` olur
- **AND** `footer` öğesinin `border-top-color` değeri `rgb(227, 217, 192)` olur
- **AND** makale ile yorumlar arasındaki `hr` öğesinin `border-top-color` değeri `rgb(227, 217, 192)` olur
- **AND** yorum kartının `border-top-color` değeri `rgb(227, 217, 192)` olur
- **AND** yorum kartının `.card-footer` alanının `border-top-color` değeri `rgb(227, 217, 192)` olur

#### Scenario: AC-reading-preferences-019 Beyaz zeminde kâğıt tonu kalmaz
- **GIVEN** kâğıt zemin seçilidir ve ziyaretçi yorumu olan bir makalede paneli açmıştır
- **WHEN** `Beyaz` butonuna basar
- **THEN** panelin `border-top-color` değeri `rgb(227, 217, 192)` olmaz
- **AND** `.banner`, `footer` ve yorum kartının `border-top-color` değerleri `rgb(227, 217, 192)` olmaz

#### Scenario: AC-reading-preferences-020 Gece zemininde kâğıt tonu kalmaz
- **GIVEN** kâğıt zemin seçilidir ve ziyaretçi yorumu olan bir makalede paneli açmıştır
- **WHEN** `Gece` butonuna basar
- **THEN** panelin `border-top-color` değeri `rgb(227, 217, 192)` olmaz
- **AND** `.banner`, `footer` ve yorum kartının `border-top-color` değerleri `rgb(227, 217, 192)` olmaz
