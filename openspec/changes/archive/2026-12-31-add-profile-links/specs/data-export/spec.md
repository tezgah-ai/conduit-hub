## ADDED Requirements

### Requirement: Profil adreslerini dışa aktarma
`GET /api/user/export` cevabı, en üst düzeydeki `links` alanında kullanıcının profil adreslerini kayıtlı sırayla `{name, url}` öğeleri olarak içermelidir (SHALL). Adresi olmayan kullanıcıda alan boş dizi olmalıdır (MUST).

#### Scenario: AC-data-export-038 Profil adresleri dosyada bulunur
- **GIVEN** yeni `ali` kullanıcısının iki profil adresi vardır, yeni `veli` kullanıcısının hiç adresi yoktur
- **WHEN** iki kullanıcı da `GET /api/user/export` çağırır
- **THEN** `ali` cevabındaki `links` alanı iki adresin `name` ve `url` değerlerini kayıtlı sırayla içerir
- **AND** `veli` cevabındaki `links` alanı `[]` olur
