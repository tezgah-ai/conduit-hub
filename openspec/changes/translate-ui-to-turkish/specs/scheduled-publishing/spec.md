## MODIFIED Requirements

### Requirement: Editor'de zamanlama alanı
Web uygulaması, yeni makalede ve taslak düzenlerken `input[name="publishAt"]` (`datetime-local`) alanını ve `Makaleyi Zamanla` düğmesini göstermeli, yayımlanmış makaleyi düzenlerken göstermemelidir (SHALL).

#### Scenario: AC-scheduled-publishing-024 Yayımlanmış makalede zamanlama yoktur
- **GIVEN** yazarın yayımlanmış bir makalesi vardır
- **WHEN** yazar `/editor/<slug>` adresini açar
- **THEN** `Makaleyi Yayımla` butonu görünür
- **AND** sayfada `input[name="publishAt"]` alanı bulunmaz
- **AND** sayfada `Makaleyi Zamanla` düğmesi bulunmaz

### Requirement: Editor'den zamanlama
Web uygulaması, `Makaleyi Zamanla` düğmesine basıldığında makaleyi tarayıcının yerel saatiyle girilen zamana zamanlayıp `/article/<slug>` sayfasını açmalıdır (SHALL).

#### Scenario: AC-scheduled-publishing-018 Editor'den zamanlama
- **GIVEN** tarayıcının saat dilimi `Europe/Istanbul`'dur ve kullanıcı `/editor` sayfasında zorunlu alanları doldurmuştur
- **WHEN** `input[name="publishAt"]` alanına `2099-01-15T15:30` girip `Makaleyi Zamanla` düğmesine basar
- **THEN** adres `/article/<slug>` olur
- **AND** yazarın `GET /api/articles/<slug>` cevabında `article.publishAt` alanı `2099-01-15T12:30:00Z` olur
- **AND** token'sız `GET /api/articles/<slug>` 404 döner

#### Scenario: AC-scheduled-publishing-019 Boş zamanla zamanlama
- **GIVEN** kullanıcı `/editor` sayfasında zorunlu alanları doldurmuştur
- **WHEN** `input[name="publishAt"]` alanını boş bırakıp `Makaleyi Zamanla` düğmesine basar
- **THEN** `.error-messages` listesinde `Yayın zamanı geçersiz` görünür
- **AND** adres `/editor` olarak kalır

#### Scenario: AC-scheduled-publishing-020 Geçmiş zamanla zamanlama
- **GIVEN** kullanıcı `/editor` sayfasında zorunlu alanları doldurmuştur
- **WHEN** `input[name="publishAt"]` alanına `2020-01-01T10:00` girip `Makaleyi Zamanla` düğmesine basar
- **THEN** `.error-messages` listesinde `Yayın zamanı geçersiz` görünür
- **AND** adres `/editor` olarak kalır

### Requirement: Editor'de zamanlanmış makaleyi düzenleme
Web uygulaması, zamanlanmış makalede alanı mevcut zamanla (tarayıcının yerel saati) dolu açmalıdır (SHALL). `Makaleyi Zamanla` ve `Taslak Kaydet`, alan değiştirilmediyse zamanlamayı korumalı, değiştirildiyse yeni zamanı kaydetmelidir (MUST). `Taslak Kaydet` boşaltılmış alanla zamanlamayı iptal etmelidir (MUST). `Makaleyi Yayımla` alandaki değere bakmadan hemen yayımlamalıdır (MUST).

#### Scenario: AC-scheduled-publishing-021 Zamanlanmış makaleyi düzenleme
- **GIVEN** tarayıcının saat dilimi `Europe/Istanbul`'dur ve yazarın `2099-01-15T12:30:00Z` zamanına zamanlanmış makalesi vardır
- **WHEN** yazar `/editor/<slug>` adresini açar, yalnızca gövdeyi değiştirip `Taslak Kaydet` düğmesine basar
- **THEN** düzenleme formunda `input[name="publishAt"]` değeri `2099-01-15T15:30` olarak açılmıştır
- **AND** yazarın `GET /api/articles/<slug>` cevabında `article.publishAt` alanı `2099-01-15T12:30:00Z` olur

#### Scenario: AC-scheduled-publishing-022 Editor'den zamanlamayı iptal etme
- **GIVEN** yazar zamanlanmış makalesinin `/editor/<slug>` sayfasındadır
- **WHEN** `input[name="publishAt"]` alanını boşaltıp `Taslak Kaydet` düğmesine basar
- **THEN** yazarın `GET /api/articles/<slug>` cevabında `article.publishAt` alanı `null` olur
- **AND** aynı cevapta `article.draft` alanı `true` olur

#### Scenario: AC-scheduled-publishing-023 Editor'den hemen yayımlama
- **GIVEN** yazar zamanlanmış makalesinin `/editor/<slug>` sayfasındadır
- **WHEN** `Makaleyi Yayımla` butonuna basar
- **THEN** token'sız `GET /api/articles/<slug>` cevabında `article.draft` alanı `false` olur
- **AND** aynı cevapta `article.publishAt` alanı `null` olur

### Requirement: Yayın zamanının yazara gösterimi
Web uygulaması, zamanlanmış makalenin `Taslaklar` sekmesindeki kartında ve makale sayfasında `Zamanlandı: YYYY-MM-DD HH:mm` metnini tarayıcının yerel saatiyle (24 saat) göstermeli, zamanlanmamış makalede göstermemelidir (SHALL).

#### Scenario: AC-scheduled-publishing-025 Drafts sekmesinde yayın zamanı
- **GIVEN** tarayıcının saat dilimi `Europe/Istanbul`'dur ve yazarın `2099-01-15T12:30:00Z` zamanına zamanlanmış bir makalesi ile zamanlanmamış bir taslağı vardır
- **WHEN** yazar `/profile/<username>/drafts` adresini açar
- **THEN** zamanlanmış makalenin `.article-preview` kartında `Zamanlandı: 2099-01-15 15:30` metni görünür
- **AND** zamanlanmamış taslağın kartında `Zamanlandı:` metni bulunmaz

#### Scenario: AC-scheduled-publishing-026 Makale sayfasında yayın zamanı
- **GIVEN** tarayıcının saat dilimi `Europe/Istanbul`'dur ve yazarın `2099-01-15T12:30:00Z` zamanına zamanlanmış makalesi vardır
- **WHEN** yazar `/article/<slug>` adresini açar
- **THEN** `.article-page` içinde `Zamanlandı: 2099-01-15 15:30` metni görünür
