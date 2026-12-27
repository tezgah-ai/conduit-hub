## MODIFIED Requirements

### Requirement: Makale yazı boyutu
Web uygulaması makale gövdesindeki paragraf, liste, başlık ve kod yazısını seçilen kademeye göre göstermelidir (SHALL): `Normal` gövde paragrafında 900 px ve üstü genişlikte 20 px, altında 18 px, öteki öğelerde bugünkü boyuttur; `Küçük` `Normal`den 2 px küçük, `Büyük` 2 px büyük, `En büyük` 4 px büyüktür. Satır yüksekliği yazıyla birlikte büyümelidir (MUST).

#### Scenario: AC-reading-preferences-003 Yazıyı büyütme
- **GIVEN** gövdesinde bir paragraf, bir liste ve bir `##` başlığı olan makalede panel açıktır
- **WHEN** ziyaretçi `Büyük` butonuna basar
- **THEN** gövde paragrafının hesaplanan `font-size` değeri `22px` olur
- **AND** liste öğesinin hesaplanan `font-size` değeri `18px` olur
- **AND** gövdedeki `h2` öğesinin hesaplanan `font-size` değeri `34px` olur
- **AND** `Büyük` butonunun `aria-pressed` değeri `true` olur

#### Scenario: AC-reading-preferences-004 En büyük kademe
- **GIVEN** makale sayfasında panel açıktır
- **WHEN** ziyaretçi `En büyük` butonuna basar
- **THEN** gövde paragrafının hesaplanan `font-size` değeri `24px` olur
- **AND** paragrafın hesaplanan `line-height` değeri yazı boyutunun en az `1.4` katı olur

#### Scenario: AC-reading-preferences-005 Küçük kademe ve normale dönüş
- **GIVEN** makale sayfasında panel açıktır ve ziyaretçi `Küçük` butonuna basmış, paragraf `18px` olmuştur
- **WHEN** `Normal` butonuna basar
- **THEN** gövde paragrafının hesaplanan `font-size` değeri `20px` olur
- **AND** `Normal` butonunun `aria-pressed` değeri `true` olur

#### Scenario: AC-reading-preferences-018 Telefonda yazıyı büyütme
- **GIVEN** görünüm 390 px genişliğindedir ve ziyaretçi bir makale sayfasında paneli açmıştır
- **WHEN** `Büyük` butonuna basar
- **THEN** gövde paragrafının hesaplanan `font-size` değeri `20px` olur

### Requirement: Okuma ayarlarının saklanması
Web uygulaması yazı boyutunu `localStorage`'da `reading-size` (`small`, `normal`, `large`, `xlarge`), yazı tipini `reading-font` (`serif`, `sans`), kâğıt zemini `paper` (`on`, `off`) anahtarında saklamalıdır (SHALL). Seçimler sayfa yenilense de geçerli kalmalı, tanınmayan değer `Normal`, `Tırnaklı` ve kâğıtsız sayılmalıdır (MUST).

#### Scenario: AC-reading-preferences-011 Yazı boyutu yenilemede ve başka makalede korunur
- **GIVEN** ziyaretçi bir makalede `Büyük` butonuna basmıştır
- **WHEN** sayfayı yeniler ve ardından başka bir makalenin adresini açar
- **THEN** o makalenin gövde paragrafının `font-size` değeri `22px` olur
- **AND** `localStorage`'daki `reading-size` değeri `large` olur

#### Scenario: AC-reading-preferences-017 Yazı tipi yenilemede ve başka makalede korunur
- **GIVEN** ziyaretçi bir makalede `Düz` butonuna basmıştır
- **WHEN** sayfayı yeniler ve ardından başka bir makalenin adresini açar
- **THEN** o makalenin gövde paragrafının `font-family` değerindeki son ad `sans-serif` olur
- **AND** `localStorage`'daki `reading-font` değeri `sans` olur

#### Scenario: AC-reading-preferences-013 Tanınmayan saklı değerler
- **GIVEN** cihaz tercihi `light` olan tarayıcıda `reading-size` değeri `dev`, `reading-font` değeri `el-yazisi`, `paper` değeri `mavi` olarak durmaktadır
- **WHEN** ziyaretçi bir makale sayfası açar
- **THEN** gövde paragrafının `font-size` değeri `20px` olur
- **AND** gövde paragrafının `font-family` değerindeki son ad `serif` olur
- **AND** `body` öğesinin hesaplanan `background-color` değeri `rgb(255, 255, 255)` olur
