## MODIFIED Requirements

### Requirement: Zemin seçimi
`Zemin` grubu görünümü değiştirmelidir (SHALL): `Beyaz` açık temayı, `Kâğıt` açık temayı makale sayfasında `#f6efdf` zeminle, `Gece` koyu temayı göstermelidir. Seçim tema seçimini de saklamalıdır (MUST). Kâğıt zeminde sayfa, kart ve form zeminleri beyaz olmamalı, metin en az 4.5 kontrastla okunmalıdır (MUST). Başlık bandı her zeminde kapak renginde kalmalıdır (MUST).

#### Scenario: AC-reading-preferences-006 Kâğıt zemini açma
- **GIVEN** giriş yapmış kullanıcı açık temada, yorumu olan bir makalede paneli açmıştır
- **WHEN** `Kâğıt` butonuna basar
- **THEN** `body`, `.navbar` ve `footer` için görünen zemin `rgb(246, 239, 223)` olur
- **AND** `.banner` görünen zemini içindeki `.cover` öğesinin zemin rengiyle aynı olur
- **AND** yorum kartı, yorum kartının `.card-footer` alanı ve yorum `textarea` alanı için görünen zemin `rgb(255, 255, 255)` olmaz
- **AND** makale başlığı, gövde paragrafı ve yorum metninin görünen zemine WCAG kontrast oranı en az `4.5` olur
- **AND** `html` öğesinin `data-theme` değeri `light` olur
- **AND** `Kâğıt` butonunun `aria-pressed` değeri `true` olur

#### Scenario: AC-reading-preferences-007 Beyaza dönme
- **GIVEN** kâğıt zemin seçilidir ve ziyaretçi makale sayfasında paneli açmıştır
- **WHEN** `Beyaz` butonuna basar
- **THEN** `body` öğesinin hesaplanan `background-color` değeri `rgb(255, 255, 255)` olur
- **AND** `Beyaz` butonunun `aria-pressed` değeri `true` olur

#### Scenario: AC-reading-preferences-008 Panelden koyu tema
- **GIVEN** ziyaretçi açık temada makale sayfasında paneli açmıştır
- **WHEN** `Gece` butonuna basar
- **THEN** `html` öğesinin `data-theme` değeri `dark` olur
- **AND** `.theme-toggle` butonunun `aria-pressed` değeri `true` olur
- **AND** `localStorage`'daki `theme` değeri `dark` olur

#### Scenario: AC-reading-preferences-009 Navbar'dan koyuya geçip dönünce kâğıt korunur
- **GIVEN** ziyaretçi makale sayfasında kâğıt zemini seçmiştir ve panel açıktır
- **WHEN** navbar'daki `Koyu tema` butonuna basar ve ardından bir kez daha basar
- **THEN** ilk basıştan sonra `Gece` butonunun `aria-pressed` değeri `true` olur
- **AND** ilk basıştan sonra `body` zemininin WCAG göreli parlaklığı `0.2` değerinden küçük olur
- **AND** ikinci basıştan sonra `body` için görünen zemin `rgb(246, 239, 223)` olur
- **AND** ikinci basıştan sonra `Kâğıt` butonunun `aria-pressed` değeri `true` olur

#### Scenario: AC-reading-preferences-010 Koyu temadan kâğıda geçme
- **GIVEN** koyu tema seçilidir ve ziyaretçi makale sayfasında paneli açmıştır
- **WHEN** `Kâğıt` butonuna basar
- **THEN** `html` öğesinin `data-theme` değeri `light` olur
- **AND** `body` için görünen zemin `rgb(246, 239, 223)` olur
- **AND** `.theme-toggle` butonunun `aria-pressed` değeri `false` olur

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
