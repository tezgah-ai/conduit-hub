## MODIFIED Requirements

### Requirement: Türkçe hata mesajları
Web uygulaması, `.error-messages` listesinde API'nin alan ve mesaj çiftini Türkçe bir cümle olarak göstermeli, karşılığı olmayan çift için `İstek tamamlanamadı` göstermelidir (SHALL). API cevapları değişmemelidir (MUST NOT).

#### Scenario: AC-localization-012 Geçersiz ve uzun alanlar
- **GIVEN** ziyaretçi `/register` sayfasındadır
- **WHEN** 101 karakterlik bir username, `not-an-email` e-postası ve bir şifre ile formu gönderir
- **THEN** `.error-messages` listesinde `Kullanıcı adı en fazla 100 karakter olabilir` görünür
- **AND** `.error-messages` listesinde `E-posta geçersiz` görünür

#### Scenario: AC-localization-013 Yetki hatası
- **GIVEN** yazar kendi makalesinin sayfasındadır ve silme isteği 403 ile `{"errors": {"article": ["forbidden"]}}` döner
- **WHEN** `Diğer işlemler` menüsünden `Makaleyi Sil` seçer ve onay penceresinde `Makaleyi Sil` butonuna basar
- **THEN** `.error-messages` listesinde `Bu makale için yetkiniz yok` görünür

#### Scenario: AC-localization-014 Karşılığı olmayan hata
- **GIVEN** yorum ekleme isteği 422 ile `{"errors": {"body": ["something unexpected"]}}` döner
- **WHEN** giriş yapmış kullanıcı `Yorum Gönder` butonuna basar
- **THEN** `.error-messages` listesinde `İstek tamamlanamadı` görünür
- **AND** sayfada `something unexpected` metni bulunmaz
