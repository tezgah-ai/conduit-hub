## ADDED Requirements

### Requirement: Yayımlanan yazının saklanan kopyası
Düzenlenen makalenin saklanan kopyası, makale elle ya da zamanı gelince yayımlandıktan sonra da `/editor/<slug>` sayfasında `Kaydedilmemiş yazın var` uyarısıyla sunulmalıdır (SHALL). Yayımlanmış makalede kopyanın yayın zamanı yok sayılmalıdır (MUST).

#### Scenario: AC-editor-056 Elle yayımlanan taslağın yazılanı geri gelir
- **GIVEN** yazar taslağının `/editor/<slug>` sayfasında gövdeyi değiştirmiş, 1 saniye beklemiş, sekmeyi kaydetmeden kapatmıştır ve taslak sonra `PUT /api/articles/<slug>` ile `draft: false` gönderilerek yayımlanmıştır
- **WHEN** aynı tarayıcıda `/editor/<slug>` adresini yeniden açar
- **THEN** `Kaydedilmemiş yazın var` uyarısı görünür
- **AND** `textarea[name="body"]` yayımlanan gövdeyi gösterir
- **AND** `Geri getir` butonuna basınca `textarea[name="body"]` değiştirilen gövdeyi gösterir

#### Scenario: AC-editor-057 Zamanı gelip yayımlanan yazının yazılanı geri gelir
- **GIVEN** yazar birkaç saniye sonrasına zamanlanmış yazısının `/editor/<slug>` sayfasında başlığı ve gövdeyi değiştirmiş, 1 saniye beklemiş, sekmeyi kaydetmeden kapatmıştır ve yayın zamanı geçmiştir
- **WHEN** `/editor/<slug>` adresini yeniden açıp `Geri getir` butonuna basar
- **THEN** `input[name="title"]` ve `textarea[name="body"]` değiştirilen değerleri gösterir
- **AND** `input[name="publishAt"]` alanı ve `Taslak Kaydet` butonu görünmez

#### Scenario: AC-editor-058 Geri getirilen yazı yayımlanmış makaleye kaydedilir
- **GIVEN** yazar yayımlanan yazısının editöründe `Geri getir` butonuna basmıştır
- **WHEN** `Makaleyi Yayımla` butonuna basar
- **THEN** makale sayfası geri getirilen gövdeyi gösterir
- **AND** `/editor/<slug>` adresine dönünce `Kaydedilmemiş yazın var` uyarısı görünmez

#### Scenario: AC-editor-059 Atmak yayımlanan metni bırakır
- **GIVEN** yazar yayımlanan yazısının editöründe `Kaydedilmemiş yazın var` uyarısını görmektedir
- **WHEN** `At` butonuna basar
- **THEN** `textarea[name="body"]` yayımlanan gövdeyi gösterir ve yazılabilir olur
- **AND** sayfa yenilenince uyarı görünmez

#### Scenario: AC-editor-060 Yalnızca yayın zamanı farkı uyarı çıkarmaz
- **GIVEN** yazar zamanlanmış yazısının editöründe yalnızca yayın zamanını değiştirmiş, 1 saniye beklemiş, sekmeyi kaydetmeden kapatmıştır ve yazı sonra `draft: false` ile yayımlanmıştır
- **WHEN** `/editor/<slug>` adresini yeniden açar
- **THEN** `Kaydedilmemiş yazın var` uyarısı görünmez
- **AND** `textarea[name="body"]` yazılabilir durumdadır
