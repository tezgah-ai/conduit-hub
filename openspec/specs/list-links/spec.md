# list-links Specification

## Purpose

Kullanıcının okuma listelerinden birini iptal edilebilir bir linkle, giriş yapmamış kişilere de salt okunur olarak göstermesini tanımlar.

## Requirements

### Requirement: Liste paylaşım linki oluşturma
Sistem, sahibin `POST /api/user/lists/:id/share-link` isteğine 200 ve tahmin edilemez token taşıyan `{"shareLink": {"token": ...}}` döndürmelidir (SHALL). Link varsa aynı token dönmelidir (MUST). Aynı adreste `GET` linki, link yoksa `{"shareLink": null}` döndürmelidir (MUST).

#### Scenario: AC-list-links-001 Link oluşturma
- **GIVEN** kullanıcının paylaşılmamış bir okuma listesi vardır
- **WHEN** sahibi `POST /api/user/lists/<id>/share-link` gönderir
- **THEN** HTTP status 200 döner
- **AND** `shareLink.token` en az 22 karakterlik, yalnızca harf, rakam, `-` ve `_` içeren bir metindir

#### Scenario: AC-list-links-002 İkinci istek aynı linki döndürür
- **GIVEN** sahibi listesi için link oluşturmuştur
- **WHEN** aynı adrese yeniden `POST`, ardından `GET` gönderir
- **THEN** iki cevapta da `shareLink.token` ilk token ile aynıdır

#### Scenario: AC-list-links-003 Paylaşılmamış liste
- **GIVEN** kullanıcının paylaşılmamış bir okuma listesi vardır
- **WHEN** sahibi `GET /api/user/lists/<id>/share-link` gönderir
- **THEN** HTTP status 200 döner
- **AND** gövde `{"shareLink": null}` olur

### Requirement: Liste paylaşımını yalnızca sahibi yönetir
Sistem, `/api/user/lists/:id/share-link` isteklerinde token yoksa ya da geçersizse 401, liste başkasınınsa ya da yoksa 404 `{"errors": {"list": ["not found"]}}` döndürmeli, linki değiştirmemelidir (SHALL).

#### Scenario: AC-list-links-004 Oturumsuz yönetim isteği
- **GIVEN** bir kullanıcının paylaşılan bir listesi vardır
- **WHEN** istemci listenin `share-link` adresine `Authorization` header'ı olmadan `GET`, `POST` ve `DELETE` gönderir
- **THEN** üç cevapta da HTTP status 401 döner
- **AND** `GET /api/shared-lists/<token>` 200 döner

#### Scenario: AC-list-links-005 Başkasının listesi
- **GIVEN** bir kullanıcının paylaşılan bir listesi vardır ve başka bir kullanıcı token'ı bilmektedir
- **WHEN** öteki kullanıcı listenin `share-link` adresine `GET`, `POST` ve `DELETE` gönderir
- **THEN** üç cevapta da HTTP status 404 döner
- **AND** üç cevapta da gövde `{"errors": {"list": ["not found"]}}` olur
- **AND** `GET /api/shared-lists/<token>` 200 döner

### Requirement: Linkle liste okuma
Sistem, geçerli token'lı `GET /api/shared-lists/:token` isteğine, `Authorization` header'ına bakmadan 200 ile `list.name`, `list.owner` (`username`, `image`), `articles` (`body` olmadan) ve `articlesCount` döndürmelidir (SHALL). Yazılar son eklenen başta olmalıdır (MUST). Cevap `X-Robots-Tag: noindex` header'ı taşımalıdır (MUST).

#### Scenario: AC-list-links-006 Oturumsuz okuma
- **GIVEN** `Tatil` adlı bir listeye sırayla `A` ve `B` yazıları eklenmiş ve liste paylaşılmıştır
- **WHEN** istemci `GET /api/shared-lists/<token>` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 200 döner
- **AND** `list.name` alanı `Tatil` olur
- **AND** `list.owner.username` sahibin adıdır
- **AND** `articles` alanındaki başlıklar sırasıyla `B`, `A` olur
- **AND** `articlesCount` alanı `2` olur
- **AND** hiçbir makalede `body` alanı bulunmaz
- **AND** `X-Robots-Tag` header'ı `noindex` içerir

#### Scenario: AC-list-links-007 Oturum ve engel okumayı etkilemez
- **GIVEN** paylaşılan listenin sahibi ikinci bir kullanıcıyı engellemiştir
- **WHEN** istemci `GET /api/shared-lists/<token>` isteğini geçersiz bir token header'ı ile ve ikinci kullanıcının token'ı ile gönderir
- **THEN** iki cevapta da HTTP status 200 döner

#### Scenario: AC-list-links-008 Link listenin güncel hâlini gösterir
- **GIVEN** sahibi paylaşılan listenin adını değiştirmiş, bir yazı ekleyip başka bir yazıyı çıkarmıştır
- **WHEN** istemci aynı token ile `GET /api/shared-lists/<token>` çağırır
- **THEN** `list.name` yeni addır
- **AND** `articles` eklenen yazıyı içerir
- **AND** `articles` çıkarılan yazıyı içermez

#### Scenario: AC-list-links-009 Silinen yazı görünmez
- **GIVEN** paylaşılan listedeki tek yazıyı yazarı silmiştir
- **WHEN** istemci `GET /api/shared-lists/<token>` çağırır
- **THEN** `articles` boş dizi olur
- **AND** `articlesCount` alanı `0` olur
- **AND** yazar yazıyı geri getirdikten sonra aynı isteğin `articles` alanında yazı bulunur

#### Scenario: AC-list-links-010 Sayfalama
- **GIVEN** paylaşılan listede 21 yazı vardır
- **WHEN** istemci `GET /api/shared-lists/<token>` ve `GET /api/shared-lists/<token>?limit=20&offset=20` çağırır
- **THEN** ilk cevapta 20 yazı döner
- **AND** ikinci cevapta 1 yazı döner
- **AND** iki cevapta da `articlesCount` alanı `21` olur

#### Scenario: AC-list-links-011 Geçersiz limit ve offset
- **GIVEN** paylaşılan bir liste vardır
- **WHEN** istemci `GET /api/shared-lists/<token>?limit=-1&offset=abc` çağırır
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"limit": ["is invalid"], "offset": ["is invalid"]}}` olur

### Requirement: Paylaşım linki salt okunurdur
Sistem, paylaşım token'ı ile listeyi değiştirmeye izin vermemelidir (MUST NOT). `/api/shared-lists/:token` adresine gönderilen `POST`, `PUT` ve `DELETE` isteklerine 405 döndürmelidir (SHALL).

#### Scenario: AC-list-links-012 Linkle değiştirme denemesi
- **GIVEN** `Tatil` adlı bir liste paylaşılmıştır
- **WHEN** istemci `/api/shared-lists/<token>` adresine `POST`, `PUT` ve `DELETE` gönderir
- **THEN** üç cevapta da HTTP status 405 döner
- **AND** ardından yapılan `GET` aynı ad ve yazıları döndürür

### Requirement: Liste paylaşımını kapatma
Sistem, sahibin `DELETE /api/user/lists/:id/share-link` isteğine, link olsa da olmasa da 204 döndürmelidir (SHALL). İptal edilen ya da tanınmayan token 404 ve `{"errors": {"shareLink": ["not found"]}}` almalıdır (MUST). Sonradan oluşturulan link yeni bir token taşımalıdır (MUST).

#### Scenario: AC-list-links-013 Paylaşımı kapatma
- **GIVEN** bir liste paylaşılmıştır
- **WHEN** sahibi listenin `share-link` adresine iki kez `DELETE` gönderir
- **THEN** iki cevapta da HTTP status 204 döner
- **AND** `GET /api/shared-lists/<token>` 404 ve `{"errors": {"shareLink": ["not found"]}}` döner

#### Scenario: AC-list-links-014 Yeniden paylaşma yeni link verir
- **GIVEN** sahibi listenin paylaşımını kapatmıştır
- **WHEN** listenin `share-link` adresine yeniden `POST` gönderir
- **THEN** `shareLink.token` eski token'dan farklıdır
- **AND** eski token ile `GET /api/shared-lists/<token>` 404 döner

#### Scenario: AC-list-links-015 Tanınmayan token
- **GIVEN** API çalışıyor
- **WHEN** istemci var olmayan bir token ile ve 1000 karakterlik bir token ile `GET /api/shared-lists/<token>` çağırır
- **THEN** iki cevapta da HTTP status 404 döner

### Requirement: Silinen listenin linki
Sistem, liste ya da sahibinin hesabı silindikten sonra listenin token'ına 404 döndürmelidir (SHALL).

#### Scenario: AC-list-links-016 Liste silinir
- **GIVEN** bir liste paylaşılmıştır
- **WHEN** sahibi listeyi siler
- **THEN** `GET /api/shared-lists/<token>` 404 döner

#### Scenario: AC-list-links-017 Sahibin hesabı silinir
- **GIVEN** bir liste paylaşılmıştır
- **WHEN** sahibi hesabını siler
- **THEN** `GET /api/shared-lists/<token>` 404 döner

### Requirement: Liste sayfasında paylaşım
Web uygulaması, `/lists/:id` sayfasında sahibine `Paylaşım Linki Oluştur` butonunu; link varsa bunun yerine tam `/shared-list/<token>` adresini taşıyan salt okunur `Paylaşım linki` alanını, `Paylaşım Linkini Kopyala` ve `Paylaşım Linkini İptal Et` butonlarını göstermelidir (SHALL).

#### Scenario: AC-list-links-018 Sayfadan link oluşturma
- **GIVEN** sahibi paylaşılmamış listesinin `/lists/<id>` sayfasındadır
- **WHEN** `Paylaşım Linki Oluştur` butonuna basar ve sayfayı yeniler
- **THEN** `Paylaşım linki` alanı sitenin adresi ile `/shared-list/<token>` yolundan oluşan tam adresi gösterir
- **AND** sayfada `Paylaşım Linki Oluştur` butonu bulunmaz

#### Scenario: AC-list-links-019 Linki kopyalama
- **GIVEN** sahibi paylaşılan listesinin sayfasındadır
- **WHEN** `Paylaşım Linkini Kopyala` butonuna basar
- **THEN** panodaki metin `Paylaşım linki` alanındaki adrestir
- **AND** `Link Kopyalandı` metni görünür

#### Scenario: AC-list-links-020 Sayfadan iptal
- **GIVEN** sahibi paylaşılan listesinin sayfasındadır
- **WHEN** `Paylaşım Linkini İptal Et` butonuna basar
- **THEN** `Paylaşım Linki Oluştur` butonu görünür
- **AND** sayfada `Paylaşım linki` alanı bulunmaz
- **AND** eski `/shared-list/<token>` adresi `.not-found-page` gösterir

### Requirement: Paylaşılan liste sayfası
Web uygulaması, `/shared-list/:token` adresinde listenin adını, sahibinin adını ve sayfa başına 20 `.article-preview` kartını liste değiştirme ve favori düğmesi olmadan göstermeli, sayfaya `noindex` robots etiketi koymalıdır (SHALL). Boş listede `Bu listede yazı yok.`, tanınmayan token'da `Sayfa bulunamadı` görünmelidir (MUST).

#### Scenario: AC-list-links-021 Ziyaretçi listeyi görür
- **GIVEN** `Tatil` adlı, bir yazılı bir liste paylaşılmıştır
- **WHEN** oturumsuz ziyaretçi `/shared-list/<token>` adresini açar
- **THEN** `Tatil` başlığı ve sahibin adı görünür
- **AND** `.article-preview` kartı yazının başlığını gösterir
- **AND** adres `/shared-list/<token>` olarak kalır
- **AND** sayfada favori düğmesi bulunmaz
- **AND** sayfada `Adını Değiştir`, `Listeyi Sil` ve `Listeden Çıkar` düğmeleri bulunmaz
- **AND** belgede `meta[name="robots"]` etiketinin `content` değeri `noindex` içerir

#### Scenario: AC-list-links-022 Karttan yazıya geçiş
- **GIVEN** ziyaretçi paylaşılan liste sayfasındadır
- **WHEN** bir kartın başlığına tıklar
- **THEN** adres `/article/<slug>` olur

#### Scenario: AC-list-links-023 İkinci sayfa
- **GIVEN** 21 yazılı bir liste paylaşılmıştır ve ziyaretçi link adresindedir
- **WHEN** `.pagination` içinde `2` düğmesine tıklar
- **THEN** adres `/shared-list/<token>?page=2` olur
- **AND** sayfada tek `.article-preview` kartı görünür

#### Scenario: AC-list-links-024 Boş liste
- **GIVEN** yazısı olmayan bir liste paylaşılmıştır
- **WHEN** ziyaretçi link adresini açar
- **THEN** `.empty-feed-message` metni `Bu listede yazı yok.` olur

#### Scenario: AC-list-links-025 Kapalı ya da tanınmayan link
- **GIVEN** web uygulaması çalışıyor
- **WHEN** ziyaretçi var olmayan bir token ile `/shared-list/<token>` adresini açar
- **THEN** `.not-found-page` içinde `Sayfa bulunamadı` metni görünür

#### Scenario: AC-list-links-026 Telefonda paylaşılan liste
- **GIVEN** başlığında 100 karakterlik boşluksuz metin olan bir yazı içeren liste paylaşılmıştır
- **WHEN** ziyaretçi link adresini 360 piksel genişliğinde açar
- **THEN** sayfa yatay olarak kaymaz
