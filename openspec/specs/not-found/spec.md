# not-found Specification

## Purpose

Uygulamada karşılığı olmayan bir adres açıldığında ziyaretçiye sayfanın bulunamadığını söylemek ve ana sayfaya dönüş yolu sunmak.

## Requirements

### Requirement: Bulunamadı ekranı
Web uygulaması, tanımadığı adreslerde `.not-found-page` içinde `Sayfa bulunamadı` başlığını ve `/` adresine giden, buton görünümlü `Ana sayfaya dön` linkini göstermelidir (SHALL). Ekran oturum istememeli, üst menü görünür kalmalıdır (MUST).

#### Scenario: AC-not-found-001 Yanlış adres
- **GIVEN** ziyaretçinin oturumu yoktur
- **WHEN** `/no-such-page` adresini açar
- **THEN** `.not-found-page` içinde `Sayfa bulunamadı` metinli bir `h1` görünür
- **AND** `.not-found-page` içinde `href` değeri `/` olan, `btn` class'lı `Ana sayfaya dön` linki görünür
- **AND** üst menü (`.navbar`) görünür
- **AND** adres `/no-such-page` olarak kalır

#### Scenario: AC-not-found-002 Ana sayfaya dönüş
- **GIVEN** ziyaretçi `/no-such-page` adresindedir
- **WHEN** `Ana sayfaya dön` linkine tıklar
- **THEN** adres `/` olur
- **AND** ana sayfanın `.feed-toggle` öğesi görünür
- **AND** sayfada `Sayfa bulunamadı` metni görünmez

#### Scenario: AC-not-found-003 Tanınan bir adresin altındaki yanlış yol
- **GIVEN** `ada` kullanıcısı vardır
- **WHEN** ziyaretçi `/profile/ada/no-such-tab` adresini açar
- **THEN** `.not-found-page` içinde `Sayfa bulunamadı` metni görünür

#### Scenario: AC-not-found-004 Oturumlu kullanıcı
- **GIVEN** kullanıcı oturum açmıştır
- **WHEN** `/no-such-page` adresini açar
- **THEN** `.not-found-page` içinde `Sayfa bulunamadı` metni görünür
- **AND** adres `/no-such-page` olarak kalır

### Requirement: Silinmiş yazının adresi
Web uygulaması, silinmiş bir yazının `/article/<slug>` adresinde aynı bulunamadı ekranını göstermelidir (SHALL). Silinen yazının başlığı ve gövdesi gösterilmemelidir (MUST NOT).

#### Scenario: AC-not-found-005 Silinmiş yazı
- **GIVEN** yazar yayımlanmış yazısını silmiştir
- **WHEN** oturumsuz ziyaretçi yazının `/article/<slug>` adresini açar
- **THEN** `.not-found-page` içinde `Sayfa bulunamadı` metni görünür
- **AND** `.not-found-page` içinde `Ana sayfaya dön` linki görünür
- **AND** sayfada yazının başlığı görünmez

#### Scenario: AC-not-found-006 Yazar kendi silinmiş yazısının adresini açar
- **GIVEN** yazar yayımlanmış yazısını silmiştir ve oturumu açıktır
- **WHEN** yazının `/article/<slug>` adresini açar
- **THEN** `.not-found-page` içinde `Sayfa bulunamadı` metni görünür
- **AND** sayfada yazının başlığı görünmez
