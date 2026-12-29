# profile-years Specification

## Purpose

Bir yazarın yayımlanmış yazılarının profil sayfasında yıllara göre sayılmasını ve seçilen yıla göre listelenmesini tanımlar.

## Requirements

### Requirement: Yazarın yazı yılları
Sistem, `GET /api/profiles/:username/article-years` isteğine oturum istemeden `years` alanında yazarın yayımlanmış ve silinmemiş yazısı olan her yıl için `year` ve `count` değerlerini en yeni yıl önce döndürmeli, olmayan kullanıcıda 404 döndürmelidir (SHALL). Yıl, `createdAt` değerinin Türkiye saatindeki (UTC+3) yılıdır (MUST).

#### Scenario: AC-profile-years-001 Yıl ve yazı sayısı
- **GIVEN** yeni bir yazarın `createdAt` yılı `<y>` olan iki yayımlanmış yazısı vardır
- **WHEN** istemci `GET /api/profiles/<yazar>/article-years` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 200 döner
- **AND** `years` alanı `[{"year": <y>, "count": 2}]` olur

#### Scenario: AC-profile-years-002 Taslak, zamanlanmış ve silinen yazı sayılmaz
- **GIVEN** bir yazarın birer yayımlanmış, taslak, ileri tarihe zamanlanmış ve silinmiş yazısı vardır
- **WHEN** istemci yazarın token'ı ile `GET /api/profiles/<yazar>/article-years` çağırır
- **THEN** `years` alanı tek öğe taşır
- **AND** o öğenin `count` alanı `1` olur

#### Scenario: AC-profile-years-003 Yayımlanmış yazısı olmayan yazar
- **GIVEN** hiç yayımlanmış yazısı olmayan bir kullanıcı vardır
- **WHEN** istemci `GET /api/profiles/<username>/article-years` çağırır
- **THEN** HTTP status 200 döner
- **AND** `years` alanı boş listedir

#### Scenario: AC-profile-years-004 Olmayan kullanıcı
- **GIVEN** `nobody-<benzersiz>` username'li bir kullanıcı yoktur
- **WHEN** istemci `GET /api/profiles/nobody-<benzersiz>/article-years` çağırır
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"profile": ["not found"]}}` olur

### Requirement: Makale listesinde yıl süzgeci
Sistem, `GET /api/articles` isteğinde `author` ile birlikte `year` verilirse yalnızca o yazarın Türkiye saatine göre o yılda yayımlanmış yazılarını döndürmeli ve `articlesCount` alanında yalnızca onları saymalıdır (SHALL). `1900` ile `2999` arasında dört rakam olmayan `year` değeri ve `author` olmadan verilen `year` yok sayılmalıdır (MUST).

#### Scenario: AC-profile-years-005 Yıla göre süzme
- **GIVEN** yeni bir yazarın `createdAt` yılı `<y>` olan iki yayımlanmış yazısı vardır
- **WHEN** istemci `GET /api/articles?author=<yazar>` isteğini sırayla `year=<y>` ve `year=<y-1>` ile gönderir
- **THEN** `year=<y>` cevabında `articlesCount` alanı `2` olur
- **AND** `year=<y-1>` cevabında `articles` alanı boş listedir
- **AND** `year=<y-1>` cevabında `articlesCount` alanı `0` olur

#### Scenario: AC-profile-years-006 Geçersiz yıl değeri yok sayılır
- **GIVEN** bir yazarın bir yayımlanmış yazısı vardır
- **WHEN** istemci `GET /api/articles?author=<yazar>` isteğini sırayla `year=abc`, boş `year=`, `year=26` ve `year=9999` ile gönderir
- **THEN** her cevapta HTTP status 200 döner
- **AND** her cevapta `articlesCount` alanı `1` olur

#### Scenario: AC-profile-years-007 Yazar verilmeden yıl yok sayılır
- **GIVEN** benzersiz `<t>` etiketli bir yayımlanmış yazı vardır
- **WHEN** istemci `GET /api/articles?tag=<t>&year=1999` çağırır
- **THEN** `articlesCount` alanı `1` olur

### Requirement: Profil sayfasında yıl seçimi
Web uygulaması, yayımlanmış yazısı olan yazarın profilindeki `Makaleler` sekmesinde `.year-filter` içinde `Tümü` linkini ve her yıl için `<yıl> (<sayı>)` linkini göstermeli, seçili linke `active` class'ını vermelidir (SHALL). Yazı yoksa, yıllar alınamazsa ya da başka sekmede `.year-filter` gösterilmemelidir (MUST NOT).

#### Scenario: AC-profile-years-008 Yıllar ve sayılar görünür
- **GIVEN** yeni bir yazarın `<y>` yılında iki yayımlanmış yazısı vardır
- **WHEN** oturumsuz ziyaretçi `/profile/<yazar>` adresini açar
- **THEN** `.year-filter` içinde `<y> (2)` linki görünür
- **AND** `.year-filter` içinde `Tümü` linki `active` class'ını taşır

#### Scenario: AC-profile-years-009 Yazısı olmayan yazarda yıl seçimi yoktur
- **GIVEN** hiç yayımlanmış yazısı olmayan bir kullanıcı vardır
- **WHEN** ziyaretçi `/profile/<username>` adresini açar
- **THEN** `.empty-feed-message` görünür
- **AND** sayfada `.year-filter` bulunmaz

#### Scenario: AC-profile-years-010 Yıllar alınamaz
- **GIVEN** yazarın bir yazısı vardır ve `GET /api/profiles/:username/article-years` isteği 500 döner
- **WHEN** ziyaretçi `/profile/<yazar>` adresini açar
- **THEN** yazının `.article-preview` kartı görünür
- **AND** sayfada `.year-filter` bulunmaz

#### Scenario: AC-profile-years-011 Favoriler sekmesinde yıl seçimi yoktur
- **GIVEN** yazarın bir yayımlanmış yazısı vardır ve ziyaretçi `/profile/<yazar>` sayfasında `.year-filter` öğesini görmektedir
- **WHEN** `Favori Makaleler` sekmesine tıklar
- **THEN** sayfada `.year-filter` bulunmaz

#### Scenario: AC-profile-years-012 Telefonda çok sayıda yıl
- **GIVEN** `article-years` cevabı on ayrı yıl döndürür
- **WHEN** ziyaretçi 360 px genişlikteki ekranda `/profile/<yazar>` adresini açar
- **THEN** `.year-filter` içinde on yılın linki görünür
- **AND** sayfa yatay olarak kaymaz

### Requirement: Seçilen yılın adreste kalması
Web uygulaması, seçilen yılı adreste `year` parametresinde tutmalı, adres açıldığında ya da yenilendiğinde yalnızca o yılın yazılarını göstermeli, yıl değişince ilk sayfaya dönmeli ve sayfa değişince yılı korumalıdır (SHALL). `Tümü` parametreyi silmeli, geçersiz `year` değeri `Tümü` sayılmalıdır (MUST).

#### Scenario: AC-profile-years-013 Yıla tıklamak
- **GIVEN** yazarın `<y>` yılında bir yazısı vardır ve ziyaretçi `/profile/<yazar>` sayfasındadır
- **WHEN** `.year-filter` içinde `<y> (1)` linkine tıklar
- **THEN** adres `/profile/<yazar>?year=<y>` olur
- **AND** `<y> (1)` linki `active` class'ını taşır
- **AND** yazının `.article-preview` kartı görünür

#### Scenario: AC-profile-years-014 Adresteki yıl yenilemede korunur
- **GIVEN** yazarın yalnızca `<y>` yılında bir yazısı vardır
- **WHEN** ziyaretçi `/profile/<yazar>?year=<y-1>` adresini açar ve sayfayı yeniler
- **THEN** adres `/profile/<yazar>?year=<y-1>` olarak kalır
- **AND** `Henüz makale yok.` metni görünür
- **AND** `.year-filter` içinde `<y> (1)` linki görünür

#### Scenario: AC-profile-years-015 Tümü'ne dönmek
- **GIVEN** yazarın `<y>` yılında bir yazısı vardır ve ziyaretçi `/profile/<yazar>?year=<y-1>` sayfasındadır
- **WHEN** `.year-filter` içinde `Tümü` linkine tıklar
- **THEN** adres `/profile/<yazar>` olur
- **AND** yazının `.article-preview` kartı görünür

#### Scenario: AC-profile-years-016 Yıl içinde sayfa değiştirmek
- **GIVEN** yazarın `<y>` yılında 21 yazısı vardır ve ziyaretçi `/profile/<yazar>?year=<y>` sayfasındadır
- **WHEN** `.pagination` içinde `2` düğmesine tıklar
- **THEN** adres `/profile/<yazar>?year=<y>&page=2` olur
- **AND** sayfada yalnızca en eski yazının kartı görünür

#### Scenario: AC-profile-years-017 Yıl seçince ilk sayfaya dönülür
- **GIVEN** yazarın `<y>` yılında 21 yazısı vardır ve ziyaretçi `/profile/<yazar>?page=2` sayfasındadır
- **WHEN** `.year-filter` içinde `<y> (21)` linkine tıklar
- **THEN** adres `/profile/<yazar>?year=<y>` olur
- **AND** sayfada 20 `.article-preview` kartı görünür

#### Scenario: AC-profile-years-018 Adresteki geçersiz yıl
- **GIVEN** yazarın bir yayımlanmış yazısı vardır
- **WHEN** ziyaretçi `/profile/<yazar>?year=abc` adresini açar
- **THEN** yazının `.article-preview` kartı görünür
- **AND** `.year-filter` içinde `Tümü` linki `active` class'ını taşır
