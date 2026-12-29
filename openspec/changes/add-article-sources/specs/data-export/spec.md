## ADDED Requirements

### Requirement: Yazı kaynaklarını dışa aktarma
`GET /api/user/export` cevabında `articles` alanındaki her makale, kaynaklarını kayıtlı sırayla `sources` dizisinde (`name`, `url`) taşımalıdır (SHALL).

#### Scenario: AC-data-export-030 Kaynaklar dışa aktarılır
- **GIVEN** kullanıcının iki kaynaklı bir makalesi ve kaynaksız bir makalesi vardır
- **WHEN** kullanıcı `GET /api/user/export` çağırır
- **THEN** ilk makalenin `sources` dizisi iki kaynağın `name` ve `url` değerlerini kayıtlı sırayla içerir
- **AND** ikinci makalenin `sources` değeri boş bir dizidir
