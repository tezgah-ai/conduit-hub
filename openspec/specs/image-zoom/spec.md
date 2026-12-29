# image-zoom Specification

## Purpose

Makale gövdesindeki resimlerin, ayrıntıları görülebilsin diye ekranı kaplayan bir pencerede büyütülmesini tanımlar.

## Requirements

### Requirement: Gövde resmi büyütülür
Web uygulaması, `/article/:slug` sayfasında gövdedeki bir resme tıklanınca ya da dokunulunca ekranın tamamını kaplayan bir pencere (`dialog`) açmalıdır (SHALL). Pencere aynı resmi en-boy oranını koruyarak, ekrana sığan en büyük boyutta ve kendi gerçek boyutunu aşmadan göstermelidir (MUST).

#### Scenario: AC-image-zoom-001 Resme tıklayınca pencere açılır
- **GIVEN** 1280x720 ekranda, gövdesinde alt metni `Harita` olan 1600x1200 piksellik bir resim bulunan bir makale vardır
- **WHEN** oturumsuz ziyaretçi makale sayfasında resme tıklar
- **THEN** ekranın tamamını kaplayan bir `dialog` görünür
- **AND** `dialog` içindeki resmin `src` değeri gövdedeki resmin `src` değeriyle aynıdır
- **AND** `dialog` içindeki resmin alt metni `Harita` olur

#### Scenario: AC-image-zoom-002 Büyük resim ekrana sığar
- **GIVEN** 1280x720 ekranda, gövdesinde 1600x1200 piksellik bir resim bulunan bir makale vardır
- **WHEN** okur resme tıklar
- **THEN** `dialog` içindeki resim tamamen ekranın içindedir
- **AND** resmin yüksekliği en az 600 px'tir
- **AND** resmin genişliğinin yüksekliğine oranı 4:3'tür

#### Scenario: AC-image-zoom-012 Küçük resim gerçek boyutunu aşmaz
- **GIVEN** 1280x720 ekranda, gövdesinde 200x100 piksellik bir resim bulunan bir makale vardır
- **WHEN** okur resme tıklar
- **THEN** `dialog` içindeki resim 200x100 px boyutunda görünür

### Requirement: Büyütülmüş resim kapatılır
Web uygulaması, resim penceresini `Esc` tuşuyla, resmin dışındaki alana tıklanınca ya da dokunulunca ve `Kapat` butonuyla kapatmalıdır (SHALL). Resmin kendisine tıklamak pencereyi kapatmamalıdır (MUST NOT). Pencere açıkken arkadaki sayfa kaymamalıdır (MUST NOT).

#### Scenario: AC-image-zoom-003 Esc ile kapanır
- **GIVEN** okur bir gövde resmine tıklamış ve pencere açılmıştır
- **WHEN** `Esc` tuşuna basar
- **THEN** `dialog` görünmez olur
- **AND** klavye odağı gövdedeki aynı resmin düğmesindedir

#### Scenario: AC-image-zoom-004 Resmin dışına tıklayınca kapanır
- **GIVEN** 1280x720 ekranda 200x100 piksellik bir gövde resminin penceresi açıktır
- **WHEN** okur penceredeki resmin dışında bir noktaya tıklar
- **THEN** `dialog` görünmez olur
- **AND** adres `/article/<slug>` olarak kalır

#### Scenario: AC-image-zoom-005 Resmin üstüne tıklamak kapatmaz
- **GIVEN** bir gövde resminin penceresi açıktır
- **WHEN** okur penceredeki resme tıklar
- **THEN** `dialog` görünür kalır

#### Scenario: AC-image-zoom-006 Kapat butonu
- **GIVEN** bir gövde resminin penceresi açıktır
- **WHEN** okur `Kapat` butonuna basar
- **THEN** `dialog` görünmez olur

#### Scenario: AC-image-zoom-010 Arkadaki sayfa yerinde kalır
- **GIVEN** okur uzun bir makalenin ortasındaki bir resmin penceresini açmıştır
- **WHEN** fare tekerleğini aşağı çevirir ve ardından `Esc` tuşuna basar
- **THEN** sayfanın dikey kaydırma konumu pencere açılmadan önceki konumdur

### Requirement: Resim klavyeyle açılır
Web uygulaması, büyütülebilen her gövde resmini `Tab` ile odaklanabilen ve `Enter` ya da boşluk tuşuyla açılan bir düğme yapmalıdır (MUST). Düğmenin erişilebilir adı `Resmi büyüt: <alt metni>`, alt metni boşsa `Resmi büyüt` olmalıdır (SHALL). Pencere açılınca odak `Kapat` butonuna geçmelidir (MUST).

#### Scenario: AC-image-zoom-007 Enter ile açılır
- **GIVEN** gövdesinde alt metni `Harita` olan bir resim bulunan bir makalenin sayfası açıktır
- **WHEN** okur `Tab` ile `Resmi büyüt: Harita` düğmesine gelip `Enter` tuşuna basar
- **THEN** `dialog` görünür
- **AND** klavye odağı `Kapat` butonundadır

#### Scenario: AC-image-zoom-008 Boşluk tuşu ile açılır
- **GIVEN** klavye odağı bir gövde resminin düğmesindedir
- **WHEN** okur boşluk tuşuna basar
- **THEN** `dialog` görünür
- **AND** sayfanın dikey kaydırma konumu değişmez

#### Scenario: AC-image-zoom-013 Alt metni olmayan resim
- **GIVEN** gövdesinde alt metni boş bir resim bulunan bir makale vardır
- **WHEN** okur makale sayfasını açar
- **THEN** resim `Resmi büyüt` adlı bir düğmedir

### Requirement: Telefonda resim büyütme
Web uygulaması, 360 px genişliğindeki dokunmatik ekranda gövde resmini dokunarak açıp kapatmaya izin vermelidir (SHALL). Açılan resim ve `Kapat` butonu tamamen ekranın içinde olmalıdır (MUST).

#### Scenario: AC-image-zoom-009 Telefonda dokunarak açma ve kapatma
- **GIVEN** 360x740 dokunmatik ekranda, gövdesinde 1200x600 piksellik bir resim bulunan bir makalenin sayfası açıktır
- **WHEN** okur resme dokunur
- **THEN** `dialog` içindeki resim ekranın genişliğinde ve tamamen ekranın içinde görünür
- **AND** `Kapat` butonu tamamen ekranın içindedir
- **AND** resmin dışındaki bir noktaya dokununca `dialog` görünmez olur

### Requirement: Link içindeki resim linki açar
Web uygulaması, link içine alınmış bir gövde resmini büyütme düğmesi yapmamalıdır (MUST NOT). Bu resme tıklamak linkin adresine gitmelidir (SHALL).

#### Scenario: AC-image-zoom-011 Link olan resim
- **GIVEN** gövdesinde ana sayfaya (`/`) giden bir linkin içinde resim bulunan bir makale vardır
- **WHEN** okur resme tıklar
- **THEN** adres `/` olur
- **AND** sayfada `dialog` görünmez
