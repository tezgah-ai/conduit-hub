## ADDED Requirements

### Requirement: En çok beğenilen yorumun üstte gösterilmesi
Web uygulaması, makale sayfası açılırken beğenisi olan, gizli olmayan üst düzey yorumlardan en çok beğenileni cevaplarıyla birlikte en üstte göstermelidir (SHALL). Eşitlikte en yeni yorum seçilmelidir (MUST). Sayfa açıkken beğeni değişse de yorumlar yer değiştirmemelidir (MUST NOT).

#### Scenario: AC-comments-063 En çok beğenilen yorum üsttedir
- **GIVEN** bir makaleye sırayla `eski`, `orta` ve `yeni` yorumları yazılmış, `eski` yorumunu iki, `orta` yorumunu bir kullanıcı beğenmiştir
- **WHEN** oturumsuz ziyaretçi makale sayfasını açar
- **THEN** yorum kartlarının metinleri sırasıyla `eski`, `yeni`, `orta` olur

#### Scenario: AC-comments-064 Eşit beğenide yeni yorum üsttedir
- **GIVEN** bir makaleye sırayla `ilk`, `ikinci` ve `üçüncü` yorumları yazılmış, `ilk` ve `ikinci` yorumlarını birer kullanıcı beğenmiştir
- **WHEN** oturumsuz ziyaretçi makale sayfasını açar
- **THEN** yorum kartlarının metinleri sırasıyla `ikinci`, `üçüncü`, `ilk` olur

#### Scenario: AC-comments-065 Cevaplar üstteki yorumla birlikte taşınır
- **GIVEN** bir makaleye sırayla `ilk` ve `ikinci` yorumları, sonra `ilk` yorumuna `cevap1` ve `cevap2` cevapları yazılmış, `ilk` yorumunu bir kullanıcı beğenmiştir
- **WHEN** oturumsuz ziyaretçi makale sayfasını açar
- **THEN** yorum kartlarının metinleri sırasıyla `ilk`, `cevap1`, `cevap2`, `ikinci` olur

#### Scenario: AC-comments-066 Beğenilen cevap üst yorumundan ayrılmaz
- **GIVEN** bir makaleye sırayla `ilk`, `ikinci` ve `üçüncü` yorumları, sonra `ikinci` yorumuna `cevap` yazılmış, `cevap` metnini iki, `ilk` yorumunu bir kullanıcı beğenmiştir
- **WHEN** oturumsuz ziyaretçi makale sayfasını açar
- **THEN** yorum kartlarının metinleri sırasıyla `ilk`, `üçüncü`, `ikinci`, `cevap` olur

#### Scenario: AC-comments-067 Gizli yorum üste alınmaz
- **GIVEN** bir makaleye sırayla `ilk` ve `ikinci` yorumları yazılmış, `ilk` yorumunu bir kullanıcı beğenmiş, sonra makale yazarı `ilk` yorumunu gizlemiştir
- **WHEN** makale yazarı makale sayfasını açar
- **THEN** yorum kartlarının metinleri sırasıyla `ikinci`, `ilk` olur

#### Scenario: AC-comments-068 Yeni yorum üstteki yorumun altına gelir
- **GIVEN** bir makaleye sırayla `eski` ve `yeni` yorumları yazılmış, `eski` yorumunu bir kullanıcı beğenmiştir ve oturumlu kullanıcı makale sayfasındadır
- **WHEN** yorum alanına `taze` yazıp `Yorum Gönder` butonuna basar
- **THEN** yorum kartlarının metinleri sayfa yenilenmeden sırasıyla `eski`, `taze`, `yeni` olur

#### Scenario: AC-comments-069 Beğenince sıra yenilemeye kadar değişmez
- **GIVEN** bir makaleye sırayla `ilk` ve `ikinci` yorumları yazılmıştır, beğeni yoktur ve başka bir kullanıcı makale sayfasındadır
- **WHEN** `ilk` yorumunu beğenir, beğeninin kaydedildiğini görür ve sonra sayfayı yeniler
- **THEN** yenilemeden önce yorum kartlarının metinleri sırasıyla `ikinci`, `ilk` olur
- **AND** yenilemeden sonra sıra `ilk`, `ikinci` olur

#### Scenario: AC-comments-070 Üst yorumu silinmiş cevap üste alınır
- **GIVEN** bir makaleye `ilk` yorumu, ona `cevap` ve sonra `ikinci` yorumu yazılmış, `cevap` metnini bir kullanıcı beğenmiş ve `ilk` yorumu silinmiştir
- **WHEN** oturumsuz ziyaretçi makale sayfasını açar
- **THEN** yorum kartlarının metinleri sırasıyla `cevap`, `ikinci` olur

## MODIFIED Requirements

### Requirement: Makale sayfasında yorumları gösterme
Web uygulaması, `/article/:slug` sayfasında oturum istemeden makalenin, ziyaretçinin ya da kullanıcının görebildiği yorumlarını göstermeli, öteki üst düzey yorumları en yeniden eskiye sıralamalıdır (SHALL). Her yorum `.card` içinde, metni `.card-block` içinde, sahibinin username'i ve `.comment-author-img` avatarı ile gösterilmelidir (MUST). Yorum metninde link, kalın ve eğik dışında biçim olmamalı, HTML çalışmamalıdır (MUST NOT).

#### Scenario: AC-comments-019 Ziyaretçi yorumları görür
- **GIVEN** bir makalede `jake` kullanıcısının `image` değeri olmadan eklediği bir yorum vardır
- **WHEN** oturumsuz ziyaretçi `/article/<slug>` adresini açar
- **THEN** `.card:not(.comment-form) .card-block` yorum metnini gösterir
- **AND** yorum kartında `jake` username'i görünür
- **AND** `.comment-author-img` öğesinin `src` değeri `data:image/svg+xml` ile başlar ve SVG'nin `<text>` metni `J` olur

#### Scenario: AC-comments-020 Yorumdaki HTML çalışmaz
- **GIVEN** metni `<img src="x" onerror="window.__xss = 1">` olan bir yorum vardır
- **WHEN** makale sayfası açılır
- **THEN** yorum kartında bu metin yazıldığı gibi görünür
- **AND** `window.__xss` tanımsız kalır
