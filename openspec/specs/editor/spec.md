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
Editörün butonları ekranın altına yapışık bir çubukta, `Makaleyi Yayımla`, `Taslak Kaydet`, `Makaleyi Zamanla`, `Önizle` sırasıyla durmalıdır (SHALL). Butonlar en az 44 px yüksek olmalı ve aralarında en az 8 px boşluk bulunmalıdır (MUST). Yalnızca `Makaleyi Yayımla` dolu (`.btn-primary`) olmalıdır (MUST).

#### Scenario: AC-editor-007 Geniş ekranda butonlar ayrı durur
- **GIVEN** kullanıcının penceresi 1280x720'dir
- **WHEN** `/editor` adresini açar
- **THEN** soldan sağa `Makaleyi Yayımla`, `Taslak Kaydet`, `Makaleyi Zamanla` ve `Önizle` butonları görünür
- **AND** yan yana iki buton arasında en az 8 px boşluk vardır
- **AND** her butonun yüksekliği en az 44 px'tir
- **AND** yalnızca `Makaleyi Yayımla` butonu `.btn-primary` sınıfını taşır

#### Scenario: AC-editor-008 Dar ekranda butonlar değmez
- **GIVEN** kullanıcının penceresi 360x740'tır
- **WHEN** `/editor` adresini açar
- **THEN** dört butonun hiçbiri bir diğeriyle üst üste binmez ve aralarında en az 8 px boşluk vardır
- **AND** her buton ekran genişliğinin içinde kalır ve en az 44 px yüksektir
- **AND** `Makaleyi Yayımla` butonu öteki üç butonun üstünde, tek başına bir satırdadır

#### Scenario: AC-editor-009 Uzun metinde butonlar erişilebilir kalır
- **GIVEN** kullanıcının penceresi 1280x720'dir ve `/editor` sayfasında `textarea[name="body"]` yüksekliği pencereden büyüktür
- **WHEN** sayfa en üstteyken ekrana bakar
- **THEN** `Makaleyi Yayımla` butonu kaydırmadan görünür
- **AND** sayfa en alta kaydırıldığında `input[name="publishAt"]` alanı buton çubuğunun üstünde, örtülmeden görünür

### Requirement: Yazılanın tarayıcıda saklanması
Editör, formdaki değerler açılıştakinden farklıyken başlığı, açıklamayı, gövdeyi, etiketleri, seri adını ve yayın zamanını en geç 1 saniye içinde tarayıcıda saklamalıdır (SHALL). Yeni makalenin ve düzenlenen her makalenin kopyası ayrıdır. Kopya varken sayfa açılınca `Kaydedilmemiş yazın var` uyarısı `Geri getir` ve `At` butonlarıyla görünmeli (MUST), seçim yapılana kadar form kilitli kalmalıdır (MUST).

#### Scenario: AC-editor-010 Sekme kapanınca yazı için uyarı çıkar
- **GIVEN** yazar `/editor` sayfasında başlık, açıklama ve gövde yazmış, 1 saniye beklemiş ve sekmeyi kaydetmeden kapatmıştır
- **WHEN** aynı tarayıcıda `/editor` adresini yeniden açar
- **THEN** `Kaydedilmemiş yazın var` metni `Geri getir` ve `At` butonlarıyla görünür
- **AND** `input[name="title"]` alanı boştur
- **AND** `input[name="title"]`, `textarea[name="body"]` ve `Makaleyi Yayımla` butonu devre dışıdır

#### Scenario: AC-editor-011 Geri getirmek bütün alanları doldurur
- **GIVEN** yazar `/editor` sayfasında başlık, açıklama, gövde, bir etiket, seri adı ve yayın zamanı girmiş, sonra sayfayı kaydetmeden yenilemiştir
- **WHEN** `Geri getir` butonuna basar
- **THEN** başlık, açıklama, gövde, seri adı ve yayın zamanı alanları girilen değerleri gösterir
- **AND** `.tag-list` girilen etiketi gösterir
- **AND** uyarı kaybolur ve form alanları yazılabilir olur

#### Scenario: AC-editor-012 Atmak kopyayı siler
- **GIVEN** yazar `/editor` sayfasında `Kaydedilmemiş yazın var` uyarısını görmektedir
- **WHEN** `At` butonuna basar
- **THEN** uyarı kaybolur ve form boş, yazılabilir olur
- **AND** sayfa yenilenince uyarı görünmez

#### Scenario: AC-editor-013 Seçim yapmadan ayrılmak kopyayı korur
- **GIVEN** yazar `/editor` sayfasında `Kaydedilmemiş yazın var` uyarısını görmektedir
- **WHEN** hiçbir butona basmadan sayfayı yeniler
- **THEN** uyarı yine görünür
- **AND** `Geri getir` butonuna basınca yazılan gövde `textarea[name="body"]` alanında görünür

#### Scenario: AC-editor-014 Boşaltılan yazı saklanmaz
- **GIVEN** yazar `/editor` sayfasında başlık yazıp 1 saniye beklemiştir
- **WHEN** başlığı tamamen siler, 1 saniye bekler ve sayfayı yeniler
- **THEN** `Kaydedilmemiş yazın var` uyarısı görünmez

#### Scenario: AC-editor-015 Düzenlenen makalenin kopyası ayrıdır
- **GIVEN** yazar yayımlanmış makalesinin `/editor/<slug>` sayfasında gövdeyi değiştirmiş, 1 saniye beklemiş ve sekmeyi kaydetmeden kapatmıştır
- **WHEN** aynı tarayıcıda `/editor/<slug>` adresini yeniden açar
- **THEN** uyarı görünür ve `textarea[name="body"]` makalenin kayıtlı gövdesini gösterir
- **AND** `Geri getir` butonuna basınca `textarea[name="body"]` değiştirilen gövdeyi gösterir
- **AND** `/editor` adresinde uyarı görünmez

### Requirement: Kaydedilen yazının kopyasının silinmesi
Yayımlama, taslak kaydetme ya da zamanlama başarılı olunca editör o yazının saklanan kopyasını silmelidir (SHALL). Kayıt reddedilirse ya da tamamlanamazsa kopya korunmalıdır (MUST).

#### Scenario: AC-editor-016 Yayımlanan yazı için uyarı çıkmaz
- **GIVEN** yazar `/editor` sayfasında zorunlu alanları doldurup 1 saniye beklemiştir
- **WHEN** `Makaleyi Yayımla` butonuna basar, makale sayfası açılınca `/editor` adresine döner
- **THEN** `Kaydedilmemiş yazın var` uyarısı görünmez
- **AND** `input[name="title"]` alanı boştur

#### Scenario: AC-editor-017 Taslağa kaydedilen yazı için uyarı çıkmaz
- **GIVEN** yazar `/editor` sayfasında zorunlu alanları doldurup 1 saniye beklemiştir
- **WHEN** `Taslak Kaydet` butonuna basar, makale sayfası açılınca `/editor` adresine döner
- **THEN** `Kaydedilmemiş yazın var` uyarısı görünmez

#### Scenario: AC-editor-018 Düzenleme kaydedilince uyarı çıkmaz
- **GIVEN** yazar makalesinin `/editor/<slug>` sayfasında gövdeyi değiştirip 1 saniye beklemiştir
- **WHEN** `Makaleyi Yayımla` butonuna basar, makale sayfası açılınca `/editor/<slug>` adresine döner
- **THEN** uyarı görünmez
- **AND** `textarea[name="body"]` kaydedilen yeni gövdeyi gösterir

#### Scenario: AC-editor-019 Reddedilen kayıtta kopya korunur
- **GIVEN** yazar `/editor` sayfasında açıklamayı boş bırakıp başlık ve gövde yazmış, `Makaleyi Yayımla` butonuna basıp `.error-messages` listesini görmüştür
- **WHEN** sayfayı yeniler
- **THEN** `Kaydedilmemiş yazın var` uyarısı görünür

### Requirement: Saklanan kopya yalnızca yazan hesaba aittir
Editör saklanan kopyayı yalnızca onu yazan hesaba göstermelidir (SHALL). Çıkış yapmak kopyayı silmemelidir (MUST NOT). Hesap bu tarayıcıdan silinince hesabın buradaki kopyaları silinmelidir (MUST).

#### Scenario: AC-editor-020 Başka hesap kopyayı görmez
- **GIVEN** birinci yazar `/editor` sayfasında başlık yazıp 1 saniye beklemiş ve çıkış yapmıştır
- **WHEN** aynı tarayıcıda ikinci kullanıcı giriş yapıp `/editor` adresini açar
- **THEN** `Kaydedilmemiş yazın var` uyarısı görünmez
- **AND** `input[name="title"]` alanı boştur

#### Scenario: AC-editor-021 Yazar yeniden giriş yapınca kopyasını bulur
- **GIVEN** yazar `/editor` sayfasında başlık yazıp 1 saniye beklemiş ve çıkış yapmıştır
- **WHEN** aynı tarayıcıda yeniden giriş yapıp `/editor` adresini açar
- **THEN** `Kaydedilmemiş yazın var` uyarısı görünür

### Requirement: Yazının önizlemesi
`Önizle` butonu formun yerine `.editor-preview` alanını göstermelidir (SHALL). Alan; başlığı, açıklamayı, yazarın adını, okuma süresini, kapağı, gövdeyi ve etiketleri makale sayfasındaki görünümle göstermelidir (MUST). Kaydedilmiş kopya seçim beklerken `Önizle` devre dışı olmalıdır (MUST).

#### Scenario: AC-editor-022 Önizleme yazıyı makale gibi gösterir
- **GIVEN** yazar `/editor` sayfasında başlık, açıklama, `## Ara başlık` ve `**kalın**` içeren bir gövde ile bir etiket girmiştir
- **WHEN** `Önizle` butonuna basar
- **THEN** `.editor-preview .banner` içinde başlık `h1` olarak, açıklama ve yazarın kullanıcı adı görünür
- **AND** `.editor-preview .banner` içinde `1 dk okuma` yazar
- **AND** `.editor-preview .article-content` içinde `Ara başlık` bir `h2`, `kalın` bir `strong` öğesidir
- **AND** `.editor-preview .tag-list` girilen etiketi gösterir
- **AND** `input[name="title"]` ve `textarea[name="body"]` alanları görünmez
- **AND** adres `/editor` olarak kalır

#### Scenario: AC-editor-023 Önizlemenin kapağı yayımlanan kapakla aynıdır
- **GIVEN** yazar `/editor` sayfasında zorunlu alanları ve bir etiketi girip `Önizle` butonuna basmış, `.editor-preview .banner .cover` öğesinin `path` `d` değerlerini ve zemin rengini görmüştür
- **WHEN** `Yazmaya dön` butonuna, ardından `Makaleyi Yayımla` butonuna basar
- **THEN** makale sayfasındaki `.banner .cover` öğesinin `path` `d` değerleri önizlemedekilerle aynıdır
- **AND** kapağın zemin rengi önizlemedekiyle aynıdır

#### Scenario: AC-editor-024 Kapakları gizleyen yazar önizlemede kapağı görür
- **GIVEN** giriş yapmış yazar ayarlarında kapakları gizlemiştir ve `/editor` sayfasında başlık yazmıştır
- **WHEN** `Önizle` butonuna basar
- **THEN** `.editor-preview .banner .cover` öğesi görünür

#### Scenario: AC-editor-025 Ham HTML metin olarak görünür
- **GIVEN** yazar `/editor` sayfasında gövdeye `<b id="ham">metin</b>` yazmıştır
- **WHEN** `Önizle` butonuna basar
- **THEN** `.editor-preview .article-content` içinde `<b id="ham">metin</b>` düz metin olarak görünür
- **AND** sayfada `#ham` öğesi yoktur

#### Scenario: AC-editor-026 Boş form da önizlenir
- **GIVEN** yazar `/editor` sayfasını açmış ve hiçbir şey yazmamıştır
- **WHEN** `Önizle` butonuna basar
- **THEN** `.editor-preview` içinde `Yazmaya dön` butonu ve bir kapak görünür
- **AND** `.error-messages` listesi görünmez

#### Scenario: AC-editor-027 Kopya seçim beklerken önizleme kapalıdır
- **GIVEN** yazar `/editor` sayfasında `Kaydedilmemiş yazın var` uyarısını görmektedir
- **WHEN** `Önizle` butonuna bakar
- **THEN** buton devre dışıdır

#### Scenario: AC-editor-028 Önizlemedeki link yazıyı kapatmaz
- **GIVEN** yazar gövdesinde bir link olan yazının önizlemesindedir
- **WHEN** linke tıklar
- **THEN** link yeni bir sekmede açılır
- **AND** ilk sekmede `.editor-preview` görünmeye devam eder

### Requirement: Önizlemeden yazmaya dönüş
Önizlemede, kaydırmadan görünen bir `Yazmaya dön` butonu olmalıdır (SHALL). Buton formu bütün alanları, henüz eklenmemiş etiket metni ve sayfanın kaydırma konumu önizlemeden önceki gibi geri getirmelidir (MUST).

#### Scenario: AC-editor-029 Yazılanlar yerinde durur
- **GIVEN** yazar `/editor` sayfasında başlık, açıklama, gövde, bir etiket, seri adı ve yayın zamanı girmiş, etiket alanına Enter'a basmadan `yarım` yazmış ve `Önizle` butonuna basmıştır
- **WHEN** `Yazmaya dön` butonuna basar
- **THEN** başlık, açıklama, gövde, seri adı ve yayın zamanı alanları girilen değerleri gösterir
- **AND** `.editor-page .tag-list` girilen etiketi gösterir
- **AND** etiket alanında `yarım` yazılıdır
- **AND** `.editor-preview` görünmez

#### Scenario: AC-editor-030 Uzun yazıda kalınan yere dönülür
- **GIVEN** yazarın penceresi 1280x720'dir, `/editor` sayfasındaki gövde pencereden uzundur ve yazar sayfayı en alta kaydırmıştır
- **WHEN** `Önizle` butonuna basar, sonra kaydırmadan görünen `Yazmaya dön` butonuna basar
- **THEN** sayfanın kaydırma konumu `Önizle` butonuna basmadan önceki konumdur

### Requirement: Önizleme hiçbir şeyi kaydetmez
Önizlemeyi açmak ve kapatmak sunucuya makale kaydetmemeli ya da var olan makaleyi değiştirmemelidir (MUST NOT). Tarayıcıda saklanan kopya önizlemeden etkilenmemelidir (MUST NOT).

#### Scenario: AC-editor-031 Yeni yazı önizlenince makale oluşmaz
- **GIVEN** yazar `/editor` sayfasında zorunlu alanları doldurmuştur
- **WHEN** `Önizle` butonuna, ardından `Yazmaya dön` butonuna basar
- **THEN** tarayıcı `/api/articles` altına hiçbir `POST` ya da `PUT` isteği göndermez
- **AND** yazarın profilinde bu başlıkla bir makale görünmez

#### Scenario: AC-editor-032 Düzenlenen makale önizlemeyle değişmez
- **GIVEN** yazar yayımlanmış makalesinin `/editor/<slug>` sayfasında gövdeyi değiştirmiştir
- **WHEN** `Önizle` butonuna basar
- **THEN** `.editor-preview .article-content` değiştirilen gövdeyi gösterir
- **AND** `GET /api/articles/<slug>` cevabındaki `article.body` kayıtlı eski gövdedir
