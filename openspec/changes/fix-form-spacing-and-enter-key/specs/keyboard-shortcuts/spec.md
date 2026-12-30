## ADDED Requirements

### Requirement: Tuş adları bölünmez
Web uygulaması `Klavye kısayolları` penceresinde her tuş adını tek satırda ve tek parça bir tuş çerçevesi içinde göstermelidir (SHALL).

#### Scenario: AC-keyboard-shortcuts-019 Enter tek satırda durur
- **GIVEN** ziyaretçi ana sayfayı 1280x720 ve 360x740 px görünümlerde açmıştır
- **WHEN** `?` tuşuna basar
- **THEN** penceredeki `Enter` yazısı tek satırdadır
- **AND** `Enter` tuşunun çerçevesi tek parçadır
- **AND** `Enter` tuşunun çerçevesi `Seçili yazıyı aç` açıklamasının üstüne binmez
