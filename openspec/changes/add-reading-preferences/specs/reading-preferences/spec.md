## Purpose
Makale okuyan kişinin yazı boyutunu ve sayfa zeminini seçmesini, bu seçimlerin tarayıcıda saklanıp uygulanmasını tanımlar.

## ADDED Requirements

### Requirement: Okuma ayarları paneli
Makale sayfası herkese `Okuma ayarları` butonu göstermelidir (SHALL). Buton, `Yazı boyutu` ve `Zemin` gruplarını içeren paneli açıp kapatmalıdır (MUST). Her grupta geçerli seçimin butonu `aria-pressed="true"` olmalıdır (MUST).

#### Scenario: AC-reading-preferences-001 Ziyaretçi paneli açar
- **GIVEN** oturumsuz ziyaretçi, saklı seçimi olmayan ve cihaz tercihi `light` olan tarayıcıda bir makale sayfasındadır
- **WHEN** `Okuma ayarları` butonuna basar
- **THEN** butonun `aria-expanded` değeri `true` olur
- **AND** `Yazı boyutu` grubunda `Küçük`, `Normal`, `Büyük`, `En büyük` butonları görünür
- **AND** `Zemin` grubunda `Beyaz`, `Kâğıt`, `Gece` butonları görünür
- **AND** `Normal` ve `Beyaz` butonlarının `aria-pressed` değeri `true` olur

#### Scenario: AC-reading-preferences-002 Panel kapatılır
- **GIVEN** okuma ayarları paneli açıktır
- **WHEN** ziyaretçi `Okuma ayarları` butonuna yeniden basar
- **THEN** butonun `aria-expanded` değeri `false` olur
- **AND** `Yazı boyutu` grubu görünmez

### Requirement: Makale yazı boyutu
Web uygulaması makale gövdesindeki paragraf, liste, başlık ve kod yazısını seçilen kademeye göre göstermelidir (SHALL): `Küçük` bugünkü boyuttan 2 px küçük, `Normal` bugünkü boyut, `Büyük` 2 px büyük, `En büyük` 4 px büyük. Satır yüksekliği yazıyla birlikte büyümelidir (MUST).

#### Scenario: AC-reading-preferences-003 Yazıyı büyütme
- **GIVEN** gövdesinde bir paragraf, bir liste ve bir `##` başlığı olan makalede panel açıktır
- **WHEN** ziyaretçi `Büyük` butonuna basar
- **THEN** gövde paragrafının hesaplanan `font-size` değeri `21.2px` olur
- **AND** liste öğesinin hesaplanan `font-size` değeri `18px` olur
- **AND** gövdedeki `h2` öğesinin hesaplanan `font-size` değeri `34px` olur
- **AND** `Büyük` butonunun `aria-pressed` değeri `true` olur

#### Scenario: AC-reading-preferences-004 En büyük kademe
- **GIVEN** makale sayfasında panel açıktır
- **WHEN** ziyaretçi `En büyük` butonuna basar
- **THEN** gövde paragrafının hesaplanan `font-size` değeri `23.2px` olur
- **AND** paragrafın hesaplanan `line-height` değeri yazı boyutunun en az `1.4` katı olur

#### Scenario: AC-reading-preferences-005 Küçük kademe ve normale dönüş
- **GIVEN** makale sayfasında panel açıktır ve ziyaretçi `Küçük` butonuna basmış, paragraf `17.2px` olmuştur
- **WHEN** `Normal` butonuna basar
- **THEN** gövde paragrafının hesaplanan `font-size` değeri `19.2px` olur
- **AND** `Normal` butonunun `aria-pressed` değeri `true` olur

### Requirement: Zemin seçimi
`Zemin` grubu görünümü değiştirmelidir (SHALL): `Beyaz` açık temayı, `Kâğıt` açık temayı `#f6efdf` zeminle, `Gece` koyu temayı göstermelidir. Seçim tema seçimini de saklamalıdır (MUST). Kâğıt zeminde sayfa, kart ve form zeminleri beyaz olmamalı, makale metni en az 4.5 kontrastla okunmalıdır (MUST).

#### Scenario: AC-reading-preferences-006 Kâğıt zemini açma
- **GIVEN** giriş yapmış kullanıcı açık temada, yorumu olan bir makalede paneli açmıştır
- **WHEN** `Kâğıt` butonuna basar
- **THEN** `body`, `.navbar`, `.banner` ve `footer` için görünen zemin `rgb(246, 239, 223)` olur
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

### Requirement: Okuma ayarlarının saklanması
Web uygulaması yazı boyutunu `localStorage`'da `reading-size` (`small`, `normal`, `large`, `xlarge`), kâğıt zemini `paper` (`on`, `off`) anahtarında saklamalıdır (SHALL). Seçimler sayfa yenilense de geçerli kalmalı, tanınmayan değer `Normal` ve kâğıtsız sayılmalıdır (MUST).

#### Scenario: AC-reading-preferences-011 Yazı boyutu yenilemede ve başka makalede korunur
- **GIVEN** ziyaretçi bir makalede `Büyük` butonuna basmıştır
- **WHEN** sayfayı yeniler ve ardından başka bir makalenin adresini açar
- **THEN** o makalenin gövde paragrafının `font-size` değeri `21.2px` olur
- **AND** `localStorage`'daki `reading-size` değeri `large` olur

#### Scenario: AC-reading-preferences-012 Kâğıt zemin öteki sayfalarda da geçerlidir
- **GIVEN** ziyaretçi bir makalede `Kâğıt` butonuna basmıştır
- **WHEN** `/` adresini açar
- **THEN** `body`, `.navbar`, `.banner` ve `footer` için görünen zemin `rgb(246, 239, 223)` olur
- **AND** `localStorage`'daki `paper` değeri `on` olur

#### Scenario: AC-reading-preferences-013 Tanınmayan saklı değerler
- **GIVEN** cihaz tercihi `light` olan tarayıcıda `reading-size` değeri `dev`, `paper` değeri `mavi` olarak durmaktadır
- **WHEN** ziyaretçi bir makale sayfası açar
- **THEN** gövde paragrafının `font-size` değeri `19.2px` olur
- **AND** `body` öğesinin hesaplanan `background-color` değeri `rgb(255, 255, 255)` olur
