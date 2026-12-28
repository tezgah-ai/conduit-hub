# reading-preferences Specification

## Purpose

Makale okuyan kişinin yazı boyutunu, yazı tipini ve sayfa zeminini seçmesini, bu seçimlerin tarayıcıda saklanıp makale sayfasında uygulanmasını tanımlar.

## Requirements

### Requirement: Okuma ayarları paneli
Makale sayfası herkese `Okuma ayarları` butonu göstermelidir (SHALL). Buton, `Yazı boyutu`, `Yazı tipi` ve `Zemin` gruplarını içeren paneli açıp kapatmalıdır (MUST). Her grupta geçerli seçimin butonu `aria-pressed="true"` olmalıdır (MUST).

#### Scenario: AC-reading-preferences-001 Ziyaretçi paneli açar
- **GIVEN** oturumsuz ziyaretçi, saklı seçimi olmayan ve cihaz tercihi `light` olan tarayıcıda bir makale sayfasındadır
- **WHEN** `Okuma ayarları` butonuna basar
- **THEN** butonun `aria-expanded` değeri `true` olur
- **AND** `Yazı boyutu` grubunda `Küçük`, `Normal`, `Büyük`, `En büyük` butonları görünür
- **AND** `Yazı tipi` grubunda `Tırnaklı`, `Düz` butonları görünür
- **AND** `Zemin` grubunda `Beyaz`, `Kâğıt`, `Gece` butonları görünür
- **AND** `Normal`, `Tırnaklı` ve `Beyaz` butonlarının `aria-pressed` değeri `true` olur

#### Scenario: AC-reading-preferences-002 Panel kapatılır
- **GIVEN** okuma ayarları paneli açıktır
- **WHEN** ziyaretçi `Okuma ayarları` butonuna yeniden basar
- **THEN** butonun `aria-expanded` değeri `false` olur
- **AND** `Yazı boyutu` grubu görünmez

### Requirement: Makale yazı boyutu
Web uygulaması makale gövdesindeki paragraf, liste, tablo, alıntı, başlık ve kod yazısını seçilen kademeye göre göstermelidir (SHALL). `Normal`de paragraf, liste, tablo ve alıntı 900 px ve üstünde 20, altında 18 px; başlık bugünkü boyut, kod bloğu 15 px, satır içi kod çevre yazının 0,875 katıdır. `Küçük` bundan 2 px küçük, `Büyük` 2 px büyük, `En büyük` 4 px büyüktür. Satır yüksekliği yazıyla birlikte büyümelidir (MUST).

#### Scenario: AC-reading-preferences-003 Yazıyı büyütme
- **GIVEN** gövdesinde bir paragraf, bir liste ve bir `##` başlığı olan makalede panel açıktır
- **WHEN** ziyaretçi `Büyük` butonuna basar
- **THEN** gövde paragrafının hesaplanan `font-size` değeri `22px` olur
- **AND** liste öğesinin hesaplanan `font-size` değeri `22px` olur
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

#### Scenario: AC-reading-preferences-022 Normal kademede liste, tablo ve alıntı paragraf boyundadır
- **GIVEN** gövdesinde paragraf, maddeli liste, iç içe liste, numaralı liste, tablo ve alıntı olan bir makale vardır, saklı seçim yoktur ve görünüm 1280 px genişliğindedir
- **WHEN** ziyaretçi makale sayfasını açar
- **THEN** her liste öğesinin hesaplanan `font-size` değeri `20px` olur
- **AND** tablonun her `th` ve `td` yazısının hesaplanan `font-size` değeri `20px` olur
- **AND** alıntı metninin hesaplanan `font-size` değeri `20px` olur

#### Scenario: AC-reading-preferences-023 Büyütünce liste, tablo ve alıntı da büyür
- **GIVEN** gövdesinde bir tablo, bir alıntı ve alıntı içinde bir liste olan makalede 1280 px genişlikte panel açıktır
- **WHEN** ziyaretçi `En büyük` butonuna basar
- **THEN** tablonun her `th` ve `td` yazısının hesaplanan `font-size` değeri `24px` olur
- **AND** alıntı metninin hesaplanan `font-size` değeri `24px` olur
- **AND** alıntı içindeki liste öğesinin hesaplanan `font-size` değeri `24px` olur
- **AND** tablo hücresinin ve liste öğesinin hesaplanan `line-height` değeri yazı boyutunun en az `1.4` katı olur

#### Scenario: AC-reading-preferences-024 Telefonda liste ve tablo boyu
- **GIVEN** gövdesinde bir liste ve bir tablo olan bir makale vardır, saklı seçim yoktur ve görünüm 390 px genişliğindedir
- **WHEN** ziyaretçi makale sayfasını açar
- **THEN** liste öğesinin hesaplanan `font-size` değeri `18px` olur
- **AND** tablo hücresinin hesaplanan `font-size` değeri `18px` olur

#### Scenario: AC-reading-preferences-026 Normal kademede kod boyu
- **GIVEN** gövdesinde bir paragraf içinde satır içi kod ve ayrıca bir kod bloğu olan bir makale vardır, saklı seçim yoktur ve görünüm 1280 px genişliğindedir
- **WHEN** ziyaretçi makale sayfasını açar
- **THEN** `pre code` yazısının hesaplanan `font-size` değeri `15px` olur
- **AND** satır içi `code` öğesinin hesaplanan `font-size` değeri `17.5px` olur

#### Scenario: AC-reading-preferences-027 Büyütünce kod da büyür
- **GIVEN** gövdesinde satır içi kod ve bir kod bloğu olan makalede 1280 px genişlikte panel açıktır
- **WHEN** ziyaretçi `En büyük` butonuna basar
- **THEN** `pre code` yazısının hesaplanan `font-size` değeri `19px` olur
- **AND** satır içi `code` öğesinin hesaplanan `font-size` değeri `21.5px` olur
- **AND** `pre code` yazısının hesaplanan `line-height` değeri yazı boyutunun en az `1.4` katı olur

### Requirement: Makale yazı tipi
Web uygulaması, `Düz` seçiliyken makale gövdesindeki paragraf ve listeleri tırnaksız (`sans-serif`), `Tırnaklı` seçiliyken gövde paragraflarını tırnaklı (`serif`) yazı tipiyle göstermelidir (SHALL). Seçim yoksa `Tırnaklı` geçerli olmalıdır (MUST). Makale başlığı ve yorumlar etkilenmemelidir (MUST NOT).

#### Scenario: AC-reading-preferences-015 Düz yazı tipine geçme
- **GIVEN** gövdesinde bir paragraf ve bir liste olan, yorumlu bir makalede panel açıktır
- **WHEN** ziyaretçi `Düz` butonuna basar
- **THEN** gövde paragrafının hesaplanan `font-family` değerindeki son ad `sans-serif` olur
- **AND** liste öğesinin hesaplanan `font-family` değerindeki son ad `sans-serif` olur
- **AND** makale başlığının ve yorum metninin `font-family` değerleri basmadan önceki değerleridir
- **AND** `Düz` butonunun `aria-pressed` değeri `true` olur

#### Scenario: AC-reading-preferences-016 Tırnaklıya dönme
- **GIVEN** ziyaretçi makale sayfasında `Düz` butonuna basmıştır ve panel açıktır
- **WHEN** `Tırnaklı` butonuna basar
- **THEN** gövde paragrafının hesaplanan `font-family` değerindeki son ad `serif` olur
- **AND** `Tırnaklı` butonunun `aria-pressed` değeri `true` olur

### Requirement: Zemin seçimi
`Zemin` grubu görünümü değiştirmelidir (SHALL): `Beyaz` açık temayı, `Kâğıt` açık temayı makale sayfasında `#f6efdf` zeminle, `Gece` koyu temayı göstermelidir. Seçim tema seçimini de saklamalıdır (MUST). Kâğıt zeminde sayfa, kart ve form zeminleri beyaz olmamalı, metin en az 4.5 kontrastla okunmalıdır (MUST). `hideCovers` açık değilse başlık bandı her zeminde kapak renginde kalmalıdır (MUST).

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

### Requirement: Kâğıt zeminde kenarlık ve ayraçlar
Web uygulaması, kâğıt zemin görünürken okuma ayarları panelinin kenarlığını ve makale sayfasının banner, `Sıradaki yazı`, yorum bölümü ve footer ayraçlarını `#e3d9c0` renginde çizmelidir (SHALL). Beyaz ve Gece zeminlerinde bu çizgiler kâğıt tonunu almamalıdır (MUST NOT).

#### Scenario: AC-reading-preferences-019 Kâğıt zeminde çizgiler kâğıt tonundadır
- **GIVEN** giriş yapmış kullanıcı açık temada, yorumu olan ve altında `Sıradaki yazı` bölümü görünen yayımlanmış bir makalede paneli açmıştır
- **WHEN** `Kâğıt` butonuna basar
- **THEN** okuma ayarları panelinin hesaplanan `border-top-color` değeri `rgb(227, 217, 192)` olur
- **AND** `.banner` öğesinin `border-top-color` ve `border-bottom-color` değerleri `rgb(227, 217, 192)` olur
- **AND** `footer` öğesinin `border-top-color` değeri `rgb(227, 217, 192)` olur
- **AND** `.next-article` içindeki `hr` öğesinin `border-top-color` değeri `rgb(227, 217, 192)` olur
- **AND** yorumların hemen üstündeki `hr` öğesinin `border-top-color` değeri `rgb(227, 217, 192)` olur
- **AND** yorum kartının `border-top-color` değeri `rgb(227, 217, 192)` olur
- **AND** yorum kartının `.card-footer` alanının `border-top-color` değeri `rgb(227, 217, 192)` olur

#### Scenario: AC-reading-preferences-020 Beyaz zeminde kâğıt tonu kalmaz
- **GIVEN** kâğıt zemin seçilidir ve ziyaretçi yorumu olan bir makalede paneli açmıştır
- **WHEN** `Beyaz` butonuna basar
- **THEN** panelin `border-top-color` değeri `rgb(227, 217, 192)` olmaz
- **AND** `.banner`, `footer` ve yorum kartının `border-top-color` değerleri `rgb(227, 217, 192)` olmaz

#### Scenario: AC-reading-preferences-021 Gece zemininde kâğıt tonu kalmaz
- **GIVEN** kâğıt zemin seçilidir ve ziyaretçi yorumu olan bir makalede paneli açmıştır
- **WHEN** `Gece` butonuna basar
- **THEN** panelin `border-top-color` değeri `rgb(227, 217, 192)` olmaz
- **AND** `.banner`, `footer` ve yorum kartının `border-top-color` değerleri `rgb(227, 217, 192)` olmaz

### Requirement: Tablo yazı tipi seçimine uyar
Web uygulaması, `Düz` seçiliyken makale gövdesindeki tablo yazısını tırnaksız (`sans-serif`), `Tırnaklı` seçiliyken tırnaklı (`serif`) yazı tipiyle göstermelidir (SHALL).

#### Scenario: AC-reading-preferences-025 Tabloda düz yazı tipi
- **GIVEN** gövdesinde bir tablo olan makalede panel açıktır ve hücrenin `font-family` değerindeki son ad `serif` olarak görünmektedir
- **WHEN** ziyaretçi `Düz` butonuna basar
- **THEN** tablonun her `th` ve `td` yazısının hesaplanan `font-family` değerindeki son ad `sans-serif` olur
