## MODIFIED Requirements

### Requirement: Aynı yazıda bir daha sorulmaz
Web uygulaması, `Yine de oku` denen yazıyı aynı tarayıcıda yeniden açınca uyarı ekranını göstermemelidir (SHALL). Başlığın değişmesi yeniden sordurmamalı; uyarı metni değişirse yeniden sorulmalıdır (MUST). Paylaşılan taslakta verilen onay, yazı yayımlandıktan sonra da geçerli olmalıdır (MUST).

#### Scenario: AC-content-warnings-014 Yeniden açınca sorulmaz
- **GIVEN** okuyucu uyarılı bir yazıda `Yine de oku` butonuna basmıştır
- **WHEN** sayfayı yeniler
- **THEN** yazının gövdesi görünür
- **AND** sayfada `.content-warning-gate` bulunmaz

#### Scenario: AC-content-warnings-015 Başlık değişince sorulmaz
- **GIVEN** okuyucu yazıyı onayladıktan sonra yazar başlığı değiştirmiştir
- **WHEN** okuyucu yazıyı yeni adresinden açar
- **THEN** yazının gövdesi uyarı ekranı olmadan görünür

#### Scenario: AC-content-warnings-016 Uyarı değişince yeniden sorulur
- **GIVEN** okuyucu yazıyı onayladıktan sonra yazar uyarı metnini değiştirmiştir
- **WHEN** okuyucu yazıyı yeniden açar
- **THEN** `.content-warning-gate` yeni uyarı metnini gösterir

#### Scenario: AC-content-warnings-017 Onay yalnızca o yazıyadır
- **GIVEN** okuyucu uyarılı bir yazıyı onaylamıştır
- **WHEN** aynı uyarı metnini taşıyan başka bir yazıyı açar
- **THEN** `.content-warning-gate` görünür

#### Scenario: AC-content-warnings-026 Taslaktaki onay yayımdan sonra geçerli
- **GIVEN** okuyucu uyarılı bir taslağı `/draft/<token>` adresinde onaylamış, sonra yazar taslağı uyarıyı değiştirmeden yeni bir başlıkla yayımlamıştır
- **WHEN** okuyucu yazıyı `/article/<slug>` adresinden açar, sonra aynı `/draft/<token>` adresini yeniden açar
- **THEN** iki açılışta da yazının gövdesi görünür
- **AND** iki açılışta da sayfada `.content-warning-gate` bulunmaz

#### Scenario: AC-content-warnings-027 Yayımda uyarı değiştiyse sorulur
- **GIVEN** okuyucu uyarılı bir taslağı `/draft/<token>` adresinde onaylamış, sonra yazar uyarı metnini değiştirip taslağı yayımlamıştır
- **WHEN** okuyucu yazıyı `/article/<slug>` adresinden açar
- **THEN** `.content-warning-gate` yeni uyarı metnini gösterir
