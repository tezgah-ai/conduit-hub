## ADDED Requirements

### Requirement: Kendi eski adresinin yeniden kullanılması
Güncelleme ya da sürüme dönme `slug`'ı yenilerken, makalenin yeni başlığa ait kendi eski `slug`'ı varsa (ek almış olsa da) sistem yeni ek üretmeden onu kullanmalıdır (SHALL). Başka makalenin güncel ya da eski `slug`'ı alınmamalıdır (MUST NOT).

#### Scenario: AC-articles-079 Ek almış ilk adres geri gelir
- **GIVEN** aynı benzersiz başlıkla önce `A`, sonra `B` makalesi oluşturulmuştur
- **AND** `B` makalesinin başlığı bir kez değiştirilmiştir
- **WHEN** yazar `B` makalesinin `title` değerini yeniden ilk başlık yapar
- **THEN** `article.slug` alanı `B` makalesinin ilk `slug` değeri olur
- **AND** `B` makalesinin ara `slug` değeriyle `GET /api/articles/:slug` cevabında `article.slug` alanı ilk `slug` değeridir
- **AND** `A` makalesinin `slug` değeriyle `GET /api/articles/:slug` `A` makalesini döner

#### Scenario: AC-articles-080 Ayrılmış başlığın ekli adresi geri gelir
- **GIVEN** `Feed` başlığıyla oluşturulan makalenin başlığı bir kez değiştirilmiştir
- **WHEN** yazar `title` değerini yeniden `Feed` yapar
- **THEN** `article.slug` alanı makalenin ilk `slug` değeri olur

#### Scenario: AC-articles-081 Eksiz adres boşalmış olsa da kendi adresi kullanılır
- **GIVEN** aynı benzersiz başlıkla önce `A`, sonra `B` makalesi oluşturulmuş ve `B` makalesinin başlığı değiştirilmiştir
- **AND** `A` makalesi silinmiş ve silinen yazılardan kalıcı olarak silinmiştir
- **WHEN** yazar `B` makalesinin `title` değerini yeniden ilk başlık yapar
- **THEN** `article.slug` alanı `B` makalesinin ilk `slug` değeri olur

#### Scenario: AC-articles-082 Sürüme dönünce ekli adres geri gelir
- **GIVEN** aynı benzersiz başlıkla iki makale oluşturulmuş ve ikincisinin başlığı bir kez değiştirilmiştir
- **WHEN** yazar ikinci makalede ilk sürüm için `POST /api/articles/:slug/versions/:id/restore` çağırır
- **THEN** `article.slug` alanı ikinci makalenin ilk `slug` değeri olur
