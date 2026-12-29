# tag-muting Specification

## Purpose

Oturumlu kullanıcının bir etiketi susturarak o etiketli yazıları ana sayfa listelerinden ve kişisel akışından çıkarmasını ve susturmayı geri almasını tanımlar.

## Requirements

### Requirement: Etiketi susturma ve susturmayı kaldırma
Sistem, geçerli token'lı `POST /api/tags/:tag/mute` ile etiketi susturmalı, `DELETE` ile susturmayı kaldırmalı ve 200 ile `{"tag": {"name": <etiket>, "muted": <bool>}}` döndürmelidir (SHALL). Tekrarlanan istek aynı sonucu vermelidir (MUST). `GET /api/tags/muted` token sahibinin susturduğu etiketleri alfabetik sırayla `tags` dizisinde döndürmelidir (MUST).

#### Scenario: AC-tag-muting-001 Etiketi susturma
- **GIVEN** yeni bir kullanıcı vardır
- **WHEN** kullanıcı sırayla `b-<benzersiz>` ve `a-<benzersiz>` etiketleri için `POST /api/tags/:tag/mute` çağırır
- **THEN** iki cevapta da HTTP status 200 döner
- **AND** ilk gövde `{"tag": {"name": "b-<benzersiz>", "muted": true}}` olur
- **AND** kullanıcının `GET /api/tags/muted` cevabı `{"tags": ["a-<benzersiz>", "b-<benzersiz>"]}` olur
- **AND** başka bir yeni kullanıcının `GET /api/tags/muted` cevabı `{"tags": []}` olur

#### Scenario: AC-tag-muting-002 Susturmayı kaldırma
- **GIVEN** kullanıcı takip ettiği yazarın tek makalesindeki `t` etiketini susturmuştur
- **WHEN** kullanıcı `DELETE /api/tags/<t>/mute` çağırır
- **THEN** HTTP status 200 döner
- **AND** `tag.muted` alanı `false` olur
- **AND** kullanıcının `GET /api/tags/muted` cevabı `{"tags": []}` olur
- **AND** kullanıcının `GET /api/articles/feed` cevabında `articlesCount` alanı `1` olur

#### Scenario: AC-tag-muting-003 Tekrarlanan istekler
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** `/api/tags/<t>/mute` adresine sırayla iki kez `POST`, sonra iki kez `DELETE` gönderir
- **THEN** dört istek de HTTP status 200 döner
- **AND** `tag.muted` değerleri sırasıyla `true`, `true`, `false`, `false` olur

### Requirement: Susturma isteği kontrolleri
Sistem, `POST`, `DELETE /api/tags/:tag/mute` ve `GET /api/tags/muted` isteklerinde token yoksa ya da geçersizse 401 döndürmelidir (SHALL). 100 karakterden uzun ya da NUL karakteri içeren etiket 422 döndürmeli, susturma oluşturmamalıdır (MUST).

#### Scenario: AC-tag-muting-004 Oturumsuz istekler
- **GIVEN** API çalışıyor
- **WHEN** istemci `Authorization` header'ı olmadan `/api/tags/x/mute` adresine `POST` ve `DELETE`, `/api/tags/muted` adresine `GET` gönderir
- **THEN** üç istek de HTTP status 401 döner
- **AND** üç cevabın gövdesi `{"errors": {"token": ["is missing"]}}` olur

#### Scenario: AC-tag-muting-005 Çok uzun ve saklanamayan etiket
- **GIVEN** yeni bir kullanıcı vardır
- **WHEN** 100 karakterlik bir etiketi, 101 karakterlik bir etiketi ve `a%00b` etiketini `POST /api/tags/:tag/mute` ile susturmayı dener
- **THEN** ilk istek HTTP status 200 döner
- **AND** ikinci istek 422 ile `{"errors": {"tag": ["is too long (maximum is 100 characters)"]}}` döner
- **AND** üçüncü istek 422 ile `{"errors": {"tag": ["is invalid"]}}` döner
- **AND** `GET /api/tags/muted` cevabındaki `tags` dizisinde yalnızca ilk etiket bulunur

### Requirement: Susturma ile takip birlikte bulunmaz
Sistem, takip edilen bir etiket susturulduğunda takibi bırakmalı, susturulan bir etiket takip edildiğinde susturmayı kaldırmalıdır (SHALL). Susturmayı kaldırmak eski takibi geri getirmemelidir (MUST NOT).

#### Scenario: AC-tag-muting-006 Takip edilen etiketi susturmak
- **GIVEN** kullanıcı `t` etiketini takip etmektedir
- **WHEN** `POST /api/tags/<t>/mute`, ardından `DELETE /api/tags/<t>/mute` çağırır
- **THEN** kullanıcının `GET /api/tags/followed` cevabı `{"tags": []}` olur
- **AND** kullanıcının `GET /api/tags/muted` cevabı `{"tags": []}` olur

#### Scenario: AC-tag-muting-007 Susturulan etiketi takip etmek
- **GIVEN** kullanıcı `t` etiketini susturmuştur
- **WHEN** `POST /api/tags/<t>/follow` çağırır
- **THEN** kullanıcının `GET /api/tags/followed` cevabı `{"tags": ["<t>"]}` olur
- **AND** kullanıcının `GET /api/tags/muted` cevabı `{"tags": []}` olur

### Requirement: Kişisel akışta susturulan etiketler
Sistem, `GET /api/articles/feed` cevabında susturulan bir etiketi taşıyan makaleleri döndürmemeli ve `articlesCount` alanında saymamalıdır (SHALL NOT). Bu kural, yazarı takip edilen ya da takip edilen başka bir etiketi taşıyan makaleler için de geçerlidir (MUST).

#### Scenario: AC-tag-muting-008 Susturulan etiketli yazı akışa girmez
- **GIVEN** kullanıcı `x` yazarını ve `u` etiketini takip etmekte, `t` etiketini susturmuştur; `x` `t` etiketli `A` ile etiketsiz `B` makalesini, başka bir yazar `t` ve `u` etiketli `C` makalesini yayımlamıştır
- **WHEN** kullanıcı `GET /api/articles/feed` çağırır
- **THEN** `articles` alanındaki tek makalenin başlığı `B` olur
- **AND** `articlesCount` alanı `1` olur

### Requirement: Makale listesinde hideMuted
Sistem, token'lı `GET /api/articles?hideMuted=true` isteğinde token sahibinin susturduğu etiketleri taşıyan makaleleri listeden ve `articlesCount` alanından çıkarmalıdır (SHALL). Token sahibinin kendi makaleleri çıkarılmamalıdır (MUST NOT). `hideMuted=true` olmayan istekte susturma uygulanmamalıdır (MUST NOT).

#### Scenario: AC-tag-muting-009 Susturulan etiketli yazı listeden çıkar
- **GIVEN** kullanıcı `t` etiketini susturmuştur ve `x` yazarı `t` etiketli `A` ile etiketsiz `B` makalesini yayımlamıştır
- **WHEN** kullanıcı `GET /api/articles?author=<x>&hideMuted=true` isteğini `sort` olmadan ve `sort=favorites` ile gönderir
- **THEN** iki cevapta da `articles` alanındaki tek makalenin başlığı `B` olur
- **AND** iki cevapta da `articlesCount` alanı `1` olur

#### Scenario: AC-tag-muting-010 hideMuted olmayan liste değişmez
- **GIVEN** kullanıcı `t` etiketini susturmuştur ve `x` yazarının `t` etiketli tek bir makalesi vardır
- **WHEN** kullanıcı `GET /api/articles?tag=<t>` ve `GET /api/articles?author=<x>` çağırır
- **THEN** iki cevapta da `articlesCount` alanı `1` olur

#### Scenario: AC-tag-muting-011 Kendi yazısı gizlenmez
- **GIVEN** kullanıcı `t` etiketini susturmuş ve kendisi `t` etiketli bir makale yayımlamıştır
- **WHEN** kullanıcı `GET /api/articles?author=<kendisi>&hideMuted=true` çağırır
- **THEN** `articlesCount` alanı `1` olur

#### Scenario: AC-tag-muting-012 Harf farkı ayrı etikettir
- **GIVEN** kullanıcı `t-<benzersiz>` etiketini susturmuştur ve `x` yazarının yalnızca `T-<benzersiz>` etiketli bir makalesi vardır
- **WHEN** kullanıcı `GET /api/articles?author=<x>&hideMuted=true` çağırır
- **THEN** `articlesCount` alanı `1` olur

### Requirement: Ana sayfa listelerinde susturma
Web uygulaması, `Genel Akış`, `En Beğenilenler` ve `Akışım` listelerinde oturumlu kullanıcının susturduğu etiketleri taşıyan başkalarının makalelerini göstermemelidir (SHALL NOT). `/tag/:tag` sayfası susturulan etiketin makalelerini göstermeye devam etmelidir (MUST). Arama sonuçları her tarih aralığında ve sıralamada bu makaleleri de göstermeli (MUST), arama isteği `hideMuted=true` taşımamalıdır (MUST NOT).

#### Scenario: AC-tag-muting-013 Genel Akış ve Akışım yazıyı gizler
- **GIVEN** oturumlu kullanıcı `x` yazarını takip etmekte ve `t` etiketini susturmuştur; `x` az önce `t` etiketli `A` ve etiketsiz `B` makalesini yayımlamıştır
- **WHEN** `/` ve `/?feed=following` adreslerini sırayla açar
- **THEN** iki sayfada da `B` makalesinin `.article-preview` kartı görünür
- **AND** iki sayfada da `A` makalesinin kartı bulunmaz

#### Scenario: AC-tag-muting-014 En Beğenilenler yazıyı gizler
- **GIVEN** oturumlu kullanıcı `t` etiketini susturmuştur; başka bir yazarın `t` etiketli `A` ve etiketsiz `B` makaleleri listenin ilk sayfasına girecek kadar favorilenmiştir
- **WHEN** `/?feed=popular` adresini açar
- **THEN** `B` makalesinin `.article-preview` kartı görünür
- **AND** `A` makalesinin kartı bulunmaz

#### Scenario: AC-tag-muting-026 Arama susturulan etiketli yazıyı gizlemez
- **GIVEN** oturumlu kullanıcı `t` etiketini susturmuştur ve başka bir yazar, başlığında benzersiz `u` kelimesi olan `t` etiketli `A` makalesini az önce yayımlamıştır
- **WHEN** kullanıcı `/?q=<u>` adresini açar, ardından `En çok beğenilen` ve `Son bir hafta` seçeneklerini seçer
- **THEN** `A` makalesinin `.article-preview` kartı açılışta görünür
- **AND** kart iki seçimden sonra da görünür
- **AND** aramanın `GET /api/articles` isteklerinin hiçbiri `hideMuted` parametresi taşımaz

### Requirement: Etiket sayfasında susturma butonu
Web uygulaması, `/tag/:tag` sayfasında duruma göre `Sustur: {etiket}` ya da `Susturmayı kaldır: {etiket}` butonunu göstermeli, buton sayfa yenilenmeden çalışmalı ve takip butonunun durumunu da güncel tutmalıdır (SHALL). Ziyaretçi butona basınca `/login` açılmalıdır (MUST). İstek başarısızsa buton değişmemeli, `İstek tamamlanamadı` görünmelidir (MUST).

#### Scenario: AC-tag-muting-015 Etiket sayfasından susturma
- **GIVEN** oturumlu kullanıcı, başka bir yazarın makalesi bulunan `t` etiketinin `/tag/<t>` sayfasındadır
- **WHEN** `Sustur: <t>` butonuna basar
- **THEN** sayfa yenilenmeden `Susturmayı kaldır: <t>` butonu görünür
- **AND** sayfa yenilendikten sonra `Susturmayı kaldır: <t>` butonu görünür
- **AND** yenilenen sayfada makalenin `.article-preview` kartı görünür

#### Scenario: AC-tag-muting-016 Takip edilen etiket susturulunca takip butonu değişir
- **GIVEN** oturumlu kullanıcı takip ettiği `t` etiketinin `/tag/<t>` sayfasındadır
- **WHEN** `Sustur: <t>` butonuna basar
- **THEN** sayfa yenilenmeden `Takip et: <t>` butonu görünür

#### Scenario: AC-tag-muting-017 Susturulan etiket takip edilince susturma butonu değişir
- **GIVEN** oturumlu kullanıcı susturduğu `t` etiketinin `/tag/<t>` sayfasındadır
- **WHEN** `Takip et: <t>` butonuna basar
- **THEN** sayfa yenilenmeden `Sustur: <t>` butonu görünür

#### Scenario: AC-tag-muting-018 Ziyaretçi butona basar
- **GIVEN** ziyaretçi `/tag/<t>` sayfasındadır
- **WHEN** `Sustur: <t>` butonuna basar
- **THEN** adres `/login` olur

#### Scenario: AC-tag-muting-019 Susturma isteği başarısız olur
- **GIVEN** oturumlu kullanıcı `/tag/<t>` sayfasındadır ve susturma isteği 500 döner
- **WHEN** `Sustur: <t>` butonuna basar
- **THEN** sayfada `İstek tamamlanamadı` metni görünür
- **AND** `Sustur: <t>` butonu görünür

### Requirement: Ayarlarda susturulan etiketler
Web uygulaması, `/settings` sayfasının `Susturulan etiketler` bölümünde her etiketi `.muted-tag` öğesinde, etiket sayfasına giden link ve `Susturmayı kaldır: {etiket}` butonuyla göstermelidir (SHALL). Hiç yoksa `Susturduğunuz etiket yok` görünmelidir (MUST). Buton sayfa yenilenmeden etiketi listeden çıkarmalıdır (MUST). Liste alınamaz ya da istek başarısız olursa `İstek tamamlanamadı` görünmelidir (MUST).

#### Scenario: AC-tag-muting-020 Susturulan etiketler listelenir
- **GIVEN** oturumlu kullanıcı sırayla `b-<benzersiz>` ve `a-<benzersiz>` etiketlerini susturmuştur
- **WHEN** `/settings` adresini açar
- **THEN** `.muted-tag` öğelerindeki linkler sırasıyla `a-<benzersiz>` ve `b-<benzersiz>` olur
- **AND** `a-<benzersiz>` linkine tıklayınca adres `/tag/a-<benzersiz>` olur

#### Scenario: AC-tag-muting-021 Ayarlardan geri açma
- **GIVEN** oturumlu kullanıcı, başka bir yazarın az önce yayımladığı `A` makalesindeki `t` etiketini susturmuş ve `/settings` sayfasındadır
- **WHEN** `Susturmayı kaldır: <t>` butonuna basar
- **THEN** sayfa yenilenmeden `Susturduğunuz etiket yok` metni görünür
- **AND** ardından açılan `/` sayfasında `A` makalesinin kartı görünür

#### Scenario: AC-tag-muting-022 Hiç susturulan etiket yok
- **GIVEN** oturumlu yeni kullanıcı hiçbir etiketi susturmamıştır
- **WHEN** `/settings` adresini açar
- **THEN** `Susturduğunuz etiket yok` metni görünür
- **AND** sayfada `.muted-tag` öğesi bulunmaz

#### Scenario: AC-tag-muting-023 Liste alınamaz
- **GIVEN** oturumlu kullanıcı için `GET /api/tags/muted` isteği 500 döner
- **WHEN** `/settings` adresini açar
- **THEN** `Susturulan etiketler` bölümünde `İstek tamamlanamadı` metni görünür
- **AND** sayfada `Susturduğunuz etiket yok` metni bulunmaz

#### Scenario: AC-tag-muting-024 Geri açma başarısız olur
- **GIVEN** oturumlu kullanıcı `t` etiketini susturmuş, `/settings` sayfasındadır ve susturmayı kaldırma isteği 500 döner
- **WHEN** `Susturmayı kaldır: <t>` butonuna basar
- **THEN** `Susturulan etiketler` bölümünde `İstek tamamlanamadı` metni görünür
- **AND** `Susturmayı kaldır: <t>` butonu görünür

#### Scenario: AC-tag-muting-025 Telefonda uzun etiket
- **GIVEN** ekran 360x740 px'tir ve oturumlu kullanıcı 100 karakterlik boşluksuz bir etiketi susturmuştur
- **WHEN** `/settings` ve etiketin `/tag/:tag` sayfasını sırayla açar
- **THEN** iki sayfada da `Susturmayı kaldır: {etiket}` butonu görünür
- **AND** iki sayfa da yatay kaydırılamaz
