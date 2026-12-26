## MODIFIED Requirements

### Requirement: Profil sayfası
Web uygulaması, `/profile/:username` adresinde oturum istemeden `.profile-page` içinde `.user-info` bölümünde yazarın avatarını (`.user-img`), username'ini ve `bio` değerini, altında etkin `My Articles` sekmesini ve yalnızca o yazarın makalelerini en yeniden eskiye `.article-preview` kartlarıyla göstermelidir (SHALL). Olmayan kullanıcı için `Profile not found`, profil alınamazsa `İstek tamamlanamadı` metni gösterilmelidir (MUST).

#### Scenario: AC-profiles-019 Ziyaretçi profili ve makaleleri görür
- **GIVEN** `bio` değeri dolu bir yazarın bir makalesi ve başka bir yazarın bir makalesi vardır
- **WHEN** oturumsuz ziyaretçi `/profile/<yazar>` adresini açar
- **THEN** `.user-info` içinde yazarın username'i görünür
- **AND** `.user-info` içinde yazarın `bio` metni görünür
- **AND** `.profile-page` içinde `My Articles` linki `active` class'ını taşır
- **AND** sayfada yalnızca yazarın makalesinin `.article-preview` kartı görünür

#### Scenario: AC-profiles-020 Resmi olmayan yazarın profili
- **GIVEN** `image` değeri `null` olan bir yazar vardır
- **WHEN** ziyaretçi `/profile/<yazar>` adresini açar
- **THEN** `.user-img` öğesinin `src` değeri `data:image/svg+xml` ile başlar
- **AND** bu SVG'nin `<text>` metni yazarın username'inin büyük harfli ilk karakteridir

#### Scenario: AC-profiles-021 Makalesi olmayan yazar
- **GIVEN** hiç makalesi olmayan bir kullanıcı vardır
- **WHEN** ziyaretçi `/profile/<username>` adresini açar
- **THEN** `.empty-feed-message` görünür

#### Scenario: AC-profiles-022 Olmayan kullanıcının profil sayfası
- **GIVEN** `nobody-<benzersiz>` username'li bir kullanıcı yoktur
- **WHEN** ziyaretçi `/profile/nobody-<benzersiz>` adresini açar
- **THEN** sayfada `Profile not found` metni görünür

#### Scenario: AC-profiles-023 Profil alınamaz
- **GIVEN** `GET /api/profiles/:username` isteği 500 döner
- **WHEN** ziyaretçi `/profile/<username>` adresini açar
- **THEN** sayfada `İstek tamamlanamadı` metni görünür

#### Scenario: AC-profiles-024 Yazar linki profili açar
- **GIVEN** ziyaretçi bir yazarın makale sayfasındadır
- **WHEN** `.article-meta` içindeki `.author` linkine tıklar
- **THEN** adres `/profile/<yazar>` olur
- **AND** `.user-info` içinde yazarın username'i görünür
