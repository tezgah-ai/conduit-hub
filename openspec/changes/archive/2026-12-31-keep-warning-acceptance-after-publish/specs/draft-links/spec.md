## ADDED Requirements

### Requirement: Paylaşılan taslakta yazı kimliği
`GET /api/draft-links/:token` cevabı `article.id` alanında, tek makale cevaplarındaki `article.id` ile aynı tam sayıyı vermelidir (SHALL).

#### Scenario: AC-draft-links-030 Kimlik yayımdan önce ve sonra aynı
- **GIVEN** yazarın linki olan bir taslağı vardır ve oluşturma cevabındaki `article.id` bilinmektedir
- **WHEN** istemci `GET /api/draft-links/<token>` çağırır, yazar taslağı yayımlar ve istemci aynı isteği yeniden gönderir
- **THEN** ilk cevapta `article.id` oluşturma cevabındaki değerdir
- **AND** ikinci cevapta `article.id` aynı değerdir
