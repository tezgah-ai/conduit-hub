# article-covers Specification

## Purpose

Her makalenin başlığından ve ilk etiketinden hesaplanan renkli kapağının web uygulamasında nerede ve nasıl gösterildiğini, makale sayfasının başlık bandının bu rengi nasıl taşıdığını tanımlar.

## Requirements

### Requirement: Listelerde ve makale sayfasında kapak
Web uygulaması, `hideCovers` açık değilse, ekranda her `.article-preview` kartında ve makale sayfasının `.banner` alanında o makaleye ait tek bir `.cover` öğesi içinde SVG kapak göstermelidir (SHALL). Kapak süstür: `aria-hidden="true"` taşımalı ve metin içermemelidir (MUST).

#### Scenario: AC-article-covers-001 Kartta kapak vardır
- **GIVEN** yeni bir kullanıcının etiketli bir makalesi vardır
- **WHEN** ziyaretçi `/profile/<username>` adresini açar
- **THEN** makalenin `.article-preview` kartında tam olarak bir görünür `.cover` öğesi ve içinde bir `svg` bulunur
- **AND** `.cover` öğesinin `aria-hidden` değeri `true` olur
- **AND** `.cover` öğesinin metin içeriği boştur

#### Scenario: AC-article-covers-002 Aynı makale her yerde aynı kapağı alır
- **GIVEN** kullanıcının takip ettiği yeni bir yazarın etiketli bir makalesi vardır
- **WHEN** kullanıcı sırayla `/?feed=following`, `/profile/<yazar>` ve `/article/<slug>` adreslerini açar
- **THEN** makalenin iki listedeki `.article-preview` kartında ve makale sayfasının `.banner` alanında bulunan `.cover svg` öğelerinin iç işaretlemesi aynıdır
- **AND** bu üç `.cover` öğesinin zemin rengi aynıdır
- **AND** makale sayfasındaki kapak `.article-page .banner` içindedir

#### Scenario: AC-article-covers-003 Okuma listesi, etiket, arama ve taslak kartları
- **GIVEN** giriş yapmış kullanıcının etiketli bir yayımlanmış makalesi okuma listesindedir ve bir taslağı vardır
- **WHEN** kullanıcı okuma listesini, makalenin etiket sayfasını, başlığını aradığı `/?q=<başlık>` adresini ve taslaklar listesini açar
- **THEN** dört listedeki her `.article-preview` kartında bir `.cover svg` bulunur

### Requirement: Kapağın deseni başlıktan, rengi ilk etiketten
Web uygulaması, kapağın desenini yalnızca başlıktan, renklerini yalnızca ilk etiketten docs/design prototipindeki `art` ve `pal` kurallarıyla hesaplamalıdır (SHALL). Zemin rengi prototipin altı renginden biri olmalıdır (MUST). Etiketsiz makale, editör önizlemesindeki gibi paletin ilk renklerini almalıdır (MUST).

#### Scenario: AC-article-covers-004 Aynı başlık ve ilk etiket aynı kapağı verir
- **GIVEN** aynı başlıklı ve aynı ilk etiketli, ikinci etiketleri farklı iki makale vardır
- **WHEN** ziyaretçi ilk etiketin `/tag/<etiket>` sayfasını açar
- **THEN** iki kartın `.cover svg` iç işaretlemesi aynıdır
- **AND** iki kartın `.cover` zemin rengi aynıdır

#### Scenario: AC-article-covers-005 Aynı etiket, farklı başlık
- **GIVEN** aynı ilk etiketli, başlıkları farklı iki makale vardır
- **WHEN** ziyaretçi ilk etiketin `/tag/<etiket>` sayfasını açar
- **THEN** iki kartın `.cover svg` iç işaretlemesi birbirinden farklıdır
- **AND** iki kartın `.cover` zemin rengi aynıdır

#### Scenario: AC-article-covers-006 Rengi ilk etiket belirler
- **GIVEN** yeni bir kullanıcının aynı başlıklı 12 makalesi vardır ve her birinin ilk etiketi farklı, yeni bir etikettir
- **WHEN** ziyaretçi `/profile/<username>` adresini açar
- **THEN** 12 kartın `.cover svg` iç işaretlemesi aynıdır
- **AND** kartlar arasında en az iki farklı `.cover` zemin rengi vardır
- **AND** her zemin rengi `#0d5c3a`, `#1d3bc1`, `#e8502f`, `#571b45`, `#f3b62a`, `#0a4a57` renklerinden biridir

#### Scenario: AC-article-covers-007 Etiketsiz makaleler
- **GIVEN** yeni bir kullanıcının başlıkları farklı, etiketsiz iki makalesi vardır
- **WHEN** ziyaretçi `/profile/<username>` adresini açar
- **THEN** iki kartta da bir `.cover svg` bulunur
- **AND** iki kartın `.cover` zemin rengi `#0d5c3a` olur

#### Scenario: AC-article-covers-008 Başlık değişince desen değişir
- **GIVEN** yazar etiketli bir makalenin kapağını makale sayfasında görmüş, sonra makalenin başlığını değiştirmiştir
- **WHEN** ziyaretçi makalenin yeni `/article/<slug>` adresini açar
- **THEN** `.cover svg` iç işaretlemesi öncekinden farklıdır
- **AND** `.cover` zemin rengi öncekiyle aynıdır

### Requirement: Makale sayfasında kapak bandın içine sığar
Web uygulaması, `hideCovers` açık değilse, makale sayfasının kapağını `.article-page .banner` içinde, 360 px ve daha geniş ekranda yatayda taşmadan ve banddaki yazıların ve butonların üstüne binmeden göstermelidir (SHALL).

#### Scenario: AC-article-covers-009 Kapak başlık ve butonlarla çakışmaz
- **GIVEN** yazar uzun başlıklı, açıklamalı ve etiketli yayımlanmış makalesinin sayfasındadır
- **WHEN** sayfa 360x740 px ve 1280x720 px görünümde ayrı ayrı gösterilir
- **THEN** iki görünümde de `.article-page .banner .cover` görünür ve yatayda tamamen ekranın içindedir
- **AND** kapağın kutusu banddaki `h1`, açıklama, `.article-meta` ve `Makaleyi Düzenle` linkinin kutularıyla kesişmez

### Requirement: Makale sayfasının başlık bandı kapak rengindedir
Web uygulaması, `hideCovers` açık değilse, ekranda `.article-page .banner` zeminini açık, kâğıt ve koyu görünümde kapak renginde göstermelidir (SHALL). Banddaki yazıların ve butonların, üzerine gelince ve odaktayken de, görünen zeminlerine WCAG kontrast oranı en az 4.5 olmalıdır (MUST). Gövde ve sayfa zemini bu renge boyanmamalıdır (MUST NOT). Yazdırmada kapak görünmemeli, bant beyaz olmalıdır (MUST).

#### Scenario: AC-article-covers-012 Bant iki temada kapak rengindedir
- **GIVEN** açıklaması ve etiketi olan yayımlanmış bir makale vardır
- **WHEN** oturumsuz ziyaretçi `/article/<slug>` adresini önce açık, sonra koyu temada açar
- **THEN** iki temada da `.article-page .banner` görünen zemini içindeki `.cover` öğesinin zemin rengiyle aynıdır
- **AND** iki temada da banddaki başlık, açıklama, yazar adı, tarih, okuma süresi ve `Takip et:` butonu yazısının görünen zemine kontrast oranı en az `4.5` olur
- **AND** açık temada gövde paragrafının görünen zemini `rgb(255, 255, 255)` olur
- **AND** koyu temada gövde paragrafının görünen zemininin WCAG göreli parlaklığı `0.2` değerinden küçük olur

#### Scenario: AC-article-covers-013 Yazarın bandındaki yazılar okunur
- **GIVEN** yazarın yayımlanmış bir makalesi ve ileri tarihe zamanlanmış bir taslağı vardır
- **WHEN** yazar iki sayfayı önce açık, sonra koyu temada açar
- **THEN** iki sayfada da `.banner` görünen zemini içindeki `.cover` zemin rengiyle aynıdır
- **AND** `Makaleyi Düzenle` linki yazısının görünen zemine kontrast oranı en az `4.5` olur
- **AND** yayımlanmış makalede okuyucu sayısının görünen zemine kontrast oranı en az `4.5` olur
- **AND** taslakta `Taslak` etiketi ve yayın zamanı yazısının görünen zemine kontrast oranı en az `4.5` olur

#### Scenario: AC-article-covers-014 Banddaki butonlar üzerine gelince ve odakta okunur
- **GIVEN** bir yazarın yayımlanmış makalesi vardır
- **WHEN** başka bir kullanıcı `Takip et:` butonunun, yazar da `Makaleyi Düzenle` linkinin üzerine gelir ve klavyeyle odaklanır, her biri açık ve koyu temada
- **THEN** her durumda butonun yazısının görünen zemine kontrast oranı en az `4.5` olur

#### Scenario: AC-article-covers-015 Devam butonu bantta okunur ve kapakla çakışmaz
- **GIVEN** ilerlemesi `50` olan oturumlu kullanıcı vardır ve makale çok uzundur
- **WHEN** kullanıcı makaleyi 360x740 px ve 1280x720 px görünümde, her birinde açık ve koyu temada açar
- **THEN** her durumda `Kaldığın yerden devam et` butonu kaydırmadan, makale başlığının üstünde görünür
- **AND** butonun kutusu `.article-page .banner .cover` kutusuyla kesişmez
- **AND** buton yazısının görünen zemine kontrast oranı, üzerine gelince ve odaktayken de, en az `4.5` olur

#### Scenario: AC-article-covers-017 Yazdırmada kapak ve kapak rengi yoktur
- **GIVEN** etiketli bir makalenin sayfası oturumsuz ziyaretçide açıktır
- **WHEN** sayfa önce açık, sonra koyu temada yazdırma görünümünde gösterilir
- **THEN** iki temada da `.article-page .cover` öğesi görünmez
- **AND** iki temada da `.article-page .banner` görünen zemini `rgb(255, 255, 255)` olur
- **AND** iki temada da başlığın ve yazar adının o zemine kontrast oranı en az `4.5` olur

### Requirement: Profil ve okuma listesi satırlarında küçük kare kapak
Web uygulaması, `hideCovers` açık değilse, profil ve okuma listesindeki `.article-preview` satırlarında kapağı küçük bir kare olarak göstermelidir (SHALL): 900 px ve üstünde 148 px kenarlı ve başlığın solunda, altında 92 px kenarlı ve başlığın sağında. Satırda başlık, açıklama, yazar sırası korunmalı, kapak `.reading-progress` yazısının üstüne binmemelidir (MUST).

#### Scenario: AC-article-covers-010 Geniş ekranda kapak soldadır
- **GIVEN** kullanıcının etiketli, yayımlanmış bir makalesi okuma listesindedir ve görünüm 1280x720 px'tir
- **WHEN** kullanıcı kendi profilini ve `/reading-list` adresini açar
- **THEN** iki sayfada da satırdaki `.cover` öğesinin genişliği ve yüksekliği 148 px'tir
- **AND** `.cover` öğesinin sağ kenarı başlığın sol kenarından soldadır
- **AND** başlık açıklamanın, açıklama yazar adının üstündedir

#### Scenario: AC-article-covers-011 Telefonda kapak sağdadır
- **GIVEN** kullanıcının uzun başlıklı, etiketli bir makalesi okuma listesindedir ve görünüm 360x740 px'tir
- **WHEN** kullanıcı kendi profilini ve `/reading-list` adresini açar
- **THEN** iki sayfada da satırdaki `.cover` öğesinin genişliği ve yüksekliği 92 px'tir
- **AND** `.cover` öğesinin sol kenarı başlığın sağ kenarından sağdadır
- **AND** `.cover` öğesi yatayda tamamen ekranın içindedir ve başlık, yazar adı ve favori düğmesiyle kesişmez
- **AND** başlık açıklamanın, açıklama yazar adının üstündedir

#### Scenario: AC-article-covers-016 Kapak ilerleme yazısına binmez
- **GIVEN** kullanıcının okuma listesinde uzun başlıklı iki makale vardır; birinin ilerlemesi `40`, ötekinin `100` değeridir
- **WHEN** kullanıcı `/reading-list` adresini 360x740 px ve 1280x720 px görünümde açar
- **THEN** iki görünümde de iki karttaki `.reading-progress` öğesi görünür ve yatayda tamamen ekranın içindedir
- **AND** hiçbir kartta `.cover` kutusu `.reading-progress` kutusuyla kesişmez
