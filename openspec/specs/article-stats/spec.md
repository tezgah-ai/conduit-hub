# article-stats Specification

## Purpose

Yazarın, yayımlanmış yazılarının okunma, beğeni ve yorum sayılarını API ve web uygulaması üzerinden tek tabloda karşılaştırmasını tanımlar.

## Requirements

### Requirement: Yazı istatistikleri listesi
Sistem, oturumlu kullanıcının `GET /api/user/article-stats` isteğine 200 ile yalnızca kendi yayımlanmış ve silinmemiş yazılarının hepsini döndürmelidir (SHALL). Cevap `articles` dizisi ve `articlesCount` alanından oluşmalı, her öğe `slug`, `title`, `readCount`, `favoritesCount` ve `commentsCount` taşımalıdır (MUST). Sayfalama yapılmamalıdır (MUST NOT).

#### Scenario: AC-article-stats-001 Yazının sayıları
- **GIVEN** yazarın tek yayımlanmış yazısını iki farklı kişi okumuş, bir kişi favorilerine eklemiş ve yazıya üç yorum yazılmıştır
- **WHEN** yazar token'ı ile `GET /api/user/article-stats` çağırır
- **THEN** HTTP status 200 döner
- **AND** `articlesCount` `1` olur
- **AND** öğenin `slug` ve `title` değerleri yazınınkilerdir
- **AND** öğenin `readCount` değeri `2` olur
- **AND** öğenin `favoritesCount` değeri `1` olur
- **AND** öğenin `commentsCount` değeri `3` olur

#### Scenario: AC-article-stats-002 Taslak, silinen ve başkasının yazısı listede yoktur
- **GIVEN** yazarın bir yayımlanmış yazısı, bir taslağı ve sildiği bir yazısı vardır; başka bir kullanıcının da yayımlanmış yazısı vardır
- **WHEN** yazar `GET /api/user/article-stats` çağırır
- **THEN** `articles` dizisinde yalnızca yazarın yayımlanmış yazısı bulunur
- **AND** `articlesCount` `1` olur

#### Scenario: AC-article-stats-003 Yayımlanmış yazısı olmayan kullanıcı
- **GIVEN** kullanıcının yayımlanmış yazısı yoktur
- **WHEN** kullanıcı `GET /api/user/article-stats` çağırır
- **THEN** HTTP status 200 döner
- **AND** gövde `{"articles": [], "articlesCount": 0}` olur

#### Scenario: AC-article-stats-004 Token'sız istek
- **GIVEN** istemcinin oturumu yoktur
- **WHEN** `Authorization` header'ı olmadan `GET /api/user/article-stats` çağırır
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is missing"]}}` olur

### Requirement: İstatistiklerin sırası
Sistem, istatistik listesini `readCount` değeri büyükten küçüğe, eşit olanlarda yeni yazı önce gelecek biçimde sıralamalıdır (SHALL).

#### Scenario: AC-article-stats-005 En çok okunan üsttedir
- **GIVEN** yazar sırayla `A`, `B` ve `C` yazılarını yayımlamıştır; `A` iki, `B` ve `C` birer kez okunmuştur
- **WHEN** yazar `GET /api/user/article-stats` çağırır
- **THEN** `articles` dizisindeki yazıların sırası `A`, `C`, `B` olur

### Requirement: Sayılan yorumlar
Sistem, `commentsCount` değerine yazının gizlenmemiş bütün yorumlarını ve cevaplarını katmalıdır (SHALL). Makale yazarının gizlediği yorum sayılmamalıdır (MUST NOT).

#### Scenario: AC-article-stats-006 Cevap sayılır, gizli yorum sayılmaz
- **GIVEN** yazarın yazısında iki yorum ve bunlardan birine yazılmış bir cevap vardır; yazar öteki yorumu gizlemiştir
- **WHEN** yazar `GET /api/user/article-stats` çağırır
- **THEN** yazının `commentsCount` değeri `2` olur

### Requirement: İstatistikler sayfası
Web uygulaması, `/stats` adresinde `İstatistikler` başlığı altında `Yazı`, `Okunma`, `Beğeni` ve `Yorum` sütunlu bir tablo göstermeli, yazıları API'nin sırasıyla ve hepsi tek sayfada listelemelidir (SHALL). Yazı başlığı yazının sayfasına giden link olmalıdır (MUST).

#### Scenario: AC-article-stats-007 Tabloda sayılar
- **GIVEN** yazarın `A` yazısı iki kez okunmuş, bir kez favorilere eklenmiş ve bir yorum almıştır; daha yeni `B` yazısı hiç ilgi görmemiştir
- **WHEN** yazar `/stats` adresini açar
- **THEN** tablonun sütun başlıkları sırayla `Yazı`, `Okunma`, `Beğeni`, `Yorum` olur
- **AND** ilk satırın hücreleri sırayla `A` yazısının başlığı, `2`, `1`, `1` olur
- **AND** ikinci satırın hücreleri sırayla `B` yazısının başlığı, `0`, `0`, `0` olur

#### Scenario: AC-article-stats-008 Başlıktan yazıya gidilir
- **GIVEN** yazar `/stats` sayfasındadır
- **WHEN** tablodaki bir yazı başlığına tıklar
- **THEN** o yazının `/article/<slug>` sayfası açılır

#### Scenario: AC-article-stats-009 Yirmiden fazla yazı tek sayfadadır
- **GIVEN** yazarın 21 yayımlanmış yazısı vardır
- **WHEN** yazar `/stats` adresini açar
- **THEN** tabloda 21 yazı satırı görünür

#### Scenario: AC-article-stats-010 Yazısı olmayan kullanıcı
- **GIVEN** kullanıcının yayımlanmış yazısı yoktur
- **WHEN** `/stats` adresini açar
- **THEN** `Henüz yayımlanmış yazın yok.` metni görünür
- **AND** sayfada tablo bulunmaz

#### Scenario: AC-article-stats-011 Oturumsuz ziyaretçi
- **GIVEN** `localStorage`'da `jwtToken` yoktur
- **WHEN** ziyaretçi `/stats` adresini açar
- **THEN** `/login` sayfasına yönlendirilir

#### Scenario: AC-article-stats-012 Telefonda tablo sayfayı taşırmaz
- **GIVEN** yazarın başlığı boşluksuz 100 karakter olan yayımlanmış bir yazısı vardır ve ekran 360x740 px'tir
- **WHEN** yazar `/stats` adresini açar
- **THEN** sayfa yatay kaydırılamaz
- **AND** `Okunma`, `Beğeni` ve `Yorum` sütun başlıkları tamamen ekranın içinde görünür

### Requirement: Profilden istatistiklere geçiş
Web uygulaması, oturumlu kullanıcıya kendi profil sayfasında `/stats` adresine giden `İstatistikler` linkini göstermelidir (SHALL). Başkasının profilinde bu link gösterilmemelidir (MUST NOT).

#### Scenario: AC-article-stats-013 Kendi profilindeki link
- **GIVEN** kullanıcı giriş yapmıştır ve kendi profil sayfasındadır
- **WHEN** `İstatistikler` linkine tıklar
- **THEN** `/stats` sayfası açılır

#### Scenario: AC-article-stats-014 Başkasının profili
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** başka bir kullanıcının profil sayfasını açar
- **THEN** sayfada `İstatistikler` linki bulunmaz

### Requirement: Seri bölümünden istatistiklere geçiş
Web uygulaması, seriye ait yayımlanmış yazının sayfasında, yazının sahibine `.article-series` bölümünde seri takip butonunun yerinde `/stats` adresine giden `İstatistikler` linkini göstermelidir (SHALL). Başkasına, oturumsuz ziyaretçiye ve serisiz yazıda bu link gösterilmemelidir (MUST NOT).

#### Scenario: AC-article-stats-015 Yazar seri bölümünden istatistiklere gider
- **GIVEN** yazar, kendi seriye ait yayımlanmış yazısının sayfasındadır
- **WHEN** `.article-series` içindeki `İstatistikler` linkine tıklar
- **THEN** `/stats` sayfası açılır

#### Scenario: AC-article-stats-016 Başkası ve oturumsuz ziyaretçi linki görmez
- **GIVEN** bir yazarın seriye ait yayımlanmış bir yazısı vardır
- **WHEN** yazının sayfasını önce oturumsuz bir ziyaretçi, sonra giriş yapmış başka bir kullanıcı açar
- **THEN** iki durumda da `.article-series` bölümü görünür
- **AND** iki durumda da sayfada `İstatistikler` linki bulunmaz

#### Scenario: AC-article-stats-017 Serisiz yazıda link yoktur
- **GIVEN** yazarın serisiz, yayımlanmış bir yazısı vardır
- **WHEN** yazar bu yazının sayfasını açar
- **THEN** sayfada `İstatistikler` linki bulunmaz

### Requirement: Telefonda bölünmeyen sütun başlıkları
Web uygulaması, 360 px genişliğindeki ekranda istatistik tablosunun `Yazı`, `Okunma`, `Beğeni` ve `Yorum` sütun başlıklarının her birini sözcüğü bölmeden tek satırda göstermelidir (SHALL). Uzun yazı başlığı yine satır kırmalı ve sayfa yatay kaydırılmamalıdır (MUST).

#### Scenario: AC-article-stats-018 Telefonda başlıklar tek satırdadır
- **GIVEN** yazarın başlığı boşluksuz 100 karakter olan yayımlanmış bir yazısı vardır ve ekran 360x740 px'tir
- **WHEN** yazar `/stats` adresini açar
- **THEN** `Yazı`, `Okunma`, `Beğeni` ve `Yorum` başlıklarının her biri tek satırda görünür
- **AND** sayfa yatay kaydırılamaz
