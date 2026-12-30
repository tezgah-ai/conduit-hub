# author-top-articles Specification

## Purpose

Bir yazarın en çok favorilenen yazılarının, okuyucu nereden başlayacağını bilsin diye profil sayfasında ayrı bir alanda gösterilmesini tanımlar.

## Requirements

### Requirement: Profilde en sevilen üç yazı
Web uygulaması, en az üç yayımlanmış ve silinmemiş yazısı olan yazarın profilinde, listenin üstündeki `.top-articles` alanında `En Sevilen Yazıları` başlığıyla en çok favorilenen üç yazıyı çoktan aza, eşitlikte yeniden eskiye göstermelidir (SHALL). Her öğe yazıya giden başlık linki ve `N favori` metni taşımalıdır (MUST). Üçten az yazıda alan bulunmamalıdır (MUST NOT).

#### Scenario: AC-author-top-articles-001 En çok favorilenen üç yazı sırayla görünür
- **GIVEN** yeni bir yazar sırayla `A`, `B`, `C`, `D` yazılarını yayımlamıştır; `A` iki kez, `B` bir kez favorilenmiştir
- **WHEN** oturumsuz ziyaretçi `/profile/<yazar>` adresini açar
- **THEN** `.top-articles` içinde `En Sevilen Yazıları` başlığı görünür
- **AND** `.top-articles` içindeki başlık linkleri sırasıyla `A`, `B`, `D` olur
- **AND** öğelerde sırasıyla `2 favori`, `1 favori`, `0 favori` metni görünür
- **AND** `.top-articles` alanı ilk `.article-preview` kartının üstündedir
- **AND** sayfada dört `.article-preview` kartı görünür

#### Scenario: AC-author-top-articles-002 Favorisi olmayan üç yazı
- **GIVEN** yeni bir yazar sırayla `A`, `B`, `C` yazılarını yayımlamıştır ve hiçbiri favorilenmemiştir
- **WHEN** ziyaretçi `/profile/<yazar>` adresini açar
- **THEN** `.top-articles` içindeki başlık linkleri sırasıyla `C`, `B`, `A` olur

#### Scenario: AC-author-top-articles-003 İki yazıda alan görünmez
- **GIVEN** yeni bir yazarın iki yayımlanmış yazısı vardır ve ikisi de favorilenmiştir
- **WHEN** ziyaretçi `/profile/<yazar>` adresini açar
- **THEN** sayfada iki `.article-preview` kartı görünür
- **AND** sayfada `.top-articles` bulunmaz

#### Scenario: AC-author-top-articles-004 Taslak ve silinen yazı üçe tamamlamaz
- **GIVEN** yazarın iki yayımlanmış, bir taslak ve bir silinmiş yazısı vardır
- **WHEN** yazar kendi `/profile/<yazar>` adresini açar
- **THEN** sayfada iki `.article-preview` kartı görünür
- **AND** sayfada `.top-articles` bulunmaz

#### Scenario: AC-author-top-articles-005 Silinen yazı favorisi çok olsa da listelenmez
- **GIVEN** yazar sırayla `A`, `B`, `C`, `D` yazılarını yayımlamış, `D` favorilenmiş ve sonra silinmiştir; yazarın bir de taslağı vardır
- **WHEN** yazar kendi `/profile/<yazar>` adresini açar
- **THEN** `.top-articles` içindeki başlık linkleri sırasıyla `C`, `B`, `A` olur

#### Scenario: AC-author-top-articles-006 Başlık yazıyı açar
- **GIVEN** yazarın üç yayımlanmış yazısı vardır ve ziyaretçi `/profile/<yazar>` sayfasındadır
- **WHEN** `.top-articles` içindeki bir başlık linkine tıklar
- **THEN** adres o yazının `/article/<slug>` adresi olur

### Requirement: Alanın göründüğü yer
Web uygulaması `.top-articles` alanını yalnızca profilin `Makaleler` sekmesinin, yıl seçilmemiş ilk sayfasında göstermelidir (SHALL). Liste isteği alınamazsa alan gösterilmemeli, profilin geri kalanı görünmeye devam etmelidir (MUST).

#### Scenario: AC-author-top-articles-007 Yıl seçiliyken ve favoriler sekmesinde görünmez
- **GIVEN** yazarın bu yıl yayımlanmış üç yazısı vardır ve ziyaretçi `/profile/<yazar>` sayfasında `.top-articles` alanını görmektedir
- **WHEN** `.year-filter` içinde yılın linkine basar, sonra `Favori Makaleler` sekmesine basar
- **THEN** yıl seçiliyken sayfada `.top-articles` bulunmaz
- **AND** `Favori Makaleler` sekmesinde sayfada `.top-articles` bulunmaz

#### Scenario: AC-author-top-articles-008 İkinci sayfada görünmez
- **GIVEN** yazarın 21 yayımlanmış yazısı vardır ve ziyaretçi `/profile/<yazar>` sayfasında `.top-articles` alanını görmektedir
- **WHEN** `.pagination` içinde `2` düğmesine basar
- **THEN** sayfada yalnızca en eski yazının `.article-preview` kartı görünür
- **AND** sayfada `.top-articles` bulunmaz

#### Scenario: AC-author-top-articles-009 Alan alınamaz
- **GIVEN** yazarın üç yayımlanmış yazısı vardır ve `sort=favorites` taşıyan `GET /api/articles` isteği 500 döner
- **WHEN** ziyaretçi `/profile/<yazar>` adresini açar
- **THEN** sayfada üç `.article-preview` kartı görünür
- **AND** sayfada `.top-articles` bulunmaz

### Requirement: En sevilen yazılarda uyarı ve dar ekran
Web uygulaması, `.top-articles` alanındaki içerik uyarılı yazıda `İçerik uyarısı: <uyarı>` yazan `.content-warning-label` öğesini göstermelidir (SHALL). Alan 360 px genişlikte uzun başlıkta bile sayfayı yatay kaydırmamalıdır (MUST NOT).

#### Scenario: AC-author-top-articles-010 Uyarılı yazının etiketi
- **GIVEN** yazarın üç yayımlanmış yazısından yalnızca birinde içerik uyarısı vardır
- **WHEN** ziyaretçi `/profile/<yazar>` adresini açar
- **THEN** `.top-articles` içinde o yazının öğesinde `İçerik uyarısı: <uyarı>` görünür
- **AND** `.top-articles` içinde yalnızca bir `.content-warning-label` bulunur

#### Scenario: AC-author-top-articles-011 Telefonda uzun başlık
- **GIVEN** yazarın üç yayımlanmış yazısı vardır ve birinin başlığı boşluksuz 100 karakterdir
- **WHEN** ziyaretçi 360 px genişlikteki ekranda `/profile/<yazar>` adresini açar
- **THEN** `.top-articles` içinde üç başlık linki görünür
- **AND** sayfa yatay olarak kaymaz
