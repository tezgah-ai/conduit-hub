## MODIFIED Requirements

### Requirement: Makale sayfasında sabitleme düğmesi
Web uygulaması, yayımlanmış makalenin sayfasında yalnızca yazarına, `Diğer işlemler` menüsünde, sabit değilse `Makaleyi Sabitle`, sabitse `Sabitlemeyi Kaldır` düğmesini göstermeli ve basıldığında sayfayı yenilemeden durumu değiştirmelidir (SHALL). İstek başarısız olursa düğme değişmemeli ve hata metni görünmelidir (MUST).

#### Scenario: AC-article-pinning-014 Yazar makaleyi sayfadan sabitler
- **GIVEN** yazar sabit olmayan makalesinin sayfasındadır
- **WHEN** `Diğer işlemler` menüsünü açıp `Makaleyi Sabitle` düğmesine basar
- **THEN** menü yeniden açıldığında `Sabitlemeyi Kaldır` düğmesi görünür
- **AND** sayfa yenilendikten sonra menüde `Sabitlemeyi Kaldır` düğmesi görünür

#### Scenario: AC-article-pinning-015 Yazar sabitlemeyi sayfadan kaldırır
- **GIVEN** yazar sabit makalesinin sayfasındadır
- **WHEN** `Diğer işlemler` menüsünü açıp `Sabitlemeyi Kaldır` düğmesine basar
- **THEN** menü yeniden açıldığında `Makaleyi Sabitle` düğmesi görünür
- **AND** `GET /api/articles/<slug>` cevabında `article.pinned` alanı `false` olur

#### Scenario: AC-article-pinning-016 Yazar olmayan düğme görmez
- **GIVEN** oturumlu kullanıcı başka bir yazarın sabit makalesinin sayfasındadır
- **WHEN** sayfa yüklenir
- **THEN** sayfada `Makaleyi Sabitle` düğmesi bulunmaz
- **AND** sayfada `Sabitlemeyi Kaldır` düğmesi bulunmaz

#### Scenario: AC-article-pinning-017 Sabitleme isteği başarısız olur
- **GIVEN** yazar sabit olmayan makalesinin sayfasındadır ve sabitleme isteği 500 döner
- **WHEN** `Diğer işlemler` menüsünü açıp `Makaleyi Sabitle` düğmesine basar
- **THEN** sayfada `İstek tamamlanamadı` metni görünür
- **AND** menü yeniden açıldığında `Makaleyi Sabitle` düğmesi görünür
