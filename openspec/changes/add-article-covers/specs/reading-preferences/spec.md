## MODIFIED Requirements

### Requirement: Kâğıt zemin yalnızca makale sayfasındadır
Web uygulaması kâğıt zemini yalnızca makale sayfasında (`/article/<slug>`) uygulamalıdır (SHALL). Ana sayfa ve öteki sayfalar, kâğıt seçili olsa da bugünkü zeminleriyle görünmelidir (MUST).

#### Scenario: AC-reading-preferences-012 Ana sayfaya dönünce zemin beyazdır
- **GIVEN** açık temada ziyaretçi bir makalede `Kâğıt` butonuna basmıştır
- **WHEN** navbar'daki `Ana Sayfa` linkine tıklar
- **THEN** `body`, `.navbar` ve `footer` için görünen zemin `rgb(246, 239, 223)` olmaz
- **AND** `body` öğesinin hesaplanan `background-color` değeri `rgb(255, 255, 255)` olur
- **AND** `localStorage`'daki `paper` değeri `on` olur

#### Scenario: AC-reading-preferences-014 Öteki sayfadan sonra açılan makale kâğıttır
- **GIVEN** `localStorage`'da `paper` değeri `on`, `theme` değeri `light` olarak durmaktadır
- **WHEN** ziyaretçi önce `/login` adresini, sonra bir makale sayfasını açar
- **THEN** `/login` sayfasında `body` öğesinin hesaplanan `background-color` değeri `rgb(255, 255, 255)` olur
- **AND** makale sayfasında `body` için görünen zemin `rgb(246, 239, 223)` olur
