## MODIFIED Requirements

### Requirement: Makale sayfasında okuyucu sayısı
Web uygulaması, yayımlanmış makalenin sayfasında yazara `.article-meta` içindeki `.read-count` öğesinde okuyucu sayısını `<N> okuyucu` biçiminde göstermelidir (SHALL). Yazar olmayanlara bu öğe gösterilmemelidir (MUST NOT).

#### Scenario: AC-read-counts-015 Yazar okuyucu sayısını görür
- **GIVEN** yazarın makalesini iki farklı kişi okumuştur
- **WHEN** yazar `/article/<slug>` adresini açar
- **THEN** `.article-meta .read-count` metni `2 okuyucu` olur

#### Scenario: AC-read-counts-016 Tek okuyucu
- **GIVEN** yazarın makalesini bir kişi okumuştur
- **WHEN** yazar `/article/<slug>` adresini açar
- **THEN** `.article-meta .read-count` metni `1 okuyucu` olur

#### Scenario: AC-read-counts-017 Başkası sayıyı görmez
- **GIVEN** yayımlanmış bir makale vardır ve yazar olmayan bir kullanıcı giriş yapmıştır
- **WHEN** bu kullanıcı `/article/<slug>` adresini açar
- **THEN** sayfada `.read-count` öğesi bulunmaz

#### Scenario: AC-read-counts-018 Hiç okunmamış makale
- **GIVEN** yazarın yayımlanmış, hiç okunmamış bir makalesi vardır
- **WHEN** yazar `/article/<slug>` adresini açar
- **THEN** `.article-meta .read-count` metni `0 okuyucu` olur
