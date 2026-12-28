# article-versions Specification

## Purpose

Yazarın, makalesinin kaydedilen eski sürümlerini görmesini, okumasını ve birine geri dönmesini API ve web uygulaması üzerinden tanımlar.

## Requirements

### Requirement: Kaydederken önceki sürüm saklanır
Sistem, `PUT /api/articles/:slug` isteği `title`, `description`, `body` ya da `tagList` değerini değiştirdiğinde dördünün önceki değerlerini, önceki `updatedAt` zamanıyla (`savedAt`) bir sürüm olarak saklamalıdır (SHALL). Bu dördü değişmeyen ya da reddedilen istek sürüm oluşturmamalıdır (MUST NOT). Taslaklarda da aynı kural geçerlidir.

#### Scenario: AC-article-versions-001 Güncellemede önceki hâl saklanır
- **GIVEN** yazarın `["a", "b"]` etiketli, hiç güncellenmemiş yayımlanmış bir makalesi vardır
- **WHEN** yazar `body` değerini değiştiren bir `PUT /api/articles/:slug` isteği gönderir ve ardından `GET /api/articles/:slug/versions` çağırır
- **THEN** HTTP status 200 döner
- **AND** `versionsCount` alanı `1` olur
- **AND** `versions[0]` öğesinin `savedAt` alanı makalenin güncellemeden önceki `updatedAt` değeridir
- **AND** `versions[0]` öğesinin `title` alanı makalenin güncellemeden önceki başlığıdır
- **AND** `versions[0]` öğesinde tam sayı bir `id` alanı vardır

#### Scenario: AC-article-versions-002 Sürümler en yeni önce sıralanır
- **GIVEN** yazarın başlığı `Bir <ek>` olan bir makalesi vardır
- **WHEN** yazar başlığı önce `İki <ek>`, sonra `Üç <ek>` yapar ve `GET /api/articles/:slug/versions` çağırır
- **THEN** `versionsCount` alanı `2` olur
- **AND** `versions` öğelerinin `title` değerleri sırasıyla `İki <ek>` ve `Bir <ek>` olur

#### Scenario: AC-article-versions-003 İçeriği değiştirmeyen kayıt sürüm oluşturmaz
- **GIVEN** yazarın hiç güncellenmemiş bir taslağı vardır
- **WHEN** yazar önce mevcut `title`, `description`, `body` ve `tagList` değerleriyle, sonra yalnızca `{"article": {"series": "Dersler"}}`, sonra yalnızca `{"article": {"draft": false}}` gövdesiyle `PUT /api/articles/:slug` çağırır
- **THEN** üç istek de 200 döner
- **AND** `GET /api/articles/:slug/versions` gövdesi `{"versions": [], "versionsCount": 0}` olur

#### Scenario: AC-article-versions-004 Reddedilen güncelleme sürüm oluşturmaz
- **GIVEN** yazarın hiç güncellenmemiş bir makalesi vardır
- **WHEN** yazar `{"article": {"body": "yeni", "title": ""}}` gövdesiyle `PUT /api/articles/:slug` çağırır
- **THEN** HTTP status 422 döner
- **AND** `GET /api/articles/:slug/versions` cevabında `versionsCount` alanı `0` olur

#### Scenario: AC-article-versions-005 Taslağın önceki hâli de saklanır
- **GIVEN** yazarın bir taslağı vardır
- **WHEN** yazar taslağın `body` değerini değiştirir
- **THEN** `GET /api/articles/:slug/versions` cevabında `versionsCount` alanı `1` olur

### Requirement: Eski bir sürümü okuma
Sistem, yazarın `GET /api/articles/:slug/versions/:id` isteğine 200 ile `version` nesnesini (`id`, `savedAt`, `title`, `description`, `body`, `tagList`) döndürmelidir (SHALL). `id` bu makalenin bir sürümü değilse 404 dönmelidir (MUST).

#### Scenario: AC-article-versions-006 Sürümün içeriği
- **GIVEN** yazarın `["a", "b"]` etiketli makalesinin `title`, `description`, `body` ve `tagList` değerleri bir kez değiştirilmiştir
- **WHEN** yazar listedeki `id` ile `GET /api/articles/:slug/versions/:id` çağırır
- **THEN** HTTP status 200 döner
- **AND** `version.title`, `version.description` ve `version.body` alanları değişiklikten önceki değerlerdir
- **AND** `version.tagList` alanı `["a", "b"]` olur

#### Scenario: AC-article-versions-007 Bu makaleye ait olmayan sürüm
- **GIVEN** yazarın birer kez güncellenmiş iki makalesi vardır
- **WHEN** yazar birinci makalenin adresinde `id` olarak ikinci makalenin sürüm `id` değeriyle, `abc` ile ve `999999999999999999999` ile `GET /api/articles/:slug/versions/:id` çağırır
- **THEN** üç cevapta da HTTP status 404 döner
- **AND** üç gövde de `{"errors": {"version": ["not found"]}}` olur

### Requirement: Eski bir sürüme dönme
Sistem, yazarın `POST /api/articles/:slug/versions/:id/restore` isteğiyle `title`, `description`, `body` ve `tagList` değerlerini o sürümdekiler yapıp 200 ile Article döndürmelidir (SHALL). Değişiklik güncelleme kurallarına uymalı: önceki hâl sürüm olarak saklanmalı, `slug` başlığa göre yenilenmelidir (MUST). Öteki alanlar değişmemelidir (MUST NOT).

#### Scenario: AC-article-versions-008 Geri dönünce şimdiki hâl de saklanır
- **GIVEN** yazarın makalesinin `body` değeri `birinci` iken `ikinci` yapılmıştır
- **WHEN** yazar `birinci` gövdeli sürüm için `POST /api/articles/:slug/versions/:id/restore` çağırır
- **THEN** HTTP status 200 döner
- **AND** `article.body` alanı `birinci` olur
- **AND** `GET /api/articles/:slug/versions` cevabında `versionsCount` alanı `2` olur
- **AND** listedeki ilk sürümün `body` değeri `ikinci` olur

#### Scenario: AC-article-versions-009 Başlık da geri gelir
- **GIVEN** yazarın benzersiz başlıklı makalesinin başlığı bir kez değiştirilmiştir
- **WHEN** yazar ilk sürüme döner
- **THEN** `article.title` alanı ilk başlık olur
- **AND** `article.slug` alanı makalenin ilk `slug` değeri olur
- **AND** geri dönmeden önceki `slug` ile `GET /api/articles/:slug` 200 döner

#### Scenario: AC-article-versions-010 Yayım durumu ve seri değişmez
- **GIVEN** yazarın taslakken `body` değeri değiştirilmiş, sonra yayımlanmış ve `series` değeri `Dersler` yapılmış bir makalesi vardır
- **WHEN** yazar eski gövdeli sürüme döner
- **THEN** `article.draft` alanı `false` olur
- **AND** `article.series` alanı `Dersler` olur
- **AND** `article.createdAt` alanı değişmez

#### Scenario: AC-article-versions-011 Şimdiki hâlle aynı sürüme dönme
- **GIVEN** yazar bir sürüme dönmüştür
- **WHEN** aynı sürüm için `restore` isteğini ikinci kez gönderir
- **THEN** HTTP status 200 döner
- **AND** `article.updatedAt` alanı ilk dönüşteki değerdir
- **AND** `versionsCount` değeri ikinci istekle artmaz

### Requirement: Sürümler yalnızca yazara açıktır
Sistem, üç sürüm adresinde token yoksa ya da geçersizse 401, makale yoksa ya da istek yapanın göremediği bir taslaksa 404, istek yapan yazar değilse 403 döndürmeli ve makaleyi değiştirmemelidir (SHALL).

#### Scenario: AC-article-versions-012 Oturumsuz erişim
- **GIVEN** bir kez güncellenmiş yayımlanmış bir makale vardır
- **WHEN** istemci `Authorization` header'ı olmadan sürüm listesini, sürümü ve `restore` adresini çağırır
- **THEN** üç cevapta da HTTP status 401 döner
- **AND** üç gövde de `{"errors": {"token": ["is missing"]}}` olur

#### Scenario: AC-article-versions-013 Başka kullanıcı
- **GIVEN** bir kez güncellenmiş yayımlanmış bir makale vardır
- **WHEN** yazar olmayan bir kullanıcı sürüm listesini, sürümü ve `restore` adresini çağırır
- **THEN** üç cevapta da HTTP status 403 döner
- **AND** üç gövde de `{"errors": {"article": ["forbidden"]}}` olur
- **AND** `GET /api/articles/:slug` cevabında `article.body` alanı güncellenmiş gövdedir

#### Scenario: AC-article-versions-014 Başkasının taslağı
- **GIVEN** bir kez güncellenmiş bir taslak vardır
- **WHEN** yazar olmayan bir kullanıcı taslağın sürüm listesini çağırır
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"article": ["not found"]}}` olur

### Requirement: Silinen makalenin sürümleri
Sistem, silinen yazılardaki bir makalenin sürüm adreslerine yazar için de 404 döndürmeli, makale geri getirildiğinde sürümleri de geri gelmelidir (SHALL).

#### Scenario: AC-article-versions-015 Silme ve geri getirme
- **GIVEN** yazarın bir kez güncellenmiş bir makalesi vardır
- **WHEN** yazar makaleyi siler, sürüm listesini çağırır, makaleyi silinen yazılardan geri getirir ve listeyi yeniden çağırır
- **THEN** ilk liste isteği 404 döner
- **AND** ikinci liste isteğinde `versionsCount` alanı `1` olur

### Requirement: Web'de sürüm listesi ve okuma
Web uygulaması, yazarın `Diğer işlemler` menüsündeki `Eski Sürümler` ile `/article/:slug/versions` sayfasını açmalı, sürümleri `.version-list` içinde en yeni önce, tarih, saat ve başlıkla listelemeli, seçilen sürümü `.version-content` içinde makale sayfasıyla aynı güvenlik kurallarıyla göstermelidir (SHALL).

#### Scenario: AC-article-versions-016 Menüden sürüm listesine gitme
- **GIVEN** yazarın başlığı iki kez değiştirilmiş bir makalesi vardır
- **WHEN** yazar makale sayfasında `Diğer işlemler` menüsünden `Eski Sürümler` seçer
- **THEN** adres `/article/<slug>/versions` olur
- **AND** `.version-list` içinde iki `.version-item` öğesi en yeni önce eski başlıkları gösterir
- **AND** her öğedeki `time` öğesinin `datetime` değeri sürümün `savedAt` değeridir
- **AND** her `time` öğesinin metni yılı ve saati `SS:dd` biçiminde içerir

#### Scenario: AC-article-versions-017 Sürümü açıp okuma
- **GIVEN** eski gövdesi `## Ara başlık` satırı ve `<b>ham</b>` metni içeren bir makalenin yazarı sürüm listesindedir
- **WHEN** o sürümün `.version-item` öğesine tıklar
- **THEN** `.version-content` içinde `Ara başlık` metinli bir `h2` öğesi vardır
- **AND** `.version-content` içinde `<b>ham</b>` metni görünür
- **AND** `.version-content` sürümün başlığını, açıklamasını ve etiketlerini gösterir

#### Scenario: AC-article-versions-018 Eski sürümü olmayan makale
- **GIVEN** yazarın hiç güncellenmemiş bir taslağı vardır
- **WHEN** yazar taslağın `Diğer işlemler` menüsünden `Eski Sürümler` seçer
- **THEN** sayfada `Henüz eski sürüm yok` metni görünür

#### Scenario: AC-article-versions-019 Sürüm sayfasına başkasının erişimi
- **GIVEN** bir kez güncellenmiş yayımlanmış bir makale vardır
- **WHEN** yazar olmayan oturumlu bir kullanıcı ve oturumsuz bir ziyaretçi `/article/<slug>/versions` adresini ayrı ayrı açar
- **THEN** oturumlu kullanıcının adresi `/article/<slug>` olur
- **AND** oturumsuz ziyaretçinin adresi `/login` olur

#### Scenario: AC-article-versions-020 Telefonda sürüm okuma
- **GIVEN** eski gövdesinde 200 karakterlik boşluksuz bir sözcük olan bir makalenin yazarı 360x740 px ekranda sürüm listesindedir
- **WHEN** o sürümü açar
- **THEN** sayfanın `scrollWidth` değeri 360'ı aşmaz

### Requirement: Web'de eski sürüme dönme
Web uygulaması, açılan sürümde `Bu Sürüme Dön` butonu sunmalı; başarılı dönüşten sonra makalenin güncel adresindeki sayfayı açmalıdır (SHALL). İstek başarısız olursa sayfada kalmalı ve `.error-messages` listesinde `İstek tamamlanamadı` göstermelidir (MUST).

#### Scenario: AC-article-versions-021 Sayfadan geri dönme
- **GIVEN** yazar, gövdesinden bir paragraf silinmiş makalesinin eski sürümünü açmıştır
- **WHEN** `Bu Sürüme Dön` butonuna basar
- **THEN** adres `/article/<slug>` olur
- **AND** `.article-content` silinen paragrafı gösterir

#### Scenario: AC-article-versions-022 Geri dönüş başarısız olur
- **GIVEN** yazar bir sürümü açmış, ardından makale başka bir yerden silinmiştir
- **WHEN** `Bu Sürüme Dön` butonuna basar
- **THEN** `.error-messages` listesinde `İstek tamamlanamadı` görünür
- **AND** adres `/article/<slug>/versions` olarak kalır

### Requirement: Dönüş butonu etiketlerden ayrı satırdadır
Web uygulaması, açılan sürümde `Bu Sürüme Dön` butonunu etiketlerin altında, onlardan boşlukla ayrılmış bir satırda göstermelidir (SHALL).

#### Scenario: AC-article-versions-023 Buton etiketlerin altında durur
- **GIVEN** `["a", "b"]` etiketli makalesinin gövdesini bir kez değiştirmiş yazar sürüm listesindedir
- **WHEN** o sürümü önce 1280x800 px, sonra 360x740 px ekranda açar
- **THEN** iki genişlikte de `Bu Sürüme Dön` butonunun üst kenarı, `.version-content` içindeki en alttaki etiketin alt kenarından en az 8 px aşağıdadır
