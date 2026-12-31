# code-copy Specification

## Purpose

Makale okuyan kişinin bir kod bloğunun tamamını, elle seçmeden tek basışla panoya kopyalamasını tanımlar.

## Requirements

### Requirement: Kod bloğunda Kopyala düğmesi
Web uygulaması, makale sayfasında gövdedeki boş olmayan her kod bloğunun sağ üst köşesinde `Kopyala` adlı ve yazılı bir düğme göstermelidir (SHALL). Satır içi kodda düğme olmamalıdır (MUST NOT).

#### Scenario: AC-code-copy-001 Her kod bloğunun köşesinde düğme vardır
- **GIVEN** gövdesinde iki kod bloğu olan yayımlanmış bir makale vardır
- **WHEN** oturumsuz ziyaretçi `/article/<slug>` adresini açar
- **THEN** `.article-content` içinde `Kopyala` yazılı iki düğme görünür
- **AND** her düğme kendi kod bloğunun kutusunun sağ üst köşesindedir

#### Scenario: AC-code-copy-002 Satır içi kodda ve boş blokta düğme yoktur
- **GIVEN** gövdesinde bir paragraf içinde satır içi kod ve içi boş bir kod bloğu olan bir makale vardır
- **WHEN** `/article/<slug>` adresi açılır
- **THEN** sayfada `Kopyala` adlı düğme bulunmaz

#### Scenario: AC-code-copy-003 Yazar kendi taslağında da kopyalar
- **GIVEN** yazarın gövdesinde `echo taslak` kod bloğu olan bir taslağı vardır
- **WHEN** yazar `/article/<slug>` sayfasında `Kopyala` düğmesine basar
- **THEN** panodaki metin `echo taslak` olur

### Requirement: Kodun tamamı kopyalanır
Düğmeye basılınca panoya yalnızca o bloğun kodu, girintileri, boş satırları ve özel karakterleri yazıldığı gibi, sonuna satır sonu eklenmeden yazılmalıdır (SHALL).

#### Scenario: AC-code-copy-004 Çok satırlı kod olduğu gibi kopyalanır
- **GIVEN** gövdesinde iki kod bloğu vardır; ikincisinde girintili satırlar, bir boş satır, 300 karakterlik bir satır ve `<b> && "x"` metni bulunur
- **WHEN** ziyaretçi ikinci bloğun `Kopyala` düğmesine basar
- **THEN** panodaki metin ikinci bloğun koduyla karakter karakter aynıdır
- **AND** panodaki metin satır sonuyla bitmez

### Requirement: Kopyalandığı belli olur
Kod panoya yazılınca yalnızca basılan düğmenin yazısı `Kopyalandı` olmalı ve birkaç saniye içinde `Kopyala`ya dönmelidir (SHALL). Düğme yazısı açık ve koyu temada okunmalıdır (MUST).

#### Scenario: AC-code-copy-005 Düğme kopyalandığını gösterir
- **GIVEN** iki kod bloğu olan bir makalenin sayfası açıktır
- **WHEN** ziyaretçi birinci bloğun `Kopyala` düğmesine basar
- **THEN** o düğmenin yazısı `Kopyalandı` olur
- **AND** ikinci bloğun düğmesinin yazısı `Kopyala` kalır
- **AND** birinci düğmenin yazısı 5 saniye içinde yeniden `Kopyala` olur

#### Scenario: AC-code-copy-006 Düğme yazısı iki temada okunur
- **GIVEN** kod bloğu olan bir makale vardır
- **WHEN** ziyaretçi makale sayfasını açık temada ve koyu temada görür
- **THEN** iki temada da düğme yazısının kendi zeminine kontrast oranı en az 4.5 olur

### Requirement: Panoya yazılamazsa kod seçilir
Panoya yazılamadığında web uygulaması `Kopyalandı` dememeli (MUST NOT), o bloğun kodunu seçili yapmalı ve `Kopyalanamadı` yazısını göstermelidir (SHALL).

#### Scenario: AC-code-copy-007 Pano kullanılamaz
- **GIVEN** tarayıcısı panoya yazmayı reddeden ziyaretçi kod bloğu olan bir makalenin sayfasındadır
- **WHEN** `Kopyala` düğmesine basar
- **THEN** `Kopyalanamadı` yazısı görünür
- **AND** sayfadaki seçili metin, sondaki satır sonu dışında, bloğun koduyla aynıdır
- **AND** sayfada `Kopyalandı` yazısı görünmez

### Requirement: Düğme klavyeyle basılır
`Kopyala` düğmesi `Tab` ile odaklanabilmeli, `Enter` ve boşluk tuşuyla çalışmalı ve basıldıktan sonra odak düğmede kalmalıdır (SHALL).

#### Scenario: AC-code-copy-008 Enter ve boşlukla kopyalama
- **GIVEN** iki kod bloğu olan bir makalenin sayfasında odak `Tab` ile birinci `Kopyala` düğmesine getirilmiştir
- **WHEN** ziyaretçi `Enter` tuşuna basar, sonra `Tab` ile ikinci düğmeye geçip boşluk tuşuna basar
- **THEN** `Enter` sonrasında panoda birinci bloğun kodu vardır
- **AND** boşluk sonrasında panoda ikinci bloğun kodu vardır
- **AND** odak ikinci düğmede kalır

### Requirement: Düğme kodu örtmez
`Kopyala` düğmesi hiçbir ekran genişliğinde kod yazısının üstüne gelmemeli ve sayfayı yana kaydırmamalıdır (MUST NOT). Kod bloğu yana kaydırılınca düğme yerinde kalmalıdır (SHALL).

#### Scenario: AC-code-copy-009 Telefonda düğme kodu kapatmaz
- **GIVEN** gövdesinde ilk satırı 300 karakter olan bir kod bloğu vardır ve ekran 360x740 px'tir
- **WHEN** ziyaretçi makale sayfasını açar
- **THEN** düğmenin kutusu kod yazısının görünen alanıyla kesişmez
- **AND** düğme yatayda tamamen ekranın içindedir
- **AND** sayfanın `scrollWidth` değeri 360'ı aşmaz

#### Scenario: AC-code-copy-010 Kod yana kayınca düğme yerinde kalır
- **GIVEN** 360x740 px ekranda 300 karakterlik satırı olan kod bloğunun sayfası açıktır
- **WHEN** ziyaretçi kod bloğunu sonuna kadar yana kaydırır
- **THEN** düğmenin yatay ve dikey konumu değişmez

### Requirement: Düğme gövde metnine karışmaz
Düğmenin ve geri bildiriminin yazıları saklanan cümlelere girmemeli ve yazdırma görünümünde görünmemelidir (MUST NOT).

#### Scenario: AC-code-copy-011 Kod bloğunu aşan seçim saklanır
- **GIVEN** oturumlu okuyucu, bir paragraf, bir kod bloğu ve bir paragraftan oluşan makalenin sayfasındadır
- **WHEN** ilk paragraftan son paragrafa kadar olan metni seçip `Sakla` butonuna basar
- **THEN** saklanan cümle listesindeki metin bloğun kodunu içerir
- **AND** bu metin `Kopyala` sözcüğünü içermez

#### Scenario: AC-code-copy-012 Yazdırmada düğme yoktur
- **GIVEN** kod bloğu olan bir makalenin sayfası açıktır
- **WHEN** sayfa yazdırma görünümünde gösterilir
- **THEN** `Kopyala` yazılı düğme görünmez
- **AND** kod bloğunun metni görünür
