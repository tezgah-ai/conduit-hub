## MODIFIED Requirements

### Requirement: Günlük öneri sınırı
Sistem, gönderenin son 24 saatte on kabul edilmiş önerisi varsa yenisini 422 ve `{"errors": {"recommendation": ["daily limit reached"]}}` ile reddetmelidir (SHALL). Önerilen makale kalıcı olarak ya da alıcının hesabı silinse de kabul edilmiş öneri sayılmaya devam etmelidir (MUST). Reddedilen istek sınırdan düşmemelidir (MUST NOT).

#### Scenario: AC-article-recommendations-007 On birinci öneri reddedilir
- **GIVEN** `ali` kullanıcısının takipçisi `veli` ve on bir yayımlanmış makale vardır; `ali` dokuz makaleyi `veli` için önermiş ve bunlardan birini yeniden önerip `already sent` almıştır
- **WHEN** `ali` onuncu ve on birinci makaleyi sırayla `veli` için önerir
- **THEN** onuncu makale için HTTP status 201 döner
- **AND** on birinci makale için 422 ile `{"errors": {"recommendation": ["daily limit reached"]}}` döner

#### Scenario: AC-article-recommendations-022 Makaleyi kalıcı silmek sınırı açmaz
- **GIVEN** `ali` kendi on makalesini takipçisi `veli` için önermiş, sonra bunlardan birini silip silinen yazılardan kalıcı olarak da silmiştir
- **WHEN** `ali` yayımlanmış başka bir makaleyi `veli` için önerir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"recommendation": ["daily limit reached"]}}` olur

#### Scenario: AC-article-recommendations-023 Alıcının hesabını silmesi sınırı açmaz
- **GIVEN** `veli` ve `ayse`, `ali` kullanıcısını takip etmektedir; `ali` on makaleyi `veli` için önermiş, sonra `veli` hesabını silmiştir
- **WHEN** `ali` bu makalelerden birini `ayse` için önerir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"recommendation": ["daily limit reached"]}}` olur

### Requirement: Öneri alıcılarının listesi
`GET /api/articles/:slug/recommendations`, 200 ile token sahibinin bütün takipçilerini `followers` dizisinde username sırasıyla, `username`, `image` ve `recommended` alanlarıyla döndürmelidir (SHALL). Token sahibi, kendisini takip ettiği kayıtlı olsa da listede bulunmamalıdır (MUST NOT). `recommended`, bu makale o kişiye önerildiyse `true` olmalıdır (MUST).

#### Scenario: AC-article-recommendations-012 Takipçi listesi
- **GIVEN** `b-veli` ve `a-ayse` adlı kullanıcılar `ali` kullanıcısını takip etmektedir, `ali` bir makaleyi `b-veli` için önermiştir ve takip etmeyen başka bir kullanıcı vardır
- **WHEN** `ali` bu makale için `GET /api/articles/:slug/recommendations` çağırır
- **THEN** HTTP status 200 döner
- **AND** `followers` dizisindeki username'ler sırasıyla `a-ayse`, `b-veli` olur
- **AND** `recommended` değerleri sırasıyla `false`, `true` olur
