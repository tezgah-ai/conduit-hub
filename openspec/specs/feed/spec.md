# feed Specification

## Purpose

Oturumlu kullanıcının takip ettiği yazarların makalelerini API ve web uygulaması üzerinden ayrı bir akış olarak en yeniden eskiye görmesini tanımlar.

## Requirements

### Requirement: Kişisel akış listesi
Sistem, geçerli token taşıyan `GET /api/articles/feed` isteğine 200 ile yalnızca token sahibinin takip ettiği yazarların makalelerini `articles` ve `articlesCount` alanlarında döndürmelidir (SHALL). Makaleler `createdAt` değerine göre en yeniden eskiye sıralanmalı, Multiple Articles biçiminde olmalı ve `body` alanı taşımamalıdır (MUST).

#### Scenario: AC-feed-001 Takip edilen yazarların makaleleri en yeniden eskiye döner
- **GIVEN** yeni bir kullanıcı yeni `x` ve `y` yazarlarını takip etmektedir; sırayla `x` `A`, `y` `B`, `x` `C` makalesini, ardından takip edilmeyen `z` yazarı `D` makalesini yayımlamıştır
- **WHEN** istemci kullanıcının token'ı ile `GET /api/articles/feed` çağırır
- **THEN** HTTP status 200 döner
- **AND** `articles` alanındaki başlıklar sırasıyla `C`, `B`, `A` olur
- **AND** `articlesCount` alanı `3` olur

#### Scenario: AC-feed-002 Akıştaki makalenin alanları
- **GIVEN** kullanıcının takip ettiği yeni bir yazarın etiketli tek bir makalesi vardır ve kullanıcı bu makaleyi favorilerine eklemiştir
- **WHEN** istemci kullanıcının token'ı ile `GET /api/articles/feed` çağırır
- **THEN** `articles[0]` nesnesinin `slug`, `title`, `description`, `tagList`, `createdAt`, `updatedAt`, `favorited`, `favoritesCount` ve `author` alanları aynı token ile `GET /api/articles/:slug` cevabındaki değerlere eşittir
- **AND** `articles[0].author.following` alanı `true` olur
- **AND** `articles[0].favorited` alanı `true` olur
- **AND** `articles[0]` nesnesinde `body` alanı bulunmaz

#### Scenario: AC-feed-003 Kullanıcının kendi makalesi akışta yer almaz
- **GIVEN** kullanıcının kendi yayımladığı bir makalesi ve takip ettiği yeni bir yazarın bir makalesi vardır
- **WHEN** istemci kullanıcının token'ı ile `GET /api/articles/feed` çağırır
- **THEN** `articles` alanında yalnızca takip edilen yazarın makalesi döner
- **AND** `articlesCount` alanı `1` olur

#### Scenario: AC-feed-004 Takibi bırakılan yazar akıştan çıkar
- **GIVEN** kullanıcı makalesi olan tek bir yazarı takip etmiş, sonra takibi bırakmıştır
- **WHEN** istemci kullanıcının token'ı ile `GET /api/articles/feed` çağırır
- **THEN** `articles` alanı `[]` olur
- **AND** `articlesCount` alanı `0` olur

#### Scenario: AC-feed-005 Kimseyi takip etmeyen kullanıcı
- **GIVEN** yeni bir kullanıcı kimseyi takip etmemektedir ve başka yazarların makaleleri vardır
- **WHEN** istemci kullanıcının token'ı ile `GET /api/articles/feed` çağırır
- **THEN** HTTP status 200 döner
- **AND** gövde `{"articles": [], "articlesCount": 0}` olur

### Requirement: Akışta sayfalama
Sistem, `GET /api/articles/feed` isteğinde `limit` (varsayılan 20) ve `offset` (varsayılan 0) parametrelerini uygulamalı, `articlesCount` alanında `limit` ve `offset`'ten bağımsız toplam akış makalesi sayısını döndürmelidir (SHALL). Negatif ya da tam sayı olmayan `limit` ve `offset` 422 döndürmelidir (MUST).

#### Scenario: AC-feed-006 Varsayılan limit ve offset
- **GIVEN** kullanıcının takip ettiği yeni bir yazarın 21 makalesi vardır
- **WHEN** istemci kullanıcının token'ı ile `GET /api/articles/feed` çağırır
- **THEN** `articles` alanında en yeni 20 makale döner
- **AND** `articlesCount` alanı `21` olur

#### Scenario: AC-feed-007 limit ve offset uygulanır
- **GIVEN** kullanıcının takip ettiği yeni bir yazarın sırayla yayımlanmış `A`, `B`, `C` makaleleri vardır
- **WHEN** istemci kullanıcının token'ı ile `GET /api/articles/feed?limit=1&offset=1` çağırır
- **THEN** `articles` alanındaki tek makalenin başlığı `B` olur
- **AND** `articlesCount` alanı `3` olur

#### Scenario: AC-feed-008 Toplamı aşan offset ve sıfır limit
- **GIVEN** kullanıcının takip ettiği yeni bir yazarın 2 makalesi vardır
- **WHEN** istemci kullanıcının token'ı ile `GET /api/articles/feed` adresine `offset=2` ya da `limit=0` ekleyerek çağırır
- **THEN** `articles` alanı `[]` olur
- **AND** `articlesCount` alanı `2` olur

#### Scenario: AC-feed-009 Geçersiz limit ve offset
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** istemci kullanıcının token'ı ile `GET /api/articles/feed?limit=-1&offset=abc` çağırır
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"limit": ["is invalid"], "offset": ["is invalid"]}}` olur

### Requirement: Akışta kimlik kontrolü
Sistem, `GET /api/articles/feed` isteğinde token yoksa ya da geçersizse 401 döndürmelidir (SHALL). Kimlik kontrolü parametre doğrulamasından önce yapılmalıdır (MUST).

#### Scenario: AC-feed-010 Oturumsuz istek
- **GIVEN** API çalışıyor
- **WHEN** istemci `GET /api/articles/feed` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is missing"]}}` olur

#### Scenario: AC-feed-011 Geçersiz token
- **GIVEN** API çalışıyor
- **WHEN** istemci `GET /api/articles/feed` isteğini `Authorization: Token abc.def.ghi` header'ı ile gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is invalid"]}}` olur

#### Scenario: AC-feed-012 Oturumsuz istekte geçersiz parametre
- **GIVEN** API çalışıyor
- **WHEN** istemci `GET /api/articles/feed?limit=abc` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 401 döner

### Requirement: Ana sayfada akış sekmeleri
Web uygulaması, ana sayfada oturumlu kullanıcıya `.feed-toggle` içinde `Your Feed` ve `Global Feed` sekmelerini göstermeli, ziyaretçiye `Your Feed` sekmesini göstermemelidir (SHALL). `/` adresinde etkin sekme `Global Feed` olmalıdır (MUST). `Your Feed` sekmesi `/?feed=following` adresini açmalıdır (MUST).

#### Scenario: AC-feed-013 Oturumlu kullanıcı iki sekmeyi görür
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** `/` adresini açar
- **THEN** `.feed-toggle` içinde `Your Feed` linki görünür
- **AND** `.feed-toggle` içinde `Global Feed` linki `active` class'ını taşır
- **AND** `Your Feed` linki `active` class'ını taşımaz

#### Scenario: AC-feed-014 Ziyaretçi Your Feed sekmesini görmez
- **GIVEN** ziyaretçi oturum açmamıştır
- **WHEN** `/` adresini açar
- **THEN** `.feed-toggle` içinde `Your Feed` linki bulunmaz

#### Scenario: AC-feed-015 Your Feed sekmesine tıklama
- **GIVEN** oturumlu kullanıcı `/` sayfasındadır; takip ettiği yeni bir yazarın bir makalesi ve takip etmediği bir yazarın bir makalesi vardır
- **WHEN** `Your Feed` linkine tıklar
- **THEN** adres `/?feed=following` olur
- **AND** `Your Feed` linki `active` class'ını taşır
- **AND** `Global Feed` linki `active` class'ını taşımaz
- **AND** sayfada yalnızca takip edilen yazarın makalesinin `.article-preview` kartı görünür

#### Scenario: AC-feed-016 Kişisel akıştan Global Feed'e dönüş
- **GIVEN** oturumlu kullanıcı `/?feed=following` sayfasındadır
- **WHEN** `Global Feed` linkine tıklar
- **THEN** adres `/` olur
- **AND** `Global Feed` linki `active` class'ını taşır

#### Scenario: AC-feed-017 Etiket sayfasında Your Feed sekmesi
- **GIVEN** oturumlu kullanıcı bir `/tag/<t>` sayfasındadır
- **WHEN** `.feed-toggle` içindeki `Your Feed` linkine tıklar
- **THEN** adres `/?feed=following` olur
- **AND** `Your Feed` linki `active` class'ını taşır

### Requirement: Kişisel akış sayfası
Web uygulaması, oturumlu kullanıcıya `/?feed=following` adresinde yalnızca takip edilen yazarların makalelerini en yeniden eskiye, sayfa başına 20 makale olacak şekilde sayfalayarak göstermelidir (SHALL). İkinci ve sonraki sayfaların adresi `/?feed=following&page=N` olmalıdır (MUST). Akış boşsa `.empty-feed-message`, akış alınamazsa `İstek tamamlanamadı` metni gösterilmelidir (MUST). Oturumsuz ziyaretçiye bu adreste `Global Feed` gösterilmelidir (MUST).

#### Scenario: AC-feed-018 Adres kişisel akışı açar
- **GIVEN** oturumlu kullanıcının takip ettiği yeni bir yazarın bir makalesi ve takip etmediği bir yazarın bir makalesi vardır
- **WHEN** `/?feed=following` adresini doğrudan açar
- **THEN** `Your Feed` linki `active` class'ını taşır
- **AND** sayfada yalnızca takip edilen yazarın makalesinin `.article-preview` kartı görünür

#### Scenario: AC-feed-019 Akışta sayfa düğmesine tıklama
- **GIVEN** oturumlu kullanıcının takip ettiği yeni bir yazarın 21 makalesi vardır ve kullanıcı `/?feed=following` sayfasındadır
- **WHEN** `.pagination` içinde `2` düğmesine tıklar
- **THEN** adres `/?feed=following&page=2` olur
- **AND** sayfada yalnızca yazarın en eski makalesinin kartı görünür
- **AND** `2` metinli `.page-item` `active` class'ını taşır

#### Scenario: AC-feed-020 İkinci sayfanın adresi doğrudan açılır
- **GIVEN** oturumlu kullanıcının takip ettiği yeni bir yazarın 21 makalesi vardır
- **WHEN** `/?feed=following&page=2` adresini açar
- **THEN** sayfada yalnızca yazarın en eski makalesinin kartı görünür
- **AND** `Your Feed` linki `active` class'ını taşır

#### Scenario: AC-feed-021 Boş akış
- **GIVEN** oturumlu kullanıcı kimseyi takip etmemektedir
- **WHEN** `/?feed=following` adresini açar
- **THEN** `.empty-feed-message` görünür
- **AND** sayfada `.article-preview` öğesi bulunmaz

#### Scenario: AC-feed-022 Akış alınamaz
- **GIVEN** oturumlu kullanıcı için `GET /api/articles/feed` isteği 500 döner
- **WHEN** `/?feed=following` adresini açar
- **THEN** sayfada `İstek tamamlanamadı` metni görünür
- **AND** sayfada `.empty-feed-message` öğesi bulunmaz

#### Scenario: AC-feed-023 Ziyaretçi kişisel akış adresini açar
- **GIVEN** ziyaretçi oturum açmamıştır ve yayımlanmış makaleler vardır
- **WHEN** `/?feed=following` adresini açar
- **THEN** `.feed-toggle` içinde `Global Feed` linki `active` class'ını taşır
- **AND** `.feed-toggle` içinde `Your Feed` linki bulunmaz
- **AND** kartlar `GET /api/articles?limit=20&offset=0` cevabındaki makaleleri gösterir
