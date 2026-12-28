## ADDED Requirements

### Requirement: Geri alma hatasının hizası
Web uygulaması, `Geri al` başarısız olunca çıkan `.error-messages` listesini ana sayfanın içerik sütununda göstermelidir (SHALL).

#### Scenario: AC-article-trash-035 Hata mesajı içerikle hizalıdır
- **GIVEN** `.undo-delete` satırı görünürken makale API ile kalıcı silinmiştir
- **WHEN** yazar pencere genişliği 900 px ya da 1280 px iken `Geri al` butonuna basar
- **THEN** `Makale bulunamadı` satırının (`.error-messages li`) sol kenarı `.feed-toggle` öğesinin sol kenarından solda değildir
- **AND** bu satırın sol kenarı `.feed-toggle` öğesinin sol kenarından en çok 48 px sağdadır
- **AND** bu satırın sağ kenarı `.feed-toggle` öğesinin sağ kenarını aşmaz
