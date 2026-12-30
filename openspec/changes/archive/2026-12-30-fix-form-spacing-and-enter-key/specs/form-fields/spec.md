## ADDED Requirements

### Requirement: Liste formlarında öğeler yapışık durmaz
Web uygulaması yeni liste ve liste adı değiştirme formlarında metin kutusu ile altındaki düğme arasında en az 8 px dikey boşluk bırakmalıdır (SHALL). Listelerim sayfasında `Oluştur` düğmesi ile altındaki içerik arasında da en az 8 px boşluk olmalıdır (MUST).

#### Scenario: AC-form-fields-006 Listelerim sayfasında yeni liste formu
- **GIVEN** hiç listesi olmayan kullanıcı Listelerim sayfasını 1280x720 ve 360x740 px görünümlerde açmıştır
- **WHEN** sayfa çizilir
- **THEN** `Yeni liste adı` kutusunun alt kenarı ile `Oluştur` düğmesinin üst kenarı arasında en az 8 px vardır
- **AND** `Oluştur` düğmesinin alt kenarı ile `Henüz listeniz yok.` metni arasında en az 8 px vardır
- **AND** bir liste açıldıktan sonra `Oluştur` düğmesinin alt kenarı ile listenin ilk satırı arasında en az 8 px vardır

#### Scenario: AC-form-fields-007 Listeye Ekle panelinde yeni liste formu
- **GIVEN** oturum açmış kullanıcı bir yazının sayfasındadır
- **WHEN** `Listeye Ekle` panelini açar
- **THEN** paneldeki `Yeni liste adı` kutusu ile `Oluştur` düğmesi arasında en az 8 px dikey boşluk vardır

#### Scenario: AC-form-fields-008 Liste adını değiştirme formu
- **GIVEN** bir listesi olan kullanıcı o listenin sayfasındadır
- **WHEN** `Adını Değiştir` düğmesine basar
- **THEN** `Liste adı` kutusunun alt kenarı ile `Kaydet` düğmesinin üst kenarı arasında en az 8 px vardır
- **AND** `Liste adı` kutusunun alt kenarı ile `Vazgeç` düğmesinin üst kenarı arasında en az 8 px vardır

### Requirement: Yazım hatası formunda öğeler yapışık durmaz
Web uygulaması yazım hatası formunda bir kutu ile altındaki etiket ya da düğme arasında en az 8 px dikey boşluk bırakmalıdır (SHALL). `Yazım Hatası Bildir` düğmesi ile altında açılan form, hata listesi ya da onay metni arasında da en az 8 px boşluk olmalıdır (MUST).

#### Scenario: AC-form-fields-009 Açık formdaki boşluklar
- **GIVEN** oturum açmış okuyucu başkasının yazısını 1280x720 ve 360x740 px görünümlerde açmıştır
- **WHEN** `Yazım Hatası Bildir` düğmesine basar
- **THEN** `Yazım Hatası Bildir` düğmesinin alt kenarı ile `Hatalı cümle` etiketi arasında en az 8 px vardır
- **AND** `Hatalı cümle` kutusunun alt kenarı ile `Doğrusu` etiketi arasında en az 8 px vardır
- **AND** `Doğrusu` kutusunun alt kenarı ile `Gönder` düğmesinin üst kenarı arasında en az 8 px vardır

#### Scenario: AC-form-fields-010 Hata listesi ve onay metni düğmeye yapışmaz
- **GIVEN** okuyucu başkasının yazısında yazım hatası formunu açmıştır
- **WHEN** formu önce boş, sonra iki alanı farklı metinlerle doldurup gönderir
- **THEN** boş gönderimde `Yazım Hatası Bildir` düğmesi ile hata listesi arasında en az 8 px dikey boşluk vardır
- **AND** dolu gönderimde `Yazım Hatası Bildir` düğmesi ile `Öneriniz yazara gönderildi` metni arasında en az 8 px dikey boşluk vardır
