## MODIFIED Requirements

### Requirement: Makale sayfasında sabitleme düğmesi
Web uygulaması, yayımlanmış makalenin sayfasında yalnızca yazarına, sabit değilse `Makaleyi Sabitle`, sabitse `Sabitlemeyi Kaldır` düğmesini göstermeli ve basıldığında sayfayı yenilemeden durumu değiştirmelidir (SHALL). İstek başarısız olursa düğme değişmemeli ve hata metni görünmelidir (MUST).

#### Scenario: AC-article-pinning-014 Yazar makaleyi sayfadan sabitler
- **GIVEN** yazar sabit olmayan makalesinin sayfasındadır
- **WHEN** `Makaleyi Sabitle` düğmesine basar
- **THEN** `Sabitlemeyi Kaldır` düğmesi görünür
- **AND** sayfa yenilendikten sonra `Sabitlemeyi Kaldır` düğmesi görünür

#### Scenario: AC-article-pinning-015 Yazar sabitlemeyi sayfadan kaldırır
- **GIVEN** yazar sabit makalesinin sayfasındadır
- **WHEN** `Sabitlemeyi Kaldır` düğmesine basar
- **THEN** `Makaleyi Sabitle` düğmesi görünür
- **AND** `GET /api/articles/<slug>` cevabında `article.pinned` alanı `false` olur

#### Scenario: AC-article-pinning-016 Yazar olmayan düğme görmez
- **GIVEN** oturumlu kullanıcı başka bir yazarın sabit makalesinin sayfasındadır
- **WHEN** sayfa yüklenir
- **THEN** sayfada `Makaleyi Sabitle` düğmesi bulunmaz
- **AND** sayfada `Sabitlemeyi Kaldır` düğmesi bulunmaz

#### Scenario: AC-article-pinning-017 Sabitleme isteği başarısız olur
- **GIVEN** yazar sabit olmayan makalesinin sayfasındadır ve sabitleme isteği 500 döner
- **WHEN** `Makaleyi Sabitle` düğmesine basar
- **THEN** sayfada `İstek tamamlanamadı` metni görünür
- **AND** `Makaleyi Sabitle` düğmesi görünür

### Requirement: Profilde sabit makale
Web uygulaması, profil sayfasının `Makaleler` sekmesinde yazarın sabit makalesini ilk sayfanın ilk kartı olarak `Sabitlendi` etiketiyle göstermelidir (SHALL). Öteki listelerde `Sabitlendi` etiketi gösterilmemelidir (MUST NOT).

#### Scenario: AC-article-pinning-018 Ziyaretçi sabit makaleyi en üstte görür
- **GIVEN** yazar sırayla `A`, `B` makalelerini yayımlamış ve `A` makalesini sabitlemiştir
- **WHEN** oturumsuz ziyaretçi `/profile/<yazar>` adresini açar
- **THEN** ilk `.article-preview` kartı `A` makalesidir
- **AND** bu kartta `Sabitlendi` metni görünür
- **AND** `B` makalesinin kartında `Sabitlendi` metni bulunmaz

#### Scenario: AC-article-pinning-019 Etiket sayfasında sabit işareti yok
- **GIVEN** yazar yeni `t` etiketli `A` ve `B` makalelerini sırayla yayımlamış ve `A` makalesini sabitlemiştir
- **WHEN** ziyaretçi `/tag/<t>` adresini açar
- **THEN** ilk `.article-preview` kartı `B` makalesidir
- **AND** sayfada `Sabitlendi` metni bulunmaz
