## Purpose
Web uygulamasının ilk açılışı hızlandırmak için sayfa kodlarını ne zaman indirdiğini ve indirme sürerken ya da başarısız olduğunda ne gösterdiğini tanımlar.

## ADDED Requirements

### Requirement: Sayfa kodu gerektiğinde indirilir
Web uygulaması ana sayfayı açarken öteki sayfaların (makale, editör, ayarlar, giriş, kayıt, parola, profil, bildirimler, okuma listesi) kodunu indirmemelidir (SHALL). Bir sayfanın kodu o sayfa ilk kez açılırken indirilmelidir (MUST). Sayfalar adresinden doğrudan açılabilmelidir (MUST).

#### Scenario: AC-page-loading-001 Makale sayfasının kodu makale açılınca iner
- **GIVEN** yayımlanmış bir makale vardır ve oturumsuz ziyaretçinin açtığı ana sayfa yüklenmesini bitirmiştir
- **WHEN** ziyaretçi ana sayfadaki makale kartına tıklar
- **THEN** makalenin başlığı görünür
- **AND** ana sayfa açılırken indirilmemiş en az bir JavaScript dosyası indirilmiştir

#### Scenario: AC-page-loading-002 Giriş sayfasının kodu giriş açılınca iner
- **GIVEN** oturumsuz ziyaretçinin açtığı ana sayfa yüklenmesini bitirmiştir
- **WHEN** ziyaretçi menüdeki "Giriş Yap" linkine tıklar
- **THEN** giriş formu görünür
- **AND** ana sayfa açılırken indirilmemiş en az bir JavaScript dosyası indirilmiştir

#### Scenario: AC-page-loading-003 Editörün kodu editör açılınca iner
- **GIVEN** giriş yapmış kullanıcının açtığı ana sayfa yüklenmesini bitirmiştir
- **WHEN** kullanıcı menüdeki "Yeni Makale" linkine tıklar
- **THEN** makale formu görünür
- **AND** ana sayfa açılırken indirilmemiş en az bir JavaScript dosyası indirilmiştir

#### Scenario: AC-page-loading-004 Ayarların kodu ayarlar açılınca iner
- **GIVEN** giriş yapmış kullanıcının açtığı ana sayfa yüklenmesini bitirmiştir
- **WHEN** kullanıcı menüdeki "Ayarlar" linkine tıklar
- **THEN** ayarlar formu görünür
- **AND** ana sayfa açılırken indirilmemiş en az bir JavaScript dosyası indirilmiştir

#### Scenario: AC-page-loading-005 Makale adresi doğrudan açılır
- **GIVEN** yayımlanmış bir makale vardır
- **WHEN** ziyaretçi tarayıcıda doğrudan makalenin adresini açar
- **THEN** makalenin başlığı görünür
- **AND** makalenin gövdesi görünür

### Requirement: Sayfa kodu beklenirken ve alınamayınca görünen
Web uygulaması bir sayfanın kodunu beklerken menüyü yerinde tutup "Yükleniyor…" göstermelidir (SHALL). Kod alınamazsa boş ekran yerine "Sayfa yüklenemedi" metni ile sayfayı baştan yükleyen "Yeniden dene" butonu gösterilmelidir (MUST).

#### Scenario: AC-page-loading-006 Kod beklenirken yükleniyor yazısı görünür
- **GIVEN** ana sayfa açıktır ve bundan sonra istenen JavaScript dosyaları birkaç saniye gecikir
- **WHEN** ziyaretçi menüdeki "Giriş Yap" linkine tıklar
- **THEN** dosyalar gelmeden "Yükleniyor…" metni görünür
- **AND** dosyalar gelmeden menü görünür
- **AND** dosyalar gelince giriş formu görünür

#### Scenario: AC-page-loading-007 Kod alınamayınca hata görünür
- **GIVEN** ana sayfa açıktır ve bundan sonra istenen JavaScript dosyaları alınamaz
- **WHEN** ziyaretçi menüdeki "Giriş Yap" linkine tıklar
- **THEN** "Sayfa yüklenemedi" metni görünür
- **AND** "Yeniden dene" butonu görünür
- **AND** menü görünür

#### Scenario: AC-page-loading-008 Yeniden deneme sayfayı açar
- **GIVEN** giriş sayfasının kodu alınamadığı için "Sayfa yüklenemedi" görünür ve JavaScript dosyaları artık alınabilir
- **WHEN** ziyaretçi "Yeniden dene" butonuna tıklar
- **THEN** giriş formu görünür

#### Scenario: AC-page-loading-009 Hatadan sonra ana sayfaya dönülür
- **GIVEN** yayımlanmış bir makale vardır ve giriş sayfasının kodu alınamadığı için "Sayfa yüklenemedi" görünür
- **WHEN** ziyaretçi menüdeki "Ana Sayfa" linkine tıklar
- **THEN** makale listesi görünür
- **AND** "Sayfa yüklenemedi" metni görünmez
