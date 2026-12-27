## MODIFIED Requirements

### Requirement: Makale sayfasından yorumları kapatma
Web uygulaması, yayımlanmış makalenin sayfasında yalnızca yazarına, `Diğer işlemler` menüsünde, yorumlar açıkken `Yorumları Kapat`, kapalıyken `Yorumları Aç` düğmesini göstermelidir (SHALL). Düğme sayfa yenilenmeden çalışmalıdır (MUST).

#### Scenario: AC-comments-058 Yazar yorumları sayfadan kapatır
- **GIVEN** yazar yorumlara açık makalesinin sayfasındadır
- **WHEN** `Diğer işlemler` menüsünü açıp `Yorumları Kapat` düğmesine basar
- **THEN** sayfada yenilenmeden `Yorumlar kapalı` metni görünür
- **AND** `textarea[placeholder="Yorum yazın..."]` alanı kalkar
- **AND** menü yeniden açıldığında `Yorumları Kapat` yerine `Yorumları Aç` düğmesi görünür
- **AND** `GET /api/articles/:slug` cevabında `article.commentsClosed` alanı `true` olur

#### Scenario: AC-comments-059 Yazar yorumları sayfadan açar
- **GIVEN** yazar yorumları kapalı makalesinin sayfasındadır
- **WHEN** `Diğer işlemler` menüsünü açıp `Yorumları Aç` düğmesine basar
- **THEN** `textarea[placeholder="Yorum yazın..."]` alanı sayfa yenilenmeden görünür
- **AND** `Yorumlar kapalı` metni kalkar
- **AND** `GET /api/articles/:slug` cevabında `article.commentsClosed` alanı `false` olur

#### Scenario: AC-comments-060 Başkası düğmeyi görmez
- **GIVEN** yorumlara açık bir makale vardır
- **WHEN** oturumsuz ziyaretçi ve yazar olmayan bir kullanıcı makale sayfasını ayrı ayrı açar
- **THEN** sayfada `Yorumları Kapat` düğmesi bulunmaz
- **AND** sayfada `Yorumları Aç` düğmesi bulunmaz
