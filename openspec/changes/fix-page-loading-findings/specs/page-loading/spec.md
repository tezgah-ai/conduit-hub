## ADDED Requirements

### Requirement: Bağlantı kopukken makale açmak uygulamayı kapatmaz
Arkadan indirme başarısız olduktan sonra tıklanan makalenin kodu ve adresi alınamıyorsa web uygulaması açık kalmalı, menüyle birlikte "Sayfa yüklenemedi" ve "Yeniden dene" göstermelidir (MUST). Bağlantı düzelince makale açılabilmelidir (SHALL).

#### Scenario: AC-page-loading-014 Bağlantı kopukken karta tıklanınca hata ekranı görünür
- **GIVEN** ana sayfada arkadan indirme başarısız olmuştur ve ziyaretçinin ağ bağlantısı tümden kopmuştur
- **WHEN** ziyaretçi makale kartına tıklar
- **THEN** "Sayfa yüklenemedi" metni görünür
- **AND** "Yeniden dene" butonu görünür
- **AND** menü görünür

#### Scenario: AC-page-loading-015 Bağlantı gelince yeniden deneme makaleyi açar
- **GIVEN** bağlantı kopukken makale kartına tıklandığı için "Sayfa yüklenemedi" görünür ve bağlantı düzelmiştir
- **WHEN** ziyaretçi "Yeniden dene" butonuna tıklar
- **THEN** makalenin başlığı görünür
- **AND** makalenin gövdesi görünür

#### Scenario: AC-page-loading-016 Bağlantı gelince karttan makale açılır
- **GIVEN** bağlantı kopukken makale kartına tıklandığı için "Sayfa yüklenemedi" görünür ve bağlantı düzelmiştir
- **WHEN** ziyaretçi menüdeki "Ana Sayfa" linkine tıklar ve makale kartına tıklar
- **THEN** makalenin başlığı görünür
- **AND** makalenin gövdesi görünür

### Requirement: Ayrılan makalenin indirme hatası açık sayfayı bozmaz
Arkadan indirmenin sonucu beklenirken ziyaretçi makale sayfasından ayrıldıysa, indirmenin başarısız olması açık olan sayfayı yeniden yüklememelidir (MUST NOT). Makale sonradan açılabilmelidir (MUST).

#### Scenario: AC-page-loading-017 Geçilen sayfada yazılan metin korunur
- **GIVEN** ziyaretçi önce giriş sayfasını açmış, ana sayfaya geçip kod dosyaları bekletilirken makale kartına tıklamış, "Yükleniyor…" görünürken menüden "Giriş Yap" ile dönüp e-posta alanına metin yazmıştır
- **WHEN** bekletilen dosyalar alınamaz ve birkaç saniye geçer
- **THEN** e-posta alanında yazılan metin durur
- **AND** "Sayfa yüklenemedi" metni görünmez

#### Scenario: AC-page-loading-018 Ayrıldıktan sonra makale yine açılır
- **GIVEN** ziyaretçi makale beklerken giriş sayfasına geçmiş, makale kodunun indirilmesi başarısız olmuş ve JavaScript dosyaları artık alınabilir
- **WHEN** ziyaretçi menüdeki "Ana Sayfa" linkine tıklar ve makale kartına tıklar
- **THEN** makalenin başlığı görünür
- **AND** makalenin gövdesi görünür
