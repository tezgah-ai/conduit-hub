# read-later Specification

## Purpose

Giriş yapmış kullanıcının makaleleri sonra okumak için kendine özel bir okuma listesine kaydetmesini, listeden çıkarmasını ve listeyi görmesini tanımlar.

## Requirements

### Requirement: Okuma listesine ekleme ve çıkarma
Sistem, geçerli token taşıyan `POST /api/articles/:slug/read-later` isteğiyle makaleyi okuma listesine eklemeli, `DELETE` isteğiyle çıkarmalı ve ikisinde de 200 ile güncel Article döndürmelidir (SHALL). Tekrarlanan istekler aynı sonucu vermelidir (MUST). Favori sayısı ve `updatedAt` değişmemeli, yazara bildirim gitmemelidir (MUST NOT).

#### Scenario: AC-read-later-001 Makaleyi okuma listesine ekleme
- **GIVEN** bir kullanıcı giriş yapmıştır ve başka bir yazarın kaydetmediği bir makalesi vardır
- **WHEN** istemci `POST /api/articles/<slug>/read-later` çağırır
- **THEN** HTTP status 200 döner
- **AND** `article.readLater` alanı `true` olur
- **AND** `article.favorited` alanı `false` olur
- **AND** `article.favoritesCount` alanı `0` olur
- **AND** `article.updatedAt` alanı önceki değeridir
- **AND** kullanıcının token'ı ile `GET /api/articles/<slug>` cevabında `article.readLater` alanı `true` olur

#### Scenario: AC-read-later-002 Aynı makaleyi iki kez ekleme
- **GIVEN** kullanıcı bir makaleyi okuma listesine eklemiştir
- **WHEN** istemci `POST /api/articles/<slug>/read-later` isteğini yeniden gönderir
- **THEN** HTTP status 200 döner
- **AND** `article.readLater` alanı `true` olur
- **AND** `GET /api/user/read-later` cevabında `articlesCount` alanı `1` olur

#### Scenario: AC-read-later-003 Listeden çıkarma
- **GIVEN** kullanıcı bir makaleyi okuma listesine eklemiştir
- **WHEN** istemci `DELETE /api/articles/<slug>/read-later` çağırır
- **THEN** HTTP status 200 döner
- **AND** `article.readLater` alanı `false` olur
- **AND** `GET /api/user/read-later` cevabında `articlesCount` alanı `0` olur

#### Scenario: AC-read-later-004 Listede olmayan makaleyi çıkarma
- **GIVEN** kullanıcının okuma listesinde olmayan bir makale vardır
- **WHEN** istemci `DELETE /api/articles/<slug>/read-later` çağırır
- **THEN** HTTP status 200 döner
- **AND** `article.readLater` alanı `false` olur

#### Scenario: AC-read-later-005 Yazara bildirim gitmez
- **GIVEN** yeni bir yazarın hiç bildirimi olmayan bir makalesi vardır
- **WHEN** başka bir kullanıcı makaleyi okuma listesine ekler
- **THEN** yazarın `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur

### Requirement: Okuma listesi isteği kontrolleri
Sistem, `POST` ve `DELETE /api/articles/:slug/read-later` isteklerinde token yoksa ya da geçersizse 401, makale yoksa ya da taslaksa 404 döndürmelidir (SHALL). Kimlik kontrolü makale kontrolünden önce yapılmalıdır (MUST).

#### Scenario: AC-read-later-006 Token'sız istek
- **GIVEN** `no-such-article` slug'lı bir makale yoktur
- **WHEN** istemci `POST` ve `DELETE /api/articles/no-such-article/read-later` isteklerini `Authorization` header'ı olmadan gönderir
- **THEN** iki cevapta da HTTP status 401 döner
- **AND** iki cevapta da gövde `{"errors": {"token": ["is missing"]}}` olur

#### Scenario: AC-read-later-007 Geçersiz token
- **GIVEN** bir makale vardır
- **WHEN** istemci `POST /api/articles/<slug>/read-later` isteğini `Authorization: Token abc.def.ghi` header'ı ile gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is invalid"]}}` olur

#### Scenario: AC-read-later-008 Olmayan makale ve taslak
- **GIVEN** kullanıcının kendi taslağı vardır ve `no-such-article` slug'lı bir makale yoktur
- **WHEN** kullanıcı bu iki slug için `POST /api/articles/<slug>/read-later` çağırır
- **THEN** iki cevapta da HTTP status 404 döner
- **AND** iki cevapta da gövde `{"errors": {"article": ["not found"]}}` olur

### Requirement: Okuma listesi kişiye özeldir
Sistem, Article döndüren bütün cevaplarda `readLater` alanını döndürmelidir (SHALL). `readLater`, yalnızca geçerli token'ın sahibi makaleyi okuma listesine eklemişse `true` olmalıdır (MUST). Kimse başka bir kullanıcının okuma listesini görememelidir (MUST NOT).

#### Scenario: AC-read-later-009 Başkası kaydı göremez
- **GIVEN** yalnızca birinci kullanıcı bir makaleyi okuma listesine eklemiştir
- **WHEN** istemci `GET /api/articles/<slug>` isteğini ikinci kullanıcının token'ı ile ve token'sız gönderir
- **THEN** iki cevapta da HTTP status 200 döner
- **AND** iki cevapta da `article.readLater` alanı `false` olur

#### Scenario: AC-read-later-010 Her kullanıcı kendi listesini alır
- **GIVEN** birinci kullanıcı bir makaleyi kaydetmiştir ve yeni ikinci kullanıcı hiçbir şey kaydetmemiştir
- **WHEN** ikinci kullanıcı `GET /api/user/read-later` çağırır
- **THEN** HTTP status 200 döner
- **AND** gövde `{"articles": [], "articlesCount": 0}` olur

#### Scenario: AC-read-later-011 Token'sız listeleme
- **GIVEN** API çalışıyor
- **WHEN** istemci `GET /api/user/read-later` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is missing"]}}` olur

### Requirement: Okuma listesini listeleme
Sistem, `GET /api/user/read-later` isteğinde kullanıcının kaydettiği makaleleri en son kaydedilen başta olacak şekilde, `body` olmadan `articles` ve `articlesCount` alanlarıyla döndürmelidir (SHALL). `limit` ve `offset` kuralları `GET /api/articles` ile aynı olmalıdır (MUST).

#### Scenario: AC-read-later-012 Kaydetme sırasına göre liste
- **GIVEN** `A`, `B`, `C` makaleleri sırayla yayımlanmış ve kullanıcı sırayla `B`, `C`, `A` makalelerini kaydetmiştir
- **WHEN** kullanıcı `GET /api/user/read-later` çağırır
- **THEN** HTTP status 200 döner
- **AND** `articles` alanındaki başlıklar sırasıyla `A`, `C`, `B` olur
- **AND** `articlesCount` alanı `3` olur
- **AND** her makalede `readLater` alanı `true` olur
- **AND** hiçbir makalede `body` alanı bulunmaz

#### Scenario: AC-read-later-013 Liste sayfalanır
- **GIVEN** kullanıcı sırayla `A`, `B`, `C` makalelerini kaydetmiştir
- **WHEN** kullanıcı `GET /api/user/read-later?limit=1&offset=1` çağırır
- **THEN** `articles` alanındaki tek makalenin başlığı `B` olur
- **AND** `articlesCount` alanı `3` olur

#### Scenario: AC-read-later-014 Geçersiz limit ve offset
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** kullanıcı `GET /api/user/read-later?limit=-1&offset=abc` çağırır
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"limit": ["is invalid"], "offset": ["is invalid"]}}` olur

#### Scenario: AC-read-later-015 Silinen makale listeden düşer
- **GIVEN** kullanıcı başka bir yazarın makalesini kaydetmiştir
- **WHEN** yazar makaleyi siler ve kullanıcı `GET /api/user/read-later` çağırır
- **THEN** HTTP status 200 döner
- **AND** gövde `{"articles": [], "articlesCount": 0}` olur

### Requirement: Makale sayfasında okuma listesi düğmesi
Web uygulaması, `/article/:slug` sayfasında yazar olmayanlara `Sonra Oku` ya da `Okuma Listesinden Çıkar` düğmesini sunmalı ve basıldığında sayfayı yenilemeden metni değiştirmelidir (SHALL). Ziyaretçi basınca `/login` açılmalıdır (MUST). İstek başarısızsa metin değişmemeli ve `İstek tamamlanamadı` görünmelidir (MUST). Yazara düğme gösterilmemelidir (MUST NOT).

#### Scenario: AC-read-later-016 Makale sayfasından kaydetme
- **GIVEN** oturumlu kullanıcı kaydetmediği bir makalenin sayfasındadır
- **WHEN** `Sonra Oku` düğmesine basar
- **THEN** `Okuma Listesinden Çıkar` düğmesi görünür
- **AND** sayfa yenilendikten sonra `Okuma Listesinden Çıkar` düğmesi görünür

#### Scenario: AC-read-later-017 Makale sayfasından çıkarma
- **GIVEN** oturumlu kullanıcı kaydettiği bir makalenin sayfasındadır
- **WHEN** `Okuma Listesinden Çıkar` düğmesine basar
- **THEN** `Sonra Oku` düğmesi görünür
- **AND** kullanıcının `GET /api/user/read-later` cevabında `articlesCount` alanı `0` olur

#### Scenario: AC-read-later-018 Oturumsuz ziyaretçi düğmeye basar
- **GIVEN** oturumsuz ziyaretçi bir makale sayfasındadır
- **WHEN** `Sonra Oku` düğmesine basar
- **THEN** adres `/login` olur

#### Scenario: AC-read-later-019 Kaydetme isteği başarısız olur
- **GIVEN** oturumlu kullanıcı kaydetmediği bir makalenin sayfasındadır ve kaydetme isteği 500 döner
- **WHEN** `Sonra Oku` düğmesine basar
- **THEN** sayfada `İstek tamamlanamadı` metni görünür
- **AND** `Sonra Oku` düğmesi görünür

#### Scenario: AC-read-later-020 Yazar kendi makalesinde düğme görmez
- **GIVEN** yazar giriş yapmıştır
- **WHEN** kendi makalesinin sayfasını açar
- **THEN** sayfada `Sonra Oku` metinli düğme bulunmaz

### Requirement: Okuma listesi sayfası
Web uygulaması, oturumlu kullanıcıya navbar'da `Okuma Listesi` linkini ve `/reading-list` sayfasında kaydettiği makaleleri en son kaydedilen üstte, sayfa başına 20 `.article-preview` kartıyla göstermelidir (SHALL). Liste boşsa `.empty-feed-message` görünmeli, oturumsuz ziyaretçi `/login` sayfasına yönlendirilmelidir (MUST).

#### Scenario: AC-read-later-021 Navbar'dan okuma listesi
- **GIVEN** oturumlu kullanıcı sırayla `A` ve `B` makalelerini kaydetmiştir
- **WHEN** navbar'daki `Okuma Listesi` linkine tıklar
- **THEN** adres `/reading-list` olur
- **AND** `.article-preview` kartlarının başlıkları sırasıyla `B`, `A` olur

#### Scenario: AC-read-later-022 Boş okuma listesi
- **GIVEN** yeni bir kullanıcı hiçbir makale kaydetmemiştir
- **WHEN** `/reading-list` adresini açar
- **THEN** `.empty-feed-message` metni `Okuma listeniz boş.` olur

#### Scenario: AC-read-later-023 Oturumsuz ziyaretçi okuma listesini açar
- **GIVEN** `localStorage`'da `jwtToken` yoktur
- **WHEN** ziyaretçi `/reading-list` adresini açar
- **THEN** adres `/login` olur
- **AND** navbar'da `Okuma Listesi` linki bulunmaz

#### Scenario: AC-read-later-024 Okuma listesinde ikinci sayfa
- **GIVEN** kullanıcı 21 makale kaydetmiştir ve `/reading-list` sayfasındadır
- **WHEN** `.pagination` içinde `2` düğmesine tıklar
- **THEN** adres `/reading-list?page=2` olur
- **AND** sayfada yalnızca ilk kaydedilen makalenin kartı görünür
