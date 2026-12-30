# keyboard-shortcuts Specification

## Purpose

Kullanıcıların fareye uzanmadan aramaya gitmesini, yazı listesinde gezmesini, yazı açmasını ve kısayolların listesini görmesini tanımlar.

## Requirements

### Requirement: Arama kısayolu
Web uygulaması `/` tuşuna basılınca klavye odağını `Makale ara` kutusuna taşımalı ve `/` karakterini kutuya yazmamalıdır (SHALL). Arama kutusu olmayan sayfada önce ana sayfayı (`/`) açmalıdır (MUST). Kutudaki mevcut arama metni değişmemelidir (MUST NOT).

#### Scenario: AC-keyboard-shortcuts-001 Ana sayfada aramaya gitme
- **GIVEN** ziyaretçi ana sayfadadır ve odak hiçbir kutuda değildir
- **WHEN** `/` tuşuna basar
- **THEN** klavye odağı `Makale ara` kutusundadır
- **AND** kutu boştur

#### Scenario: AC-keyboard-shortcuts-002 Yazı sayfasından aramaya gitme
- **GIVEN** ziyaretçi bir yazının sayfasındadır
- **WHEN** `/` tuşuna basar
- **THEN** adresin yolu `/` olur
- **AND** klavye odağı `Makale ara` kutusundadır

#### Scenario: AC-keyboard-shortcuts-003 Etiket sayfasından aramaya gitme
- **GIVEN** ziyaretçi bir etiket sayfasındadır
- **WHEN** `/` tuşuna basar
- **THEN** adresin yolu `/` olur
- **AND** klavye odağı `Makale ara` kutusundadır

#### Scenario: AC-keyboard-shortcuts-004 Mevcut arama metni korunur
- **GIVEN** ziyaretçi `/?q=<kelime>` adresindedir ve odak arama kutusunda değildir
- **WHEN** `/` tuşuna basar
- **THEN** klavye odağı `Makale ara` kutusundadır
- **AND** kutudaki metin `<kelime>` olur

### Requirement: Listede yazıdan yazıya geçme
Yazı kartı olan sayfada `j` sonraki, `k` önceki kartın `.preview-link` linkine klavye odağı vermelidir (SHALL). Odak bir kartta değilken ikisi de ilk kartı seçmelidir (MUST). İlk kartta `k`, son kartta `j` seçimi değiştirmemelidir (MUST NOT). Seçilen link görünür alanda ve odak çerçevesiyle görünmelidir (MUST).

#### Scenario: AC-keyboard-shortcuts-005 j ile ileri gitme
- **GIVEN** yeni bir kullanıcının profilinde üç yazı vardır ve odak hiçbir kartta değildir
- **WHEN** ziyaretçi profil sayfasında iki kez `j` tuşuna basar
- **THEN** klavye odağı ikinci kartın `.preview-link` linkindedir

#### Scenario: AC-keyboard-shortcuts-006 k ile geri gitme
- **GIVEN** bir profil sayfasında ikinci kart seçilidir
- **WHEN** ziyaretçi `Shift` ile birlikte `K` tuşuna basar
- **THEN** klavye odağı birinci kartın `.preview-link` linkindedir

#### Scenario: AC-keyboard-shortcuts-007 Listenin uçlarında seçim kalır
- **GIVEN** yeni bir kullanıcının profilinde iki yazı vardır ve birinci kart seçilidir
- **WHEN** ziyaretçi `k` tuşuna basar, ardından iki kez `j` tuşuna basar
- **THEN** klavye odağı ikinci kartın `.preview-link` linkindedir
- **AND** `k` basışından hemen sonra odak birinci kartta kalmıştır

#### Scenario: AC-keyboard-shortcuts-008 Kartın içindeki düğmeden devam etme
- **GIVEN** klavye odağı bir listede ikinci kartın favori düğmesindedir
- **WHEN** kullanıcı `j` tuşuna basar
- **THEN** klavye odağı üçüncü kartın `.preview-link` linkindedir

#### Scenario: AC-keyboard-shortcuts-009 Seçilen kart ekrana gelir
- **GIVEN** yeni bir kullanıcının profilinde ekrana birlikte sığmayan sekiz yazı vardır
- **WHEN** ziyaretçi `j` tuşuna sekiz kez basar
- **THEN** sekizinci kartın başlığı görünür alandadır
- **AND** sekizinci kartın `.preview-link` linkinde odak çerçevesi vardır

### Requirement: Seçili yazıyı açma
Sistem, `j` ya da `k` ile seçilen kartta `Enter` tuşuna basılınca o yazının sayfasını açmalıdır (SHALL).

#### Scenario: AC-keyboard-shortcuts-010 Enter seçili yazıyı açar
- **GIVEN** ziyaretçi bir profil sayfasında `j` ile ikinci kartı seçmiştir
- **WHEN** `Enter` tuşuna basar
- **THEN** adres ikinci karttaki yazının `/article/<slug>` adresi olur

### Requirement: Kısayolların listesi
Web uygulaması `?` tuşuna basılınca `Klavye kısayolları` adlı modal bir pencerede `/`, `j`, `k`, `Enter`, `?`, `Esc` tuşlarını açıklamalarıyla göstermelidir (SHALL). Pencere `Esc` ve `Kapat` butonuyla kapanmalı, odak önceki öğeye dönmelidir (MUST). Pencere açıkken `/`, `j` ve `k` arkadaki sayfada bir şey yapmamalıdır (MUST NOT).

#### Scenario: AC-keyboard-shortcuts-011 ? listeyi gösterir
- **GIVEN** ziyaretçi ana sayfadadır ve odak hiçbir kutuda değildir
- **WHEN** `?` tuşuna basar
- **THEN** `Klavye kısayolları` adlı pencere görünür
- **AND** pencerede `/`, `j`, `k`, `Enter`, `?` ve `Esc` tuşlarının her biri açıklamasıyla yazılıdır

#### Scenario: AC-keyboard-shortcuts-012 Esc kapatır ve seçim kalır
- **GIVEN** bir profil sayfasında birinci kart seçiliyken kısayol penceresi `?` ile açılmıştır
- **WHEN** kullanıcı `Esc` tuşuna basar
- **THEN** kısayol penceresi görünmez
- **AND** klavye odağı birinci kartın `.preview-link` linkindedir

#### Scenario: AC-keyboard-shortcuts-013 Kapat butonu kapatır
- **GIVEN** kısayol penceresi açıktır
- **WHEN** kullanıcı `Kapat` butonuna tıklar
- **THEN** kısayol penceresi görünmez

#### Scenario: AC-keyboard-shortcuts-014 Pencere açıkken diğer kısayollar çalışmaz
- **GIVEN** bir profil sayfasında kısayol penceresi açıktır
- **WHEN** kullanıcı `j` ve `/` tuşlarına basar
- **THEN** adres profil sayfasının adresi olarak kalır
- **AND** kısayol penceresi açık kalır
- **AND** pencere `Esc` ile kapatılınca odak hiçbir kartta değildir

### Requirement: Yazı yazarken kısayollar çalışmaz
Klavye odağı bir `input`, `textarea`, `select` ya da düzenlenebilir içerikteyken kısayollar çalışmamalı, tuşlar normal işini yapmalıdır (MUST). `Ctrl`, `Alt` ya da `Meta` ile birlikte basılan tuşlar kısayol sayılmamalıdır (MUST NOT).

#### Scenario: AC-keyboard-shortcuts-015 Arama kutusunda tuşlar yazılır
- **GIVEN** klavye odağı ana sayfadaki `Makale ara` kutusundadır ve kutu boştur
- **WHEN** ziyaretçi sırayla `j`, `k`, `/`, `?` tuşlarına basar
- **THEN** kutudaki metin `jk/?` olur
- **AND** kısayol penceresi görünmez
- **AND** klavye odağı `Makale ara` kutusundadır

#### Scenario: AC-keyboard-shortcuts-016 Yorum kutusunda tuşlar yazılır
- **GIVEN** oturum açmış kullanıcının odağı bir yazının yorum kutusundadır
- **WHEN** sırayla `/`, `?`, `j`, `k` tuşlarına basar
- **THEN** kutudaki metin `/?jk` olur
- **AND** adres yazının adresi olarak kalır
- **AND** kısayol penceresi görünmez

#### Scenario: AC-keyboard-shortcuts-017 Ctrl ile basılan tuş kısayol değildir
- **GIVEN** ziyaretçi yazı kartları olan bir profil sayfasındadır ve odak hiçbir kartta değildir
- **WHEN** `Control` basılıyken `j` tuşuna basar
- **THEN** klavye odağı hiçbir kartta değildir

### Requirement: Açık pencerede kısayollar çalışmaz
Bir onay penceresi ya da büyütülmüş resim penceresi gibi modal bir pencere açıkken `/`, `j`, `k` ve `?` kısayolları çalışmamalıdır (MUST NOT).

#### Scenario: AC-keyboard-shortcuts-018 Silme onayı açıkken
- **GIVEN** yazar kendi yazısının sayfasında `Makale silinsin mi?` penceresini açmıştır
- **WHEN** `/` ve `?` tuşlarına basar
- **THEN** adres yazının adresi olarak kalır
- **AND** `Makale silinsin mi?` penceresi açık kalır
- **AND** `Klavye kısayolları` penceresi görünmez

### Requirement: Tuş adları bölünmez
Web uygulaması `Klavye kısayolları` penceresinde her tuş adını tek satırda ve tek parça bir tuş çerçevesi içinde göstermelidir (SHALL).

#### Scenario: AC-keyboard-shortcuts-019 Enter tek satırda durur
- **GIVEN** ziyaretçi ana sayfayı 1280x720 ve 360x740 px görünümlerde açmıştır
- **WHEN** `?` tuşuna basar
- **THEN** penceredeki `Enter` yazısı tek satırdadır
- **AND** `Enter` tuşunun çerçevesi tek parçadır
- **AND** `Enter` tuşunun çerçevesi `Seçili yazıyı aç` açıklamasının üstüne binmez
