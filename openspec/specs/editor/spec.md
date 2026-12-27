# editor Specification

## Purpose

Makale editörünün (`/editor` ve `/editor/:slug`) yazarken gösterdiği kapak önizlemesini ve yayım butonlarının yerleşimini tanımlar.

## Requirements

### Requirement: Editörde kapak önizlemesi
Web uygulaması editörde formun üstünde bir kapak (`.editor-page .cover`) göstermelidir (SHALL). Kapak `docs/design/kanal.html`'deki editör deseni olmalıdır (MUST): `art(başlık, 18, 5)`. Desen başlık yazıldıkça, kaydetmeden değişmelidir (MUST). Kapak süstür ve `aria-hidden="true"` taşımalıdır (MUST).

#### Scenario: AC-editor-001 Yeni makalede kapak görünür
- **GIVEN** giriş yapmış kullanıcının tarayıcı penceresi 1280x720'dir
- **WHEN** `/editor` adresini açar
- **THEN** `.editor-page .cover` öğesi `input[name="title"]` alanının üstünde görünür
- **AND** kapağın yüksekliği 220 px olur
- **AND** kapak `aria-hidden="true"` taşır ve içinde bir `svg` vardır
- **AND** kapağın zemin rengi `#0d5c3a` olur

#### Scenario: AC-editor-002 Başlık yazıldıkça desen değişir
- **GIVEN** kullanıcı `/editor` sayfasındadır ve `input[name="title"]` alanında `Okunabilir kod incelemesi` yazılıdır
- **WHEN** başlığı `Kuyruklar yalan söylemez` olarak değiştirir
- **THEN** kapağın `svg` içindeki `path` öğelerinin `d` değerleri öncekinden farklı olur
- **AND** adres `/editor` olarak kalır

#### Scenario: AC-editor-003 Aynı başlık aynı kapağı verir
- **GIVEN** başlığı `Okunabilir kod incelemesi` olan, etiketsiz bir makale vardır ve yazarı `/editor` sayfasında aynı başlığı yazıp kapağın `path` `d` değerlerini görmüştür
- **WHEN** yazar makalenin `/editor/<slug>` adresini açar
- **THEN** kapağın `path` öğelerinin `d` değerleri `/editor` sayfasında görülenlerle aynıdır

#### Scenario: AC-editor-004 Başlık boşken kapak durur
- **GIVEN** kullanıcı `/editor` sayfasında başlık yazmıştır
- **WHEN** başlık alanını tamamen siler
- **THEN** `.editor-page .cover` görünür kalır ve içinde bir `svg` vardır
- **AND** kapağın `path` `d` değerleri sayfanın boş açıldığı andaki değerlerdir

### Requirement: Kapağın rengi ilk etiketten gelir
Web uygulaması kapağın renklerini eklenmiş ilk etiketten `kanal.html`'deki `pal` kuralıyla seçmelidir (SHALL): zemin, `PAL` listesinin `hash(etiket) % 6` sırasındaki ilk rengidir. Hiç etiket yoksa listenin ilk renkleri kullanılmalıdır (MUST). Renkler açık ve koyu temada aynıdır.

#### Scenario: AC-editor-005 İlk etiket rengi belirler
- **GIVEN** kullanıcı `/editor` sayfasındadır ve hiç etiket eklememiştir
- **WHEN** `hash(etiket) % 6` değeri 0 olmayan bir etiketi yazıp Enter'a basar
- **THEN** kapağın zemin rengi o etiketin `PAL` sırasındaki ilk renk olur

#### Scenario: AC-editor-006 Sonraki etiket rengi değiştirmez, ilki silinince sıradaki geçerlidir
- **GIVEN** kullanıcı `/editor` sayfasında `PAL` sırası farklı iki etiketi art arda eklemiştir ve kapağın rengi ilkinindir
- **WHEN** ilk etiketi siler
- **THEN** kapağın zemin rengi ikinci etiketin rengi olur
- **AND** kalan etiket de silinince zemin rengi `#0d5c3a` olur

### Requirement: Editör butonlarının yerleşimi
Editörün butonları ekranın altına yapışık bir çubukta, `Makaleyi Yayımla`, `Taslak Kaydet`, `Makaleyi Zamanla` sırasıyla durmalıdır (SHALL). Butonlar en az 44 px yüksek olmalı ve aralarında en az 8 px boşluk bulunmalıdır (MUST). Yalnızca `Makaleyi Yayımla` dolu (`.btn-primary`) olmalıdır (MUST).

#### Scenario: AC-editor-007 Geniş ekranda butonlar ayrı durur
- **GIVEN** kullanıcının penceresi 1280x720'dir
- **WHEN** `/editor` adresini açar
- **THEN** soldan sağa `Makaleyi Yayımla`, `Taslak Kaydet` ve `Makaleyi Zamanla` butonları görünür
- **AND** yan yana iki buton arasında en az 8 px boşluk vardır
- **AND** her butonun yüksekliği en az 44 px'tir
- **AND** yalnızca `Makaleyi Yayımla` butonu `.btn-primary` sınıfını taşır

#### Scenario: AC-editor-008 Dar ekranda butonlar değmez
- **GIVEN** kullanıcının penceresi 360x740'tır
- **WHEN** `/editor` adresini açar
- **THEN** üç butonun hiçbiri bir diğeriyle üst üste binmez ve aralarında en az 8 px boşluk vardır
- **AND** her buton ekran genişliğinin içinde kalır ve en az 44 px yüksektir
- **AND** `Makaleyi Yayımla` butonu öteki iki butonun üstünde, tek başına bir satırdadır

#### Scenario: AC-editor-009 Uzun metinde butonlar erişilebilir kalır
- **GIVEN** kullanıcının penceresi 1280x720'dir ve `/editor` sayfasında `textarea[name="body"]` yüksekliği pencereden büyüktür
- **WHEN** sayfa en üstteyken ekrana bakar
- **THEN** `Makaleyi Yayımla` butonu kaydırmadan görünür
- **AND** sayfa en alta kaydırıldığında `input[name="publishAt"]` alanı buton çubuğunun üstünde, örtülmeden görünür
