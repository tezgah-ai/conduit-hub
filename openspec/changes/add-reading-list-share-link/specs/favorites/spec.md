## MODIFIED Requirements

### Requirement: Makale kartında favori düğmesi
Web uygulaması, paylaşılan liste sayfası dışında her `.article-preview` kartında favori sayılı bir favori düğmesi sunmalıdır (SHALL). Düğme favorilenmemişken `.btn-outline-primary`, favorilenmişken `.btn-primary` taşımalı, basılınca durum ve sayı sayfa yenilenmeden değişmelidir (MUST). Oturumsuz ziyaretçi basınca `/login` açılmalıdır (MUST). Başarısız istekte ikisi değişmemeli, `İstek tamamlanamadı` görünmelidir (MUST).

#### Scenario: AC-favorites-023 Karttan favoriye ekleme
- **GIVEN** oturumlu kullanıcı hiç favorilenmemiş bir makalenin kartını görmektedir
- **WHEN** karttaki favori düğmesine basar
- **THEN** düğme `.btn-primary` class'ını taşır
- **AND** düğmede `1` sayısı görünür
- **AND** sayfa yenilendikten sonra düğme `.btn-primary` class'ını taşır

#### Scenario: AC-favorites-024 Karttan favoriden çıkarma
- **GIVEN** oturumlu kullanıcı yalnızca kendisinin favorilediği bir makalenin kartını görmektedir
- **WHEN** karttaki favori düğmesine basar
- **THEN** düğme `.btn-outline-primary` class'ını taşır
- **AND** düğmede `0` sayısı görünür
- **AND** kullanıcının token'ı ile `GET /api/articles/<slug>` cevabında `article.favorited` alanı `false` olur

#### Scenario: AC-favorites-025 Oturumsuz ziyaretçi karttaki düğmeye basar
- **GIVEN** oturumsuz ziyaretçi bir makale kartı görmektedir
- **WHEN** karttaki favori düğmesine basar
- **THEN** adres `/login` olur

#### Scenario: AC-favorites-026 Favori isteği başarısız olur
- **GIVEN** oturumlu kullanıcı hiç favorilenmemiş bir makalenin kartını görmektedir ve favori isteği 500 döner
- **WHEN** karttaki favori düğmesine basar
- **THEN** sayfada `İstek tamamlanamadı` metni görünür
- **AND** düğme `.btn-outline-primary` class'ını taşır
- **AND** düğmede `0` sayısı görünür
