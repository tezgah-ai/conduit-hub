## ADDED Requirements

### Requirement: Etiket başına yazı sayısı
Sistem, `GET /api/tags` cevabında `tags` alanının yanında `tagCounts` nesnesini döndürmelidir (SHALL). Nesne, `tags` dizisindeki her etiketi o etiketi taşıyan yayımlanmış makale sayısına eşlemeli, başka anahtar taşımamalıdır (MUST).

#### Scenario: AC-article-list-037 Etiketlerin yazı sayısı döner
- **GIVEN** yeni `t` etiketi iki yayımlanmış makalede, yeni `u` etiketi bir yayımlanmış makalede vardır
- **WHEN** istemci `GET /api/tags` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** `tagCounts` nesnesinde `t` anahtarının değeri `2` olur
- **AND** `tagCounts` nesnesinde `u` anahtarının değeri `1` olur
- **AND** `tagCounts` nesnesinin anahtarları `tags` dizisindeki etiketlerle birebir aynıdır

#### Scenario: AC-article-list-038 Taslaklar sayılmaz
- **GIVEN** yazarın yeni `t` etiketli bir yayımlanmış makalesi ve bir taslağı, yalnızca taslakta kullanılan yeni bir `d` etiketi vardır
- **WHEN** yazar kendi token'ı ile `GET /api/tags` çağırır
- **THEN** `tagCounts` nesnesinde `t` anahtarının değeri `1` olur
- **AND** `tagCounts` nesnesinde `d` anahtarı bulunmaz

#### Scenario: AC-article-list-039 Silinen makale sayıdan düşer
- **GIVEN** yeni `t` etiketli iki yayımlanmış makale vardır
- **WHEN** makalelerden biri silindikten sonra istemci `GET /api/tags` çağırır
- **THEN** `tagCounts` nesnesinde `t` anahtarının değeri `1` olur

### Requirement: Popüler etiketlerde yazı sayısı
Web uygulaması, ana sayfanın `.sidebar` bölümündeki her etiket linkinde etiket adını ve parantez içinde `GET /api/tags` cevabındaki yazı sayısını `dragons (3)` biçiminde göstermelidir (SHALL).

#### Scenario: AC-article-list-040 Kenar çubuğunda yazı sayısı
- **GIVEN** yeni `t` etiketli iki yayımlanmış makale vardır
- **WHEN** oturumsuz ziyaretçi `/` adresini açar
- **THEN** `.sidebar` içindeki `t` etiketinin `.tag-pill` linkinin metni `t (2)` olur

#### Scenario: AC-article-list-041 Sayılı etikete tıklama
- **GIVEN** yeni `t` etiketli bir yayımlanmış makale vardır ve ziyaretçi `/` sayfasındadır
- **WHEN** `.sidebar` içinde `t (1)` metinli linke tıklar
- **THEN** adres `/tag/<t>` olur
- **AND** `.feed-toggle` içinde `t` metinli link `active` class'ını taşır

## MODIFIED Requirements

### Requirement: Ana sayfada Global Feed
Web uygulaması, `/` adresinde oturum istemeden `.feed-toggle` içinde etkin `Global Feed` sekmesini, en yeniden eskiye `.article-preview` kartlarını ve `.sidebar` içinde API'den gelen etiketleri göstermelidir (SHALL). Kart yazarın avatarını ve username'ini, tarihi, başlığı, açıklamayı ve etiketleri göstermeli, `.preview-link` makale sayfasını açmalıdır (MUST).

#### Scenario: AC-article-list-017 Ana sayfa makaleleri ve etiketleri gösterir
- **GIVEN** az önce yayımlanmış, yeni `t` etiketli bir makale vardır
- **WHEN** oturumsuz ziyaretçi `/` adresini açar
- **THEN** `.feed-toggle` içinde `Global Feed` linki `active` class'ını taşır
- **AND** makalenin `.article-preview` kartında başlığı, açıklaması, yazarın username'i ve `t` etiketi görünür
- **AND** `.sidebar` içindeki `.tag-list` `GET /api/tags` cevabındaki etiketleri, her birini `tagCounts` değeriyle `<etiket> (<sayı>)` biçiminde gösterir

#### Scenario: AC-article-list-018 Kart makale sayfasını açar
- **GIVEN** ziyaretçi `/` sayfasında bir makale kartı görmektedir
- **WHEN** kartın `.preview-link` linkine tıklar
- **THEN** adres `/article/<slug>` olur
- **AND** `.article-page` içinde makalenin başlığı görünür

#### Scenario: AC-article-list-019 Resmi olmayan yazarın avatarı
- **GIVEN** `image` değeri `null` olan bir yazarın az önce yayımlanmış bir makalesi vardır
- **WHEN** ziyaretçi `/` adresini açar
- **THEN** makale kartındaki `.article-meta img` öğesinin `src` değeri `default-avatar.svg` içerir
