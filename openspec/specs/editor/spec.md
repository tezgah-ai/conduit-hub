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

### Requirement: Biçimlendirme düğmeleri
Editör, `textarea[name="body"]` alanının üstünde, `Biçimlendirme` adlı bir araç çubuğunda (`role="toolbar"`) `Kalın`, `Eğik`, `Başlık`, `Liste` ve `Link` butonlarını (`.btn`) bu sırayla göstermelidir (SHALL). Butonlar formu göndermemeli (MUST NOT), gövde alanı devre dışıyken devre dışı olmalıdır (MUST).

#### Scenario: AC-editor-033 Düğmeler gövdenin üstünde görünür
- **GIVEN** giriş yapmış yazarın penceresi 1280x720'dir
- **WHEN** `/editor` adresini açar
- **THEN** `Biçimlendirme` araç çubuğunda soldan sağa `Kalın`, `Eğik`, `Başlık`, `Liste` ve `Link` butonları görünür
- **AND** araç çubuğu `textarea[name="body"]` alanının üstündedir

#### Scenario: AC-editor-034 Düzenleme sayfasında ve telefonda da kullanılır
- **GIVEN** yazarın yayımlanmış bir makalesi vardır ve penceresi 360x740'tır
- **WHEN** makalenin `/editor/<slug>` adresini açar
- **THEN** beş butonun her biri ekran genişliğinin içinde kalır
- **AND** her butonun yüksekliği ve genişliği en az 44 px'tir
- **AND** hiçbir iki buton üst üste binmez ve aralarında en az 8 px boşluk vardır

#### Scenario: AC-editor-035 Kopya seçim beklerken düğmeler kapalıdır
- **GIVEN** yazar `/editor` sayfasında `Kaydedilmemiş yazın var` uyarısını görmektedir
- **WHEN** biçimlendirme butonlarına bakar
- **THEN** beş butonun hepsi devre dışıdır

### Requirement: Kalın ve eğik düğmeleri
`Kalın` seçili metni `**`, `Eğik` ise `*` işaretleri arasına almalı; metin o biçimdeyse aynı buton yalnızca kendi işaretini kaldırmalıdır (SHALL). Seçimin baş ve sonundaki boşluklar işaretlerin dışında kalmalı, işlemden sonra aynı metin seçili olmalıdır (MUST). Yazarın düz yıldızları (iki yanı boşluk, `\*`, satır içi kodda ya da eşi olmayan) silinmemelidir (MUST NOT).

#### Scenario: AC-editor-036 Seçili kelime kalın olur
- **GIVEN** `textarea[name="body"]` içinde `Bu kedi güzel` yazılıdır ve `kedi` seçilidir
- **WHEN** yazar `Kalın` butonuna basar
- **THEN** gövde `Bu **kedi** güzel` olur
- **AND** seçili metin `kedi` olur
- **AND** adres `/editor` olarak kalır

#### Scenario: AC-editor-037 İkinci basış geri döndürür
- **GIVEN** yazar `Bu kedi güzel` gövdesinde `kedi` kelimesini seçip `Kalın` butonuna basmıştır
- **WHEN** `Kalın` butonuna yeniden basar
- **THEN** gövde `Bu kedi güzel` olur
- **AND** seçili metin `kedi` olur

#### Scenario: AC-editor-038 İşaretlerle birlikte seçilen metin de geri döner
- **GIVEN** gövdede `Bu **kedi** güzel` yazılıdır ve `**kedi**` seçilidir
- **WHEN** yazar `Kalın` butonuna basar
- **THEN** gövde `Bu kedi güzel` olur

#### Scenario: AC-editor-039 Eğik, kalını bozmadan açılıp kapanır
- **GIVEN** gövdede `Bu **kedi** güzel` yazılıdır ve `kedi` seçilidir
- **WHEN** yazar `Eğik` butonuna basar
- **THEN** gövde `Bu ***kedi*** güzel` olur
- **AND** `Eğik` butonuna yeniden basınca gövde `Bu **kedi** güzel` olur

#### Scenario: AC-editor-040 Seçimdeki boşluk işaretin dışında kalır
- **GIVEN** gövdede `Bu kedi güzel` yazılıdır ve sondaki boşlukla birlikte `kedi ` seçilidir
- **WHEN** yazar `Kalın` butonuna basar
- **THEN** gövde `Bu **kedi** güzel` olur

#### Scenario: AC-editor-041 Birden çok paragraf ayrı ayrı işaretlenir
- **GIVEN** gövdede aralarında boş satır olan `bir` ve `iki` satırları vardır ve tüm gövde seçilidir
- **WHEN** yazar `Kalın` butonuna basar
- **THEN** satırlar `**bir**` ve `**iki**` olur, boş satır boş kalır
- **AND** `Kalın` butonuna yeniden basınca gövde ilk hâline döner

#### Scenario: AC-editor-064 Eğik çarpım işaretini silmez
- **GIVEN** gövdede `5 * 3` yazılıdır ve tamamı seçilidir
- **WHEN** yazar `Eğik` butonuna basar
- **THEN** gövde `*5 * 3*` olur
- **AND** seçili metin `5 * 3` olur
- **AND** `Önizle` butonuna basınca `.editor-preview .article-content` içindeki `em` öğesinin metni `5 * 3` olur

#### Scenario: AC-editor-065 Çarpım işaretli metinde eğik geri alınır
- **GIVEN** yazar `5 * 3` gövdesinin tamamını seçip `Eğik` butonuna basmıştır
- **WHEN** `Eğik` butonuna yeniden basar
- **THEN** gövde `5 * 3` olur
- **AND** seçili metin `5 * 3` olur

#### Scenario: AC-editor-066 Kaçışlı yıldızlar korunur
- **GIVEN** gövdede `\*yıldız\*` yazılıdır ve tamamı seçilidir
- **WHEN** yazar `Eğik` butonuna basar
- **THEN** gövde `*\*yıldız\**` olur
- **AND** `Eğik` butonuna yeniden basınca gövde `\*yıldız\*` olur

#### Scenario: AC-editor-067 Biçim işareti birleşir, düz yıldız kalır
- **GIVEN** gövdede `*kedi* ve 5 * 3` yazılıdır ve tamamı seçilidir
- **WHEN** yazar `Eğik` butonuna basar
- **THEN** gövde `*kedi ve 5 * 3*` olur

#### Scenario: AC-editor-068 Kalın, boşluklu çift yıldızı silmez
- **GIVEN** gövdede `2 ** 3` yazılıdır ve tamamı seçilidir
- **WHEN** yazar `Kalın` butonuna basar
- **THEN** gövde `**2 ** 3**` olur
- **AND** `Kalın` butonuna yeniden basınca gövde `2 ** 3` olur

#### Scenario: AC-editor-069 Eşi olmayan bitişik yıldız korunur
- **GIVEN** gövdede `5*3` yazılıdır ve tamamı seçilidir
- **WHEN** yazar `Eğik` butonuna basar
- **THEN** gövde `*5*3*` olur
- **AND** `Eğik` butonuna yeniden basınca gövde `5*3` olur

#### Scenario: AC-editor-070 Seçimin ucundaki düz yıldız işaretin dışında kalır
- **GIVEN** gövdede `5 * 3` yazılıdır ve `5 *` seçilidir
- **WHEN** yazar `Eğik` butonuna basar
- **THEN** gövde `*5* * 3` olur
- **AND** seçili metin `5` olur

#### Scenario: AC-editor-071 Satır içi koddaki yıldızlar korunur
- **GIVEN** gövdede `` `a*b*c` notu `` yazılıdır ve tamamı seçilidir
- **WHEN** yazar `Eğik` butonuna basar
- **THEN** gövde `` *`a*b*c` notu* `` olur

### Requirement: Seçim yokken kalın ve eğik
Seçim yokken imleç bir kelimenin içindeyse `Kalın` ve `Eğik` o kelimeye uygulanmalıdır (SHALL). İmleç kelime içinde değilse işaretler arasında `kalın metin` ya da `eğik metin` eklenmeli ve eklenen metin seçili olmalıdır (MUST).

#### Scenario: AC-editor-042 Boş gövdede örnek metin eklenir
- **GIVEN** yazar `/editor` sayfasını açmış ve boş gövde alanına tıklamıştır
- **WHEN** `Kalın` butonuna basar ve `merhaba` yazar
- **THEN** gövde `**merhaba**` olur

#### Scenario: AC-editor-043 İmlecin olduğu kelime işaretlenir
- **GIVEN** gövdede `Bu kedi güzel` yazılıdır ve imleç `ke` ile `di` arasındadır
- **WHEN** yazar `Eğik` butonuna basar
- **THEN** gövde `Bu *kedi* güzel` olur

### Requirement: Başlık ve liste düğmeleri
`Başlık` seçimin ya da imlecin bulunduğu satırların başına `## `, `Liste` ise `- ` koymalı; boş satırlar atlanmalıdır (SHALL). Satırların hepsi o biçimdeyse aynı buton işareti kaldırmalıdır (MUST). Bir satır aynı anda hem başlık hem liste işareti almamalı, yenisi eskisinin yerine geçmelidir (MUST).

#### Scenario: AC-editor-044 Satır başlık olur ve geri döner
- **GIVEN** gövdede `Giriş` ve `metin` satırları vardır ve `Giriş` satırındaki `ri` seçilidir
- **WHEN** yazar `Başlık` butonuna basar
- **THEN** ilk satır `## Giriş` olur ve ikinci satır `metin` kalır
- **AND** `Başlık` butonuna yeniden basınca ilk satır `Giriş` olur

#### Scenario: AC-editor-045 Başka düzeydeki başlık düz yazıya döner
- **GIVEN** gövdede `### Alt başlık` yazılıdır ve imleç bu satırdadır
- **WHEN** yazar `Başlık` butonuna basar
- **THEN** gövde `Alt başlık` olur

#### Scenario: AC-editor-046 Seçili satırlar liste olur ve geri döner
- **GIVEN** gövdede `elma` ve `armut` satırları vardır ve ikisi de seçilidir
- **WHEN** yazar `Liste` butonuna basar
- **THEN** satırlar `- elma` ve `- armut` olur
- **AND** `Liste` butonuna yeniden basınca satırlar `elma` ve `armut` olur

#### Scenario: AC-editor-047 Yarısı liste olan seçim tamamlanır
- **GIVEN** gövdede `- elma` ve `armut` satırları vardır ve ikisi de seçilidir
- **WHEN** yazar `Liste` butonuna basar
- **THEN** satırlar `- elma` ve `- armut` olur

#### Scenario: AC-editor-048 Liste işareti başlığın yerine geçer
- **GIVEN** gövdede `## Meyveler` yazılıdır ve imleç bu satırdadır
- **WHEN** yazar `Liste` butonuna basar
- **THEN** gövde `- Meyveler` olur

#### Scenario: AC-editor-049 Boş satırda örnek metin eklenir
- **GIVEN** yazar boş gövde alanına tıklamıştır
- **WHEN** `Liste` butonuna basar ve `elma` yazar
- **THEN** gövde `- elma` olur

### Requirement: Link düğmesi
`Link` seçili metni `[metin](https://)` yapmalı ve `https://` kısmını seçili bırakmalıdır (SHALL). İmleç ya da seçim var olan bir linkin içindeyse buton linki yalnızca metnine döndürmelidir (MUST). Metninde bir düzey köşeli parantez ya da resim olan link de tek linktir (MUST). Seçim yoksa `link metni` eklenip seçilmelidir (MUST). Birden çok satırlık seçimde gövde değişmemelidir (MUST NOT).

#### Scenario: AC-editor-050 Seçili kelime link olur
- **GIVEN** gövdede `Belgeye bak` yazılıdır ve `Belgeye` seçilidir
- **WHEN** yazar `Link` butonuna basar ve `https://example.com` yazar
- **THEN** gövde `[Belgeye](https://example.com) bak` olur

#### Scenario: AC-editor-051 İkinci basış linki kaldırır
- **GIVEN** yazar `Belgeye bak` gövdesinde `Belgeye` kelimesini seçip `Link` butonuna basmıştır
- **WHEN** `Link` butonuna yeniden basar
- **THEN** gövde `Belgeye bak` olur
- **AND** seçili metin `Belgeye` olur

#### Scenario: AC-editor-052 Seçim yokken link kalıbı eklenir
- **GIVEN** yazar boş gövde alanına tıklamıştır
- **WHEN** `Link` butonuna basar
- **THEN** gövde `[link metni](https://)` olur
- **AND** seçili metin `link metni` olur

#### Scenario: AC-editor-053 Çok satırlı seçim link olmaz
- **GIVEN** gövdede `bir` ve `iki` satırları vardır ve ikisi de seçilidir
- **WHEN** yazar `Link` butonuna basar
- **THEN** gövde değişmez

#### Scenario: AC-editor-061 Köşeli parantezli link metnine döner
- **GIVEN** gövdede `Bak [[1] kaynak](https://a.com) burada` yazılıdır ve imleç `kaynak` kelimesinin içindedir
- **WHEN** yazar `Link` butonuna basar
- **THEN** gövde `Bak [1] kaynak burada` olur
- **AND** seçili metin `[1] kaynak` olur

#### Scenario: AC-editor-062 Resimli linkin adresindeyken resim kalır
- **GIVEN** gövdede `[![kedi](r.png)](https://b.com)` yazılıdır ve imleç `https://b.com` adresinin içindedir
- **WHEN** yazar `Link` butonuna basar
- **THEN** gövde `![kedi](r.png)` olur
- **AND** seçili metin `![kedi](r.png)` olur

#### Scenario: AC-editor-063 Resimli linkin resmindeyken resim kalır
- **GIVEN** gövdede `[![kedi](r.png)](https://b.com)` yazılıdır ve imleç `kedi` kelimesinin içindedir
- **WHEN** yazar `Link` butonuna basar
- **THEN** gövde `![kedi](r.png)` olur
- **AND** seçili metin `![kedi](r.png)` olur

### Requirement: Düğmeyle yapılan değişiklik yazmak gibidir
Biçimlendirme butonuyla yapılan değişiklikten sonra klavye odağı `textarea[name="body"]` alanında olmalıdır (SHALL). Değişiklik `Ctrl+Z` ile geri alınabilmeli, önizlemeye ve tarayıcıda saklanan kopyaya elle yazılan metin gibi yansımalıdır (MUST).

#### Scenario: AC-editor-054 Ctrl+Z düğmenin değişikliğini geri alır
- **GIVEN** yazar gövdeye `Bu kedi güzel` yazmış, `kedi` kelimesini seçip `Kalın` butonuna basmıştır
- **WHEN** `Ctrl+Z` tuşlarına basar
- **THEN** gövde `Bu kedi güzel` olur

#### Scenario: AC-editor-055 Önizleme ve saklanan kopya değişikliği görür
- **GIVEN** yazar gövdeye `kedi` yazmış, kelimeyi seçip `Kalın` butonuna basmıştır
- **WHEN** `Önizle` butonuna basar
- **THEN** `.editor-preview .article-content` içinde `kedi` bir `strong` öğesidir
- **AND** sayfa yenilenip `Geri getir` butonuna basılınca gövde `**kedi**` olur

### Requirement: Yayımlanan yazının saklanan kopyası
Düzenlenen makalenin saklanan kopyası, makale elle ya da zamanı gelince yayımlandıktan sonra da `/editor/<slug>` sayfasında `Kaydedilmemiş yazın var` uyarısıyla sunulmalıdır (SHALL). Yayımlanmış makalede kopyanın yayın zamanı yok sayılmalıdır (MUST).

#### Scenario: AC-editor-056 Elle yayımlanan taslağın yazılanı geri gelir
- **GIVEN** yazar taslağının `/editor/<slug>` sayfasında gövdeyi değiştirmiş, 1 saniye beklemiş, sekmeyi kaydetmeden kapatmıştır ve taslak sonra `PUT /api/articles/<slug>` ile `draft: false` gönderilerek yayımlanmıştır
- **WHEN** aynı tarayıcıda `/editor/<slug>` adresini yeniden açar
- **THEN** `Kaydedilmemiş yazın var` uyarısı görünür
- **AND** `textarea[name="body"]` yayımlanan gövdeyi gösterir
- **AND** `Geri getir` butonuna basınca `textarea[name="body"]` değiştirilen gövdeyi gösterir

#### Scenario: AC-editor-057 Zamanı gelip yayımlanan yazının yazılanı geri gelir
- **GIVEN** yazar birkaç saniye sonrasına zamanlanmış yazısının `/editor/<slug>` sayfasında başlığı ve gövdeyi değiştirmiş, 1 saniye beklemiş, sekmeyi kaydetmeden kapatmıştır ve yayın zamanı geçmiştir
- **WHEN** `/editor/<slug>` adresini yeniden açıp `Geri getir` butonuna basar
- **THEN** `input[name="title"]` ve `textarea[name="body"]` değiştirilen değerleri gösterir
- **AND** `input[name="publishAt"]` alanı ve `Taslak Kaydet` butonu görünmez

#### Scenario: AC-editor-058 Geri getirilen yazı yayımlanmış makaleye kaydedilir
- **GIVEN** yazar yayımlanan yazısının editöründe `Geri getir` butonuna basmıştır
- **WHEN** `Makaleyi Yayımla` butonuna basar
- **THEN** makale sayfası geri getirilen gövdeyi gösterir
- **AND** `/editor/<slug>` adresine dönünce `Kaydedilmemiş yazın var` uyarısı görünmez

#### Scenario: AC-editor-059 Atmak yayımlanan metni bırakır
- **GIVEN** yazar yayımlanan yazısının editöründe `Kaydedilmemiş yazın var` uyarısını görmektedir
- **WHEN** `At` butonuna basar
- **THEN** `textarea[name="body"]` yayımlanan gövdeyi gösterir ve yazılabilir olur
- **AND** sayfa yenilenince uyarı görünmez

#### Scenario: AC-editor-060 Yalnızca yayın zamanı farkı uyarı çıkarmaz
- **GIVEN** yazar zamanlanmış yazısının editöründe yalnızca yayın zamanını değiştirmiş, 1 saniye beklemiş, sekmeyi kaydetmeden kapatmıştır ve yazı sonra `draft: false` ile yayımlanmıştır
- **WHEN** `/editor/<slug>` adresini yeniden açar
- **THEN** `Kaydedilmemiş yazın var` uyarısı görünmez
- **AND** `textarea[name="body"]` yazılabilir durumdadır
