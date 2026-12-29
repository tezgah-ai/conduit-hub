## ADDED Requirements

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
`Kalın` seçili metni `**`, `Eğik` ise `*` işaretleri arasına almalı; metin o biçimdeyse aynı buton yalnızca kendi işaretini kaldırmalıdır (SHALL). Seçimin baş ve sonundaki boşluklar işaretlerin dışında kalmalı, işlemden sonra aynı metin seçili olmalıdır (MUST).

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
`Link` seçili metni `[metin](https://)` yapmalı ve `https://` kısmını seçili bırakmalıdır (SHALL). İmleç ya da seçim var olan bir linkin içindeyse buton linki yalnızca metnine döndürmelidir (MUST). Seçim yoksa `link metni` eklenip seçilmelidir (MUST). Birden çok satırlık seçimde gövde değişmemelidir (MUST NOT).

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
