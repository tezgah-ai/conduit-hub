## MODIFIED Requirements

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

## ADDED Requirements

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
