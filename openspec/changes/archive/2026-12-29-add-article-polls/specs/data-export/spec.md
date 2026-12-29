## ADDED Requirements

### Requirement: Anketleri ve oyları dışa aktarma
`GET /api/user/export` cevabı, `articles` alanındaki her makalede `poll` alanını `{question, options}` ya da `null` olarak, `pollVotes` alanında da kullanıcının silinmemiş makalelerdeki oylarını `{question, option, article: {slug, title}}` olarak içermelidir (SHALL). Başkalarının oyları bulunmamalıdır (MUST NOT).

#### Scenario: AC-data-export-027 Anket ve oy dosyada bulunur
- **GIVEN** yeni `ali` kullanıcısının `Go`, `Rust` seçenekli anketli bir makalesi vardır ve `ali`, `veli` kullanıcısının anketinde `Evet` seçeneğine oy vermiştir
- **WHEN** `ali` `GET /api/user/export` çağırır
- **THEN** `ali` makalesinin `poll.options` alanı `["Go", "Rust"]` olur
- **AND** `pollVotes` alanı yalnızca `veli` anketinin sorusunu, `Evet` seçeneğini ve makalenin `slug` ile `title` değerlerini içeren tek öğedir
