## MODIFIED Requirements

### Requirement: Yazar gruplarını dışa aktarma
Sistem, `GET /api/user/export` cevabının `followGroups` alanında kullanıcının gruplarını ilk açılan başta, `{name, authors, notify}` öğeleri ve alfabetik username'lerle içermelidir (SHALL). Başkalarının grupları bulunmamalıdır (MUST NOT).

#### Scenario: AC-data-export-040 Yazar grupları dosyada
- **GIVEN** yeni `ali` kullanıcısı sırayla `Yemek` ve `Yazılım` gruplarını açmış, takip ettiği `veli` yazarını `Yemek` grubuna koymuştur
- **WHEN** `ali` ve `veli` `GET /api/user/export` çağırır
- **THEN** `ali` cevabında `followGroups` alanı `[{"name": "Yemek", "authors": ["<veli>"], "notify": false}, {"name": "Yazılım", "authors": [], "notify": false}]` olur
- **AND** `veli` cevabında `followGroups` alanı `[]` olur

#### Scenario: AC-data-export-043 Açık grup bildirimi dosyada
- **GIVEN** `ali` iki grup açmış ve yalnızca birincisinin bildirimini açmıştır
- **WHEN** `ali` `GET /api/user/export` çağırır
- **THEN** `followGroups` alanındaki birinci öğenin `notify` değeri `true` olur
- **AND** ikinci öğenin `notify` değeri `false` olur
