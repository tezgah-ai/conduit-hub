## MODIFIED Requirements

### Requirement: Makale sayfasında yorum moderasyonu
Web uygulaması, makale sayfasında makalenin yazarına her açık yorumda `Gizle`, her gizli yorumda `Göster` düğmesini göstermeli ve düğme sayfa yenilenmeden çalışmalıdır (SHALL). Başkasına bu düğmeler gösterilmemelidir (MUST NOT). Gizli yorum, onu görebilenlere yorum kartında `Gizli` yazısıyla gösterilmelidir (MUST). API isteği reddederse hata `.error-messages` listesinde Türkçe gösterilmelidir (MUST).

#### Scenario: AC-comment-moderation-018 Yazar yorumu sayfadan gizler
- **GIVEN** makale yazarı, başka bir kullanıcının açık yorumu olan makale sayfasındadır
- **WHEN** yorum kartındaki `Gizle` düğmesine basar
- **THEN** yorum kartında sayfa yenilenmeden `Gizli` yazısı görünür
- **AND** yorum kartında `Gizle` yerine `Göster` düğmesi görünür
- **AND** oturumsuz `GET /api/articles/:slug/comments` cevabında yorum bulunmaz

#### Scenario: AC-comment-moderation-019 Yazar yorumu sayfadan açar
- **GIVEN** makale yazarı, gizli bir yorumu olan makalenin sayfasını açmıştır
- **WHEN** yorum kartındaki `Göster` düğmesine basar
- **THEN** `Gizli` yazısı sayfa yenilenmeden kalkar
- **AND** yorum kartında `Göster` yerine `Gizle` düğmesi görünür
- **AND** oturumsuz `GET /api/articles/:slug/comments` cevabında yorum bulunur

#### Scenario: AC-comment-moderation-020 Yorum sahibi gizli yorumunu sayfada görür
- **GIVEN** bir kullanıcının yorumu makale yazarı tarafından gizlenmiştir
- **WHEN** yorum sahibi makale sayfasını açar
- **THEN** yorum kartında yorum metni ve `Gizli` yazısı görünür
- **AND** sayfada `Gizle` ya da `Göster` düğmesi bulunmaz

#### Scenario: AC-comment-moderation-021 Ziyaretçi sayfada gizli yorumu ve düğmeleri görmez
- **GIVEN** bir makalede bir açık ve bir gizli yorum vardır
- **WHEN** oturumsuz ziyaretçi makale sayfasını açar
- **THEN** yalnızca açık yorumun kartı görünür
- **AND** sayfada `Gizle` ya da `Göster` düğmesi bulunmaz

#### Scenario: AC-comment-moderation-022 Gizleme hatası
- **GIVEN** makale yazarı makale sayfasındayken yorum sahibi yorumunu silmiştir
- **WHEN** yazar sayfayı yenilemeden o yorumun `Gizle` düğmesine basar
- **THEN** `.error-messages` listesinde `Yorum bulunamadı` görünür
