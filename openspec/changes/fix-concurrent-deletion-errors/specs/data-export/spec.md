## MODIFIED Requirements

### Requirement: Dışa aktarma yalnızca sahibine aittir
Sistem, `GET /api/user/export` isteğinde token yoksa ya da geçersizse veya hesabı silinmişse 401 döndürmelidir (SHALL). Hesap veriler okunurken silinirse de cevap 401 olmalı, yarım veriyle 200 ya da sunucu hatası dönmemelidir (MUST). Cevap başkalarının e-postasını, taslaklarını, makale gövdelerini ve yorum metinlerini içermemelidir (MUST NOT).

#### Scenario: AC-data-export-009 Başkasının içeriği bulunmaz
- **GIVEN** `veli` kullanıcısının bir taslağı ve yayımlanmış bir makalesi vardır, `ali` bu makaleyi favorilemiş ve `veli` de `ali` kullanıcısının makalesine yorum yazmıştır
- **WHEN** `ali` `GET /api/user/export` çağırır
- **THEN** cevap metninde `veli` kullanıcısının e-postası geçmez
- **AND** cevap metninde `veli` kullanıcısının taslağının başlığı geçmez
- **AND** cevap metninde `veli` kullanıcısının makale gövdesi geçmez
- **AND** cevap metninde `veli` kullanıcısının yorum metni geçmez

#### Scenario: AC-data-export-010 Token'sız ve geçersiz token'lı istek
- **GIVEN** API çalışıyor
- **WHEN** istemci `GET /api/user/export` isteğini önce `Authorization` header'ı olmadan, sonra `Authorization: Token abc.def.ghi` ile gönderir
- **THEN** iki cevapta da HTTP status 401 döner
- **AND** ilk gövde `{"errors": {"token": ["is missing"]}}` olur
- **AND** ikinci gövde `{"errors": {"token": ["is invalid"]}}` olur

#### Scenario: AC-data-export-011 Silinen hesabın token'ı
- **GIVEN** kullanıcı hesabını silmiştir
- **WHEN** istemci eski token ile `GET /api/user/export` çağırır
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is invalid"]}}` olur

#### Scenario: AC-data-export-023 Dışa aktarma sırasında hesap silinir
- **GIVEN** yeni bir kullanıcının bir makalesi ve bu makalede bir yorumu vardır
- **WHEN** kullanıcı `GET /api/user/export` çağırırken aynı anda hesabını siler
- **THEN** dışa aktarma isteği HTTP status 200 ya da 401 döner
- **AND** 200 döndüğünde `articles` ve `comments` alanlarında makale ile yorum bulunur
- **AND** 401 döndüğünde gövde `{"errors": {"token": ["is invalid"]}}` olur
- **AND** hesap silme isteği HTTP status 204 döner
