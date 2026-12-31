## ADDED Requirements

### Requirement: Yazar gruplarını dışa aktarma
Sistem, `GET /api/user/export` cevabının `followGroups` alanında kullanıcının gruplarını ilk açılan başta, `{name, authors}` öğeleri ve alfabetik username'lerle içermelidir (SHALL). Başkalarının grupları bulunmamalıdır (MUST NOT).

#### Scenario: AC-data-export-040 Yazar grupları dosyada
- **GIVEN** yeni `ali` kullanıcısı sırayla `Yemek` ve `Yazılım` gruplarını açmış, takip ettiği `veli` yazarını `Yemek` grubuna koymuştur
- **WHEN** `ali` ve `veli` `GET /api/user/export` çağırır
- **THEN** `ali` cevabında `followGroups` alanı `[{"name": "Yemek", "authors": ["<veli>"]}, {"name": "Yazılım", "authors": []}]` olur
- **AND** `veli` cevabında `followGroups` alanı `[]` olur
