## MODIFIED Requirements

### Requirement: Makale sayfasında küfür hatası
Web uygulaması, küfür nedeniyle reddedilen yorumda `.error-messages` listesinde `Metin küfür içeriyor` göstermeli ve yazılan metni alanda korumalıdır (SHALL).

#### Scenario: AC-comment-profanity-006 Sayfadan küfürlü yorum gönderme
- **GIVEN** giriş yapmış kullanıcı yorumu olmayan bir makalenin sayfasındadır
- **WHEN** yorum alanına `This is shit` yazıp `Yorum Gönder` butonuna basar
- **THEN** `.error-messages` listesinde `Metin küfür içeriyor` görünür
- **AND** yorum alanında `This is shit` metni durur
- **AND** sayfada `.card:not(.comment-form)` öğesi bulunmaz
