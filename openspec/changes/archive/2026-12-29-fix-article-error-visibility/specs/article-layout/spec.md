## ADDED Requirements

### Requirement: Favori ve okuma listesi hatası görünür
Web uygulaması, `İşlemler` çubuğundaki favori ya da okuma listesi isteği başarısız olunca `.error-messages` listesini görünüm alanına getirmelidir (SHALL). Başarılı istek sayfayı kaydırmamalıdır (MUST NOT).

#### Scenario: AC-article-layout-022 Telefonda aşağıdayken favori hatası
- **GIVEN** oturumlu ve yazar olmayan kullanıcı, uzun gövdeli bir makalenin sayfasını 360x740 px görünümde sonuna doğru kaydırmıştır ve favori isteği 500 dönecektir
- **WHEN** `Favorilere Ekle` düğmesine basar
- **THEN** `İstek tamamlanamadı` yazan `.error-messages` listesi görünüm alanının içindedir

#### Scenario: AC-article-layout-023 Geniş ekranda aşağıdayken okuma listesi hatası
- **GIVEN** oturumlu ve yazar olmayan kullanıcı, uzun gövdeli bir makalenin sayfasını 1280x720 px görünümde sonuna doğru kaydırmıştır ve okuma listesi isteği 500 dönecektir
- **WHEN** `Sonra Oku` düğmesine basar
- **THEN** `İstek tamamlanamadı` yazan `.error-messages` listesi görünüm alanının içindedir

#### Scenario: AC-article-layout-024 Aynı hata ikinci kez
- **GIVEN** favori hatası görünmüş ve kullanıcı sayfayı yeniden sonuna doğru kaydırmıştır
- **WHEN** `Favorilere Ekle` düğmesine yeniden basar ve istek yine 500 döner
- **THEN** `İstek tamamlanamadı` yazan `.error-messages` listesi yeniden görünüm alanının içindedir

#### Scenario: AC-article-layout-025 Başarılı işlem sayfayı kaydırmaz
- **GIVEN** oturumlu ve yazar olmayan kullanıcı, uzun gövdeli bir makalenin sayfasının ortasına kaydırmıştır
- **WHEN** `Favorilere Ekle` düğmesine basar ve istek başarılı olur
- **THEN** düğmenin adı `Favorilerden Çıkar (1)` olur
- **AND** sayfanın `scrollY` değeri değişmez
