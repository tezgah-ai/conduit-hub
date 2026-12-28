## MODIFIED Requirements

### Requirement: Silme onayı
Web uygulaması, menüdeki `Makaleyi Sil` seçilince `Makale silinsin mi?` başlıklı bir onay penceresi (`dialog`) göstermeli, makaleyi yalnızca penceredeki `Makaleyi Sil` düğmesiyle silmelidir (SHALL). Pencere, silmenin kalıcı olduğunu söylememelidir (MUST NOT). `Vazgeç` düğmesi ve `Escape` tuşu pencereyi makaleyi silmeden kapatmalıdır (MUST).

#### Scenario: AC-article-layout-011 Silmeden vazgeçme
- **GIVEN** yazar makalesinin sayfasında menüden `Makaleyi Sil` seçmiştir
- **WHEN** onay penceresinde `Vazgeç` düğmesine basar
- **THEN** onay penceresi kapanır
- **AND** `GET /api/articles/<slug>` 200 döner

#### Scenario: AC-article-layout-012 Escape ile vazgeçme
- **GIVEN** yazar makalesinin sayfasında silme onay penceresini açmıştır
- **WHEN** `Escape` tuşuna basar
- **THEN** onay penceresi kapanır
- **AND** `GET /api/articles/<slug>` 200 döner

#### Scenario: AC-article-layout-020 Onay penceresi geri alınabileceğini söyler
- **GIVEN** yazar makalesinin sayfasındadır
- **WHEN** menüden `Makaleyi Sil` seçer
- **THEN** onay penceresinde `Yazı 30 gün saklanır, bu sürede geri alabilirsiniz.` metni görünür
- **AND** onay penceresinin metninde `kalıcı` sözcüğü geçmez
