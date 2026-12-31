## MODIFIED Requirements

### Requirement: Telefonda Başa dön alt çubuktadır
Web uygulaması, 1100 px altında `Başa dön` düğmesini `İşlemler` alt çubuğunun içinde, sağ uçta göstermelidir (SHALL). Tek satıra sığmazsa çubuk iki satır olmalıdır (MUST). Çubuk tek satırken bütün düğmeler çubuğa eşit aralıklarla yayılmalıdır (MUST). Düğme görünüp kaybolurken çubuğun yüksekliği ve öteki düğmelerin yeri değişmemelidir (MUST NOT).

#### Scenario: AC-back-to-top-010 Yazının üstünü kapatmaz
- **GIVEN** oturumlu ve yazar olmayan kullanıcı uzun bir makalenin sayfasındadır ve görünüm 360x740 px'tir
- **WHEN** 1500 px aşağı kaydırır
- **THEN** `Başa dön` düğmesinin kutusu `İşlemler` çubuğunun kutusunun içindedir
- **AND** çubuktaki bütün düğmeler görünüm alanının içindedir
- **AND** `Başa dön` en az 44 px yüksekliğindedir
- **AND** çubuktaki her iki düğme arasında yatayda ya da dikeyde en az 8 px boşluk vardır
- **AND** `Başa dön` düğmesinin sağ kenarından daha sağda biten düğme yoktur

#### Scenario: AC-back-to-top-011 Çubuk yerinden oynamaz
- **GIVEN** oturumlu ve yazar olmayan kullanıcı uzun bir makalenin sayfasını 360x740 px görünümde açmıştır
- **WHEN** `Başa dön` düğmesi görünene kadar aşağı kaydırır
- **THEN** `İşlemler` çubuğunun yüksekliği açılıştakiyle aynıdır
- **AND** çubuktaki öteki düğmelerin kutuları açılıştaki yerindedir

#### Scenario: AC-back-to-top-012 Sayfa sonu örtülmez
- **GIVEN** oturumlu ve yazar olmayan kullanıcı uzun bir makalenin sayfasındadır ve görünüm 360x740 px'tir
- **WHEN** sayfanın en sonuna kaydırır
- **THEN** `footer` öğesinin alt kenarı `İşlemler` çubuğunun üst kenarının üstünde ya da hizasındadır

#### Scenario: AC-back-to-top-013 Tablette oturumlu okuyucunun düğmeleri yayılır
- **GIVEN** oturumlu ve yazar olmayan kullanıcı uzun bir makalenin sayfasını 834x1112 px görünümde açmıştır
- **WHEN** 1500 px aşağı kaydırır
- **THEN** `İşlemler` çubuğundaki bütün düğmeler aynı satırdadır
- **AND** yan yana her iki düğme arasındaki yatay boşluklar birbirine eşittir (en çok 1 px fark)
- **AND** ilk düğmenin çubuğun sol kenarına uzaklığı `Başa dön` düğmesinin sağ kenara uzaklığına eşittir (en çok 1 px fark)
- **AND** `Başa dön` düğmesinin sağında başka düğme yoktur
- **AND** öteki düğmelerin kutuları açılıştaki yerindedir

#### Scenario: AC-back-to-top-014 Tablette ziyaretçinin düğmeleri yayılır
- **GIVEN** oturumsuz ziyaretçi uzun bir makalenin sayfasını 768x1024 px görünümde açmıştır
- **WHEN** 1500 px aşağı kaydırır
- **THEN** `İşlemler` çubuğundaki bütün düğmeler aynı satırdadır
- **AND** yan yana her iki düğme arasındaki yatay boşluklar birbirine eşittir (en çok 1 px fark)
- **AND** ilk düğmenin çubuğun sol kenarına uzaklığı `Başa dön` düğmesinin sağ kenara uzaklığına eşittir (en çok 1 px fark)

#### Scenario: AC-back-to-top-015 İki satırlık çubukta düğme sağ uçta kalır
- **GIVEN** oturumlu ve yazar olmayan kullanıcı uzun bir makalenin sayfasındadır, görünüm 360x740 px'tir ve çubuk iki satırdır
- **WHEN** 1500 px aşağı kaydırır
- **THEN** `Başa dön` düğmesinin sağ kenarı çubuğun sağ kenarından en çok 16 px içeridedir

#### Scenario: AC-back-to-top-016 Ekran genişleyince düğmeler yayılır
- **GIVEN** oturumlu ve yazar olmayan kullanıcı uzun bir makalenin sayfasını 360x740 px görünümde açmıştır ve çubuk iki satırdır
- **WHEN** sayfayı yeniden yüklemeden görünüm 834x1112 px olur ve 1500 px aşağı kaydırır
- **THEN** `İşlemler` çubuğundaki bütün düğmeler aynı satırdadır
- **AND** ilk düğmenin çubuğun sol kenarına uzaklığı `Başa dön` düğmesinin sağ kenara uzaklığına eşittir (en çok 1 px fark)
- **AND** sayfanın en sonunda `footer` öğesinin alt kenarı ile çubuğun üst kenarı arasında en çok 2 px boşluk vardır

## ADDED Requirements

### Requirement: Tek satırlık alt çubuğun üstünde fazla boşluk kalmaz
Web uygulaması, 1100 px altında `İşlemler` çubuğu tek satırken sayfa sonunda `footer` ile çubuk arasında fazladan boşluk bırakmamalıdır (MUST NOT). Kopyalama bildirimi ve `Bölüm linki` alanı çubuğu örtmeden hemen üstünde görünmelidir (SHALL).

#### Scenario: AC-back-to-top-017 Sayfa sonu çubuğa bitişiktir
- **GIVEN** oturumlu ve yazar olmayan kullanıcı uzun bir makalenin sayfasındadır, görünüm 834x1112 px'tir ve çubuk tek satırdır
- **WHEN** sayfanın en sonuna kaydırır
- **THEN** `footer` öğesinin alt kenarı `İşlemler` çubuğunun üst kenarının üstünde ya da hizasındadır
- **AND** ikisi arasındaki boşluk en çok 2 px'tir

#### Scenario: AC-back-to-top-018 Kopyalama bildirimi çubuğun hemen üstündedir
- **GIVEN** ziyaretçi bir makalenin sayfasındadır, görünüm 768x1024 px'tir, çubuk tek satırdır ve panoya yazılabilmektedir
- **WHEN** `Linki Kopyala` butonuna basar
- **THEN** `Link Kopyalandı` bildiriminin alt kenarı çubuğun üst kenarının üstündedir
- **AND** ikisi arasındaki boşluk en çok 32 px'tir

#### Scenario: AC-back-to-top-019 Bölüm linki alanı çubuğun hemen üstündedir
- **GIVEN** ziyaretçi `##` başlıklı bir makalenin sayfasındadır, görünüm 768x1024 px'tir, çubuk tek satırdır ve panoya yazılamamaktadır
- **WHEN** başlığın bölüm linki düğmesine basar
- **THEN** `Bölüm linki` alanının alt kenarı çubuğun üst kenarının üstündedir
- **AND** ikisi arasındaki boşluk en çok 32 px'tir
