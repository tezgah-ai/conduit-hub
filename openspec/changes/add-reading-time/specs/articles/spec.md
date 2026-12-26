## ADDED Requirements

### Requirement: Makale sayfasında okuma süresi
Web uygulaması, makale sayfasında `.article-meta` içindeki `.reading-time` öğesinde tahmini okuma süresini `<N> min read` biçiminde göstermelidir (SHALL). `N`, gövdedeki sözcük sayısının 200'e bölümünün yukarı yuvarlanmışıdır ve en az 1'dir. Sözcük, boşluklarla ayrılan ve en az bir harf ya da rakam içeren parçadır.

#### Scenario: AC-articles-053 Uzun makalenin okuma süresi
- **GIVEN** gövdesi 450 sözcükten oluşan bir makale vardır
- **WHEN** oturumsuz ziyaretçi `/article/<slug>` adresini açar
- **THEN** `.article-meta .reading-time` metni `3 min read` olur

#### Scenario: AC-articles-054 Tam 200 sözcük
- **GIVEN** gövdesi 200 sözcükten oluşan bir makale vardır
- **WHEN** `/article/<slug>` adresi açılır
- **THEN** `.article-meta .reading-time` metni `1 min read` olur

#### Scenario: AC-articles-055 200 sözcüğün bir fazlası
- **GIVEN** gövdesi 201 sözcükten oluşan bir makale vardır
- **WHEN** `/article/<slug>` adresi açılır
- **THEN** `.article-meta .reading-time` metni `2 min read` olur

#### Scenario: AC-articles-056 Markdown işaretleri sözcük sayılmaz
- **GIVEN** gövdesi 200 sözcük ile bunlardan boşlukla ayrılmış `##`, `-` ve `>` işaretlerini içeren bir makale vardır
- **WHEN** `/article/<slug>` adresi açılır
- **THEN** `.article-meta .reading-time` metni `1 min read` olur

#### Scenario: AC-articles-057 Sözcük içermeyen gövde
- **GIVEN** gövdesi `***` olan bir makale vardır
- **WHEN** `/article/<slug>` adresi açılır
- **THEN** `.article-meta .reading-time` metni `1 min read` olur
