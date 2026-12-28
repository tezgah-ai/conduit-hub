## MODIFIED Requirements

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
