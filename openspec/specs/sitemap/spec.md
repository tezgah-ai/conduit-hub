# sitemap Specification

## Purpose

Arama motorlarının yayımlanmış yazıları bulabilmesi için yazı adreslerini site haritası olarak sunar.

## Requirements

### Requirement: Site haritası adresi
Sistem, web adresinin `/sitemap.xml` yolunda, oturum istemeden, yayımlanmış ve silinmemiş bütün yazıları sitemaps.org 0.9 biçiminde sunmalıdır (SHALL). Her yazı için sayfasının güncel tam adresi ve son değiştiği günün UTC tarihi verilmelidir (MUST).

#### Scenario: AC-sitemap-001 Yayımlanmış yazılar listededir
- **GIVEN** iki ayrı yazarın birer yayımlanmış yazısı
- **WHEN** oturum açmadan `GET /sitemap.xml` istenir
- **THEN** cevap 200 döner
- **AND** `Content-Type` `application/xml` ile başlar
- **AND** gövdenin kök öğesi `http://www.sitemaps.org/schemas/sitemap/0.9` namespace'inde `urlset` olan geçerli bir XML'dir
- **AND** her iki yazı için `loc` değeri web adresinin `/article/<slug>` sayfasının tam adresi olan birer `url` vardır
- **AND** her `url` içindeki `lastmod`, o yazının `updatedAt` değerinin `YYYY-AA-GG` biçiminde UTC tarihidir

#### Scenario: AC-sitemap-002 Başlığı değişen yazı
- **GIVEN** site haritasında görülmüş, sonra başlığı değiştirildiği için `slug`'ı yenilenmiş bir yazı
- **WHEN** `GET /sitemap.xml` istenir
- **THEN** yazının yeni `slug` adresi listededir
- **AND** eski `slug` adresi listede yoktur

#### Scenario: AC-sitemap-003 Yirmiden çok yazı
- **GIVEN** 21 yayımlanmış yazısı olan bir yazar
- **WHEN** `GET /sitemap.xml` istenir
- **THEN** 21 yazının hepsinin adresi listededir

### Requirement: Site haritasında görünmeyen yazılar
Site haritası taslak, yayın zamanı gelmemiş ve silinmiş yazıyı, istek yazarın oturumuyla gelse de listelememelidir (MUST NOT). Yayın zamanı gelen ya da silinmişken geri alınan yayımlanmış yazı listeye girmelidir (SHALL).

#### Scenario: AC-sitemap-004 Taslak, zamanlanmış ve silinmiş yazı çıkmaz
- **GIVEN** bir yazarın bir taslağı, yayın zamanı ileride olan bir yazısı ve silinmiş bir yazısı
- **WHEN** yazarın token'ıyla `GET /sitemap.xml` istenir
- **THEN** cevap 200 döner
- **AND** bu üç yazının hiçbirinin adresi listede yoktur

#### Scenario: AC-sitemap-005 Zamanı gelen yazı çıkar
- **GIVEN** yayın zamanı birkaç saniye sonrası olan bir yazı
- **WHEN** yayın zamanı geçtikten sonra `GET /sitemap.xml` istenir
- **THEN** yazının adresi listededir

#### Scenario: AC-sitemap-006 Geri alınan yazı çıkar
- **GIVEN** yayımlanmış bir yazı silinmiş, sonra yazarı tarafından geri alınmıştır
- **WHEN** `GET /sitemap.xml` istenir
- **THEN** yazının adresi listededir

### Requirement: Site haritasının arama motorlarına bildirilmesi
Sistem, web adresinin `/robots.txt` yolunda, oturum istemeden, bütün arama motorlarına site haritasının tam adresini düz metin olarak bildirmelidir (SHALL). Metin hiçbir adresi taramaya kapatmamalıdır (MUST NOT).

#### Scenario: AC-sitemap-007 robots.txt site haritasını gösterir
- **GIVEN** çalışan uygulama
- **WHEN** oturum açmadan `GET /robots.txt` istenir
- **THEN** cevap 200 döner
- **AND** `Content-Type` `text/plain` ile başlar
- **AND** gövdede `User-agent: *` satırı vardır
- **AND** gövdede `Sitemap: <web adresi>/sitemap.xml` satırı vardır
- **AND** gövdede değeri boş olmayan bir `Disallow` satırı yoktur
