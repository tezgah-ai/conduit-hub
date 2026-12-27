## MODIFIED Requirements

### Requirement: Makale sayfasında yazar işlemleri
Web uygulaması, makale sayfasında `Makaleyi Düzenle` linkini ve `Makaleyi Sil` butonunu yalnızca makalenin yazarına göstermelidir (SHALL). `Makaleyi Sil` `Diğer işlemler` menüsünde olmalı; onaylanınca makaleyi silip ana sayfayı açmalıdır (MUST).

#### Scenario: AC-articles-041 Yazar düzenleme sayfasına gider
- **GIVEN** yazar kendi makalesinin sayfasındadır
- **WHEN** `Makaleyi Düzenle` linkine tıklar
- **THEN** adres `/editor/<slug>` olur

#### Scenario: AC-articles-042 Yazar makaleyi sayfadan siler
- **GIVEN** yazar kendi makalesinin sayfasındadır
- **WHEN** `Diğer işlemler` menüsünden `Makaleyi Sil` seçer ve onay penceresinde `Makaleyi Sil` butonuna basar
- **THEN** adres `/` olur
- **AND** `GET /api/articles/:slug` 404 döner

#### Scenario: AC-articles-043 Başka kullanıcı yazar işlemlerini görmez
- **GIVEN** yazar olmayan bir kullanıcı giriş yapmıştır
- **WHEN** makalenin `/article/<slug>` sayfasını açar
- **THEN** sayfada `Makaleyi Düzenle` linki bulunmaz
- **AND** sayfada `Makaleyi Sil` butonu bulunmaz

#### Scenario: AC-articles-044 Oturumsuz ziyaretçi yazar işlemlerini görmez
- **GIVEN** `localStorage`'da `jwtToken` yoktur
- **WHEN** ziyaretçi bir makalenin `/article/<slug>` sayfasını açar
- **THEN** sayfada `Makaleyi Düzenle` linki bulunmaz
- **AND** sayfada `Makaleyi Sil` butonu bulunmaz
