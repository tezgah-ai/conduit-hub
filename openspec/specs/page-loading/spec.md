# page-loading Specification

## Purpose

Web uygulamasının ilk açılışı hızlandırmak için sayfa kodlarını ne zaman indirdiğini ve indirme sürerken ya da başarısız olduğunda ne gösterdiğini tanımlar.

## Requirements

### Requirement: Sayfa kodu gerektiğinde indirilir
Web uygulaması ana sayfayı açmak için öteki sayfaların kodunu beklememelidir (SHALL). Makale sayfası dışındaki sayfaların (editör, ayarlar, giriş, kayıt, parola, profil, bildirimler, okuma listesi) kodu o sayfa ilk kez açılırken indirilmelidir (MUST). Sayfalar adresinden doğrudan açılabilmelidir (MUST).

#### Scenario: AC-page-loading-002 Giriş sayfasının kodu giriş açılınca iner
- **GIVEN** oturumsuz ziyaretçinin açtığı ana sayfa yüklenmesini ve arkadan indirmeyi bitirmiştir
- **WHEN** ziyaretçi menüdeki "Giriş Yap" linkine tıklar
- **THEN** giriş formu görünür
- **AND** tıklamadan önce indirilmemiş en az bir JavaScript dosyası indirilmiştir

#### Scenario: AC-page-loading-003 Editörün kodu editör açılınca iner
- **GIVEN** giriş yapmış kullanıcının açtığı ana sayfa yüklenmesini ve arkadan indirmeyi bitirmiştir
- **WHEN** kullanıcı menüdeki "Yeni Makale" linkine tıklar
- **THEN** makale formu görünür
- **AND** tıklamadan önce indirilmemiş en az bir JavaScript dosyası indirilmiştir

#### Scenario: AC-page-loading-004 Ayarların kodu ayarlar açılınca iner
- **GIVEN** giriş yapmış kullanıcının açtığı ana sayfa yüklenmesini ve arkadan indirmeyi bitirmiştir
- **WHEN** kullanıcı menüdeki "Ayarlar" linkine tıklar
- **THEN** ayarlar formu görünür
- **AND** tıklamadan önce indirilmemiş en az bir JavaScript dosyası indirilmiştir

#### Scenario: AC-page-loading-005 Makale adresi doğrudan açılır
- **GIVEN** yayımlanmış bir makale vardır
- **WHEN** ziyaretçi tarayıcıda doğrudan makalenin adresini açar
- **THEN** makalenin başlığı görünür
- **AND** makalenin gövdesi görünür

### Requirement: Makale sayfasının kodu arkadan indirilir
Web uygulaması, ana sayfada (`/` ve `/tag/<etiket>`) makale listesi göründükten sonra makale sayfasının kodunu arkadan indirmelidir (SHALL). İndirme bitince makale açmak yeni JavaScript indirmemelidir (MUST NOT). Arkadan indirme başarısız olursa ana sayfada hata gösterilmemeli ve makale sonradan açılabilmelidir (MUST).

#### Scenario: AC-page-loading-001 Yazıya tıklayınca kod beklenmez
- **GIVEN** yayımlanmış bir makale vardır ve oturumsuz ziyaretçinin açtığı ana sayfa yüklenmesini ve arkadan indirmeyi bitirmiştir
- **WHEN** ziyaretçi ana sayfadaki makale kartına tıklar
- **THEN** makalenin başlığı görünür
- **AND** makalenin gövdesi görünür
- **AND** tıklamadan sonra yeni bir JavaScript dosyası istenmez

#### Scenario: AC-page-loading-010 Etiket sayfasından da kod beklenmez
- **GIVEN** etiketli bir makale yayımlanmıştır ve ziyaretçinin doğrudan açtığı `/tag/<etiket>` sayfası yüklenmesini ve arkadan indirmeyi bitirmiştir
- **WHEN** ziyaretçi makale kartına tıklar
- **THEN** makalenin başlığı görünür
- **AND** tıklamadan sonra yeni bir JavaScript dosyası istenmez

#### Scenario: AC-page-loading-011 İndirme bitmeden tıklanırsa yükleniyor görünür
- **GIVEN** ana sayfanın makale listesi görünür ve liste göründükten sonra istenen JavaScript dosyaları birkaç saniye gecikir
- **WHEN** ziyaretçi dosyalar gelmeden makale kartına tıklar
- **THEN** dosyalar gelmeden "Yükleniyor…" metni görünür
- **AND** dosyalar gelince makalenin başlığı görünür

#### Scenario: AC-page-loading-012 Arkadan indirme başarısız olunca ana sayfa etkilenmez
- **GIVEN** yayımlanmış bir makale vardır ve makale listesi göründükten sonra istenen JavaScript dosyaları alınamaz
- **WHEN** ziyaretçi ana sayfayı açar ve birkaç saniye bekler
- **THEN** makale listesi görünür
- **AND** "Sayfa yüklenemedi" metni görünmez

#### Scenario: AC-page-loading-013 Bağlantı düzelince yazı açılır
- **GIVEN** ana sayfada arkadan indirme başarısız olmuştur ve JavaScript dosyaları artık alınabilir
- **WHEN** ziyaretçi makale kartına tıklar
- **THEN** makalenin başlığı görünür
- **AND** makalenin gövdesi görünür

### Requirement: Sayfa kodu beklenirken ve alınamayınca görünen
Web uygulaması bir sayfanın kodunu beklerken menüyü yerinde tutup "Yükleniyor…" göstermelidir (SHALL). Açılmak istenen sayfanın kodu alınamazsa boş ekran yerine "Sayfa yüklenemedi" metni ile sayfayı baştan yükleyen "Yeniden dene" butonu gösterilmelidir (MUST).

#### Scenario: AC-page-loading-006 Kod beklenirken yükleniyor yazısı görünür
- **GIVEN** ana sayfa yüklenmesini ve arkadan indirmeyi bitirmiştir ve bundan sonra istenen JavaScript dosyaları birkaç saniye gecikir
- **WHEN** ziyaretçi menüdeki "Giriş Yap" linkine tıklar
- **THEN** dosyalar gelmeden "Yükleniyor…" metni görünür
- **AND** dosyalar gelmeden menü görünür
- **AND** dosyalar gelince giriş formu görünür

#### Scenario: AC-page-loading-007 Kod alınamayınca hata görünür
- **GIVEN** ana sayfa yüklenmesini ve arkadan indirmeyi bitirmiştir ve bundan sonra istenen JavaScript dosyaları alınamaz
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
