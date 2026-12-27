# article-pinning Specification

## Purpose

Yazarın yayımlanmış bir makalesini API ve web uygulaması üzerinden profilinin en üstüne sabitlemesini ve bu sabitlemeyi kaldırmasını tanımlar.

## Requirements

### Requirement: Makale sabitleme ve kaldırma
Sistem, yazarın `POST /api/articles/:slug/pin` isteğiyle makaleyi sabitlemeli, `DELETE` isteğiyle sabitlemeyi kaldırmalı ve 200 ile `pinned` alanlı güncel makaleyi döndürmelidir (SHALL). Yazarın en fazla bir sabit makalesi olmalı, yenisi eskisinin yerini almalıdır (MUST). İstekler tekrarlandığında aynı sonucu vermelidir (MUST).

#### Scenario: AC-article-pinning-001 Makaleyi sabitleme
- **GIVEN** yazarın sabitlenmemiş, yayımlanmış bir makalesi vardır
- **WHEN** yazar `POST /api/articles/<slug>/pin` çağırır
- **THEN** HTTP status 200 döner
- **AND** `article.pinned` alanı `true` olur
- **AND** `article.updatedAt` alanı sabitlemeden önceki değerdir
- **AND** `Authorization` header'ı olmadan `GET /api/articles/<slug>` cevabında `article.pinned` alanı `true` olur

#### Scenario: AC-article-pinning-002 Yeni sabitleme eskisinin yerini alır
- **GIVEN** yazarın `A` makalesi sabittir ve bir `B` makalesi daha vardır
- **WHEN** yazar `POST /api/articles/<B>/pin` çağırır
- **THEN** `GET /api/articles/<B>` cevabında `article.pinned` alanı `true` olur
- **AND** `GET /api/articles/<A>` cevabında `article.pinned` alanı `false` olur

#### Scenario: AC-article-pinning-003 Sabitlemeyi kaldırma
- **GIVEN** yazarın bir makalesi sabittir
- **WHEN** yazar `DELETE /api/articles/<slug>/pin` çağırır
- **THEN** HTTP status 200 döner
- **AND** `article.pinned` alanı `false` olur
- **AND** `GET /api/articles/<slug>` cevabında `article.pinned` alanı `false` olur

#### Scenario: AC-article-pinning-004 Sabit makaleyi yeniden sabitleme
- **GIVEN** yazarın bir makalesi sabittir
- **WHEN** yazar `POST /api/articles/<slug>/pin` isteğini yeniden gönderir
- **THEN** HTTP status 200 döner
- **AND** `article.pinned` alanı `true` olur

#### Scenario: AC-article-pinning-005 Sabit olmayan makalede kaldırma isteği
- **GIVEN** yazarın `A` makalesi sabittir, `B` makalesi sabit değildir
- **WHEN** yazar `DELETE /api/articles/<B>/pin` çağırır
- **THEN** HTTP status 200 döner
- **AND** `article.pinned` alanı `false` olur
- **AND** `GET /api/articles/<A>` cevabında `article.pinned` alanı `true` olur

### Requirement: Sabitleme isteği kontrolleri
Sistem, sabitleme ve kaldırma isteklerinde token yoksa 401, yayımlanmış makale bulunamazsa 404, istek yapan makalenin yazarı değilse 403 döndürmelidir (SHALL). Reddedilen istek sabitlemeyi değiştirmemelidir (MUST NOT).

#### Scenario: AC-article-pinning-006 Başkasının makalesini sabitleme
- **GIVEN** bir yazarın yayımlanmış, sabitlenmemiş makalesi vardır
- **WHEN** başka bir kullanıcı `POST /api/articles/<slug>/pin` çağırır
- **THEN** HTTP status 403 döner
- **AND** gövde `{"errors": {"article": ["forbidden"]}}` olur
- **AND** `GET /api/articles/<slug>` cevabında `article.pinned` alanı `false` olur

#### Scenario: AC-article-pinning-007 Başkasının sabitlemesini kaldırma
- **GIVEN** bir yazarın makalesi sabittir
- **WHEN** başka bir kullanıcı `DELETE /api/articles/<slug>/pin` çağırır
- **THEN** HTTP status 403 döner
- **AND** `GET /api/articles/<slug>` cevabında `article.pinned` alanı `true` olur

#### Scenario: AC-article-pinning-008 Oturumsuz sabitleme
- **GIVEN** yayımlanmış bir makale vardır
- **WHEN** istemci `POST /api/articles/<slug>/pin` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is missing"]}}` olur

#### Scenario: AC-article-pinning-009 Taslağı sabitleme
- **GIVEN** yazarın bir taslağı vardır
- **WHEN** yazar `POST /api/articles/<taslak>/pin` çağırır
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"article": ["not found"]}}` olur

### Requirement: Listede sabit makaleyi öne alma
Sistem, `GET /api/articles` isteğinde `author` ile `pinnedFirst=true` birlikte gönderildiğinde, o yazarın süzgece uyan sabit makalesini listenin ilk sırasına koymalı, ötekilerin sırasını korumalıdır (SHALL). Sayfalama bu sıraya uygulanmalı ve `articlesCount` değişmemelidir (MUST). `pinnedFirst` gönderilmediğinde sıra değişmemelidir (MUST).

#### Scenario: AC-article-pinning-010 Sabit makale ilk sırada döner
- **GIVEN** yeni bir yazar sırayla `A`, `B`, `C` makalelerini yayımlamış ve `A` makalesini sabitlemiştir
- **WHEN** istemci `GET /api/articles?author=<username>&pinnedFirst=true` çağırır
- **THEN** `articles` alanındaki başlıklar sırasıyla `A`, `C`, `B` olur
- **AND** `articlesCount` alanı `3` olur
- **AND** `articles[0].pinned` alanı `true` olur

#### Scenario: AC-article-pinning-011 Sayfalama sabit sıraya uygulanır
- **GIVEN** yeni bir yazar sırayla `A`, `B`, `C` makalelerini yayımlamış ve `A` makalesini sabitlemiştir
- **WHEN** istemci `GET /api/articles?author=<username>&pinnedFirst=true&limit=2&offset=1` çağırır
- **THEN** `articles` alanındaki başlıklar sırasıyla `C`, `B` olur

#### Scenario: AC-article-pinning-012 Parametresiz listede sıra değişmez
- **GIVEN** yeni bir yazar sırayla `A`, `B`, `C` makalelerini yayımlamış ve `A` makalesini sabitlemiştir
- **WHEN** istemci `GET /api/articles?author=<username>` çağırır
- **THEN** `articles` alanındaki başlıklar sırasıyla `C`, `B`, `A` olur

#### Scenario: AC-article-pinning-013 Sabit makale silinir
- **GIVEN** yeni bir yazar sırayla `A`, `B` makalelerini yayımlamış, `A` makalesini sabitlemiş ve sonra silmiştir
- **WHEN** istemci `GET /api/articles?author=<username>&pinnedFirst=true` çağırır
- **THEN** HTTP status 200 döner
- **AND** `articles` alanında yalnızca `B` makalesi döner

### Requirement: Makale sayfasında sabitleme düğmesi
Web uygulaması, yayımlanmış makalenin sayfasında yalnızca yazarına, `Diğer işlemler` menüsünde, sabit değilse `Makaleyi Sabitle`, sabitse `Sabitlemeyi Kaldır` düğmesini göstermeli ve basıldığında sayfayı yenilemeden durumu değiştirmelidir (SHALL). İstek başarısız olursa düğme değişmemeli ve hata metni görünmelidir (MUST).

#### Scenario: AC-article-pinning-014 Yazar makaleyi sayfadan sabitler
- **GIVEN** yazar sabit olmayan makalesinin sayfasındadır
- **WHEN** `Diğer işlemler` menüsünü açıp `Makaleyi Sabitle` düğmesine basar
- **THEN** menü yeniden açıldığında `Sabitlemeyi Kaldır` düğmesi görünür
- **AND** sayfa yenilendikten sonra menüde `Sabitlemeyi Kaldır` düğmesi görünür

#### Scenario: AC-article-pinning-015 Yazar sabitlemeyi sayfadan kaldırır
- **GIVEN** yazar sabit makalesinin sayfasındadır
- **WHEN** `Diğer işlemler` menüsünü açıp `Sabitlemeyi Kaldır` düğmesine basar
- **THEN** menü yeniden açıldığında `Makaleyi Sabitle` düğmesi görünür
- **AND** `GET /api/articles/<slug>` cevabında `article.pinned` alanı `false` olur

#### Scenario: AC-article-pinning-016 Yazar olmayan düğme görmez
- **GIVEN** oturumlu kullanıcı başka bir yazarın sabit makalesinin sayfasındadır
- **WHEN** sayfa yüklenir
- **THEN** sayfada `Makaleyi Sabitle` düğmesi bulunmaz
- **AND** sayfada `Sabitlemeyi Kaldır` düğmesi bulunmaz

#### Scenario: AC-article-pinning-017 Sabitleme isteği başarısız olur
- **GIVEN** yazar sabit olmayan makalesinin sayfasındadır ve sabitleme isteği 500 döner
- **WHEN** `Diğer işlemler` menüsünü açıp `Makaleyi Sabitle` düğmesine basar
- **THEN** sayfada `İstek tamamlanamadı` metni görünür
- **AND** menü yeniden açıldığında `Makaleyi Sabitle` düğmesi görünür

### Requirement: Profilde sabit makale
Web uygulaması, profil sayfasının `Makaleler` sekmesinde yazarın sabit makalesini ilk sayfanın ilk kartı olarak `Sabitlendi` etiketiyle göstermelidir (SHALL). Öteki listelerde `Sabitlendi` etiketi gösterilmemelidir (MUST NOT).

#### Scenario: AC-article-pinning-018 Ziyaretçi sabit makaleyi en üstte görür
- **GIVEN** yazar sırayla `A`, `B` makalelerini yayımlamış ve `A` makalesini sabitlemiştir
- **WHEN** oturumsuz ziyaretçi `/profile/<yazar>` adresini açar
- **THEN** ilk `.article-preview` kartı `A` makalesidir
- **AND** bu kartta `Sabitlendi` metni görünür
- **AND** `B` makalesinin kartında `Sabitlendi` metni bulunmaz

#### Scenario: AC-article-pinning-019 Etiket sayfasında sabit işareti yok
- **GIVEN** yazar yeni `t` etiketli `A` ve `B` makalelerini sırayla yayımlamış ve `A` makalesini sabitlemiştir
- **WHEN** ziyaretçi `/tag/<t>` adresini açar
- **THEN** ilk `.article-preview` kartı `B` makalesidir
- **AND** sayfada `Sabitlendi` metni bulunmaz
