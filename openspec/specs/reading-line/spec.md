# reading-line Specification

## Purpose

Makale sayfasında okuyucunun yazının neresinde olduğunu ekranın üstündeki ince bir çizgiyle görmesini tanımlar.

## Requirements

### Requirement: Makale sayfasında ilerleme çizgisi
Web uygulaması, makale sayfasında ekranın üst kenarında sabit, 3 px yüksekliğinde ve ekran genişliğinde bir `.reading-line` öğesi göstermelidir (SHALL). Öğe `Okuma ilerlemesi` adlı bir `progressbar` olmalı, `aria-valuenow` 0-100 tam sayısını taşımalıdır (MUST). İçindeki `.reading-line-fill` soldan başlamalı ve genişliği ekranın bu yüzdesi olmalıdır (MUST).

#### Scenario: AC-reading-line-001 Açılışta çizgi boştur
- **GIVEN** gövdesi ekranın birkaç katı uzunluğunda yayımlanmış bir makale vardır
- **WHEN** oturumsuz ziyaretçi makale sayfasını açar
- **THEN** `Okuma ilerlemesi` adlı `progressbar` öğesinin `aria-valuenow` değeri `0` olur
- **AND** `.reading-line` öğesinin üst kenarı ekranın üst kenarındadır
- **AND** `.reading-line` öğesinin yüksekliği 3 px'tir
- **AND** `.reading-line-fill` öğesinin genişliği 0 px'tir

### Requirement: Çizgi gövdedeki ilerlemeyi gösterir
Çizginin değeri, sayfanın kaydırılan mesafesinin, gövdenin (`.article-content`) sonunu ekranın alt kenarına getiren mesafeye oranı olmalıdır (SHALL). Değer 0 ile 100 arasında kalmalı, yukarı kaydırınca azalmalıdır (MUST). Etiketler ve yorumlar hesaba katılmamalıdır (MUST NOT).

#### Scenario: AC-reading-line-002 Yazının ortası
- **GIVEN** ziyaretçi gövdesi ekranın birkaç katı uzunluğunda bir makalenin sayfasındadır
- **WHEN** gövdenin sonunu ekranın alt kenarına getiren mesafenin yarısı kadar kaydırır
- **THEN** `aria-valuenow` değeri `45` ile `55` arasında olur
- **AND** `.reading-line-fill` genişliği ekran genişliğinin yüzde 45'i ile 55'i arasında olur
- **AND** `.reading-line` öğesinin üst kenarı ekranın üst kenarında kalır

#### Scenario: AC-reading-line-003 Yorumlar ilerlemeye sayılmaz
- **GIVEN** ziyaretçi uzun gövdeli ve altında ekrandan uzun yorumları olan bir makalenin sayfasındadır
- **WHEN** gövdenin sonu ekranın alt kenarına gelene kadar kaydırır
- **THEN** `aria-valuenow` değeri `100` olur
- **AND** `.reading-line-fill` genişliği ekran genişliğine eşittir
- **AND** sayfanın en sonuna kaydırınca değer `100` kalır

#### Scenario: AC-reading-line-004 Yukarı dönünce çizgi geri gider
- **GIVEN** ziyaretçi uzun bir makaleyi gövdenin sonuna kadar kaydırmıştır ve değer `100` olmuştur
- **WHEN** sayfanın en üstüne döner
- **THEN** `aria-valuenow` değeri `0` olur

### Requirement: Çizgi yalnızca kaydırılacak gövde varken görünür
Web uygulaması, sayfa en üstteyken gövdenin sonu ekrana sığıyorsa `.reading-line` öğesini göstermemelidir (MUST NOT). Ekran boyutu ya da gövdenin yüksekliği değişince çizginin varlığı ve değeri, kaydırma beklemeden güncellenmelidir (SHALL). Makale sayfası dışındaki sayfalarda çizgi bulunmamalıdır (MUST NOT).

#### Scenario: AC-reading-line-005 Ekrana sığan yazıda çizgi yoktur
- **GIVEN** gövdesi tek kısa cümle olan, altında ekrandan uzun yorumları olan bir makale vardır
- **WHEN** ziyaretçi makale sayfasını açıp sayfanın en sonuna kaydırır
- **THEN** sayfada `.reading-line` öğesi bulunmaz

#### Scenario: AC-reading-line-006 Ekran küçülünce çizgi çıkar
- **GIVEN** ziyaretçi, gövdesi 2000 px yüksekliğindeki ekrana sığan ama 400 px'e sığmayan bir makalenin sayfasındadır ve çizgi yoktur
- **WHEN** ekran yüksekliği 400 px yapılır
- **THEN** `aria-valuenow` değeri `0` olan `.reading-line` öğesi sayfada bulunur

#### Scenario: AC-reading-line-007 Başka sayfaya geçince çizgi kalkar
- **GIVEN** ziyaretçi uzun bir makalenin sayfasındadır ve çizgi vardır
- **WHEN** `.navbar-brand` linkine basar
- **THEN** ana sayfada `.reading-line` öğesi bulunmaz
