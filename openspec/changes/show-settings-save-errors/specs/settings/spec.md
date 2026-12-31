## ADDED Requirements

### Requirement: Ayar kaydı hatası görünür
Web uygulaması, `Ayarları Kaydet` ile yapılan kayıt başarısız olunca `Profil` bölümünün `.error-messages` listesini görünüm alanına getirmeli ve formda yazılanları korumalıdır (SHALL). Başarılı kayıt sayfayı kaydırmamalıdır (MUST NOT).

#### Scenario: AC-settings-037 Telefonda reddedilen kayıt
- **GIVEN** beş adresi olan kullanıcı `/settings` sayfasını 360x740 px görünümde açmış, son adresin web adresini `example.com` yapmış ve `Ayarları Kaydet` butonuna kadar kaydırmıştır
- **WHEN** `Ayarları Kaydet` butonuna basar
- **THEN** `Web adresi geçersiz` yazan `.error-messages` listesi görünüm alanının içindedir
- **AND** son adresin `Web adresi` alanı `example.com` değerini korur

#### Scenario: AC-settings-038 Geniş ekranda reddedilen kayıt
- **GIVEN** beş adresi olan kullanıcı `/settings` sayfasını 1280x720 px görünümde açmış, `username` alanına başka bir kullanıcının adını ve `bio` alanına yeni bir metin yazıp `Ayarları Kaydet` butonuna kadar kaydırmıştır
- **WHEN** `Ayarları Kaydet` butonuna basar
- **THEN** `Kullanıcı adı zaten kullanılıyor` yazan `.error-messages` listesi görünüm alanının içindedir
- **AND** `input[name="username"]` yazılan adı korur
- **AND** `textarea[name="bio"]` yazılan metni korur

#### Scenario: AC-settings-039 Aynı hata ikinci kez
- **GIVEN** 360x740 px görünümde reddedilen bir kaydın hatası görünmüş ve kullanıcı yeniden `Ayarları Kaydet` butonuna kadar kaydırmıştır
- **WHEN** alanları değiştirmeden butona yeniden basar
- **THEN** aynı hatayı yazan `.error-messages` listesi yeniden görünüm alanının içindedir

#### Scenario: AC-settings-040 Sunucu hatasında kayıt
- **GIVEN** kullanıcı 360x740 px görünümde `bio` alanına yeni bir metin yazıp `Ayarları Kaydet` butonuna kadar kaydırmıştır ve kayıt isteği 500 dönecektir
- **WHEN** `Ayarları Kaydet` butonuna basar
- **THEN** `İstek tamamlanamadı` yazan `.error-messages` listesi görünüm alanının içindedir
- **AND** `textarea[name="bio"]` yazılan metni korur

#### Scenario: AC-settings-041 Başarılı kayıt sayfayı kaydırmaz
- **GIVEN** kullanıcı 360x740 px görünümde `bio` alanına geçerli bir metin yazıp `Ayarları Kaydet` butonuna kadar kaydırmıştır ve sayfada hata listesi yoktur
- **WHEN** `Ayarları Kaydet` butonuna basar ve kayıt başarılı olur
- **THEN** sayfanın dikey kaydırma konumu değişmez
