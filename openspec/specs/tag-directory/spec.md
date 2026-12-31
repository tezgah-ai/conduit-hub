# tag-directory Specification

## Purpose

Ziyaretçinin ve üyenin bütün etiketleri tek sayfada Türkçe harf sırasıyla ve yazı sayılarıyla görmesini, süzmesini ve etiketin yazılarına gitmesini tanımlar.

## Requirements

### Requirement: Bütün etiketler sayfası
Web uygulaması, `/tags` adresinde oturum istemeden `Etiketler` başlığını göstermeli ve `.tag-directory` içinde `GET /api/tags` cevabındaki her etiketi, yazı sayısıyla `<etiket> (<sayı>)` biçiminde bir link olarak listelemelidir (SHALL).

#### Scenario: AC-tag-directory-001 Etiketler yazı sayılarıyla listelenir
- **GIVEN** yeni `t` etiketi iki yayımlanmış makalede, yeni `u` etiketi bir yayımlanmış makalede vardır
- **WHEN** ziyaretçi `/tags` adresini açar
- **THEN** sayfada `Etiketler` başlığı görünür
- **AND** `.tag-directory` içinde metni `t (2)` olan bir link vardır
- **AND** `.tag-directory` içinde metni `u (1)` olan bir link vardır

#### Scenario: AC-tag-directory-002 Yazısı olmayan etiket çıkmaz
- **GIVEN** yeni `d` etiketi yalnızca bir taslakta, yeni `s` etiketi yalnızca sonradan silinmiş bir makalede kullanılmıştır
- **WHEN** ziyaretçi `/tags` adresini açar ve liste görünür
- **THEN** `.tag-directory` içinde `d` etiketinin linki yoktur
- **AND** `.tag-directory` içinde `s` etiketinin linki yoktur

### Requirement: Etiketler Türkçe harf sırasındadır
Web uygulaması, `/tags` sayfasındaki etiketleri yazı sayısına bakmadan Türkçe alfabe sırasıyla dizmelidir (SHALL). Büyük/küçük harf farkı sırayı harfin önüne geçirmemelidir (MUST NOT).

#### Scenario: AC-tag-directory-003 Türkçe harfler yerinde sıralanır
- **GIVEN** aynı benzersiz `p-` önekini taşıyan `p-ü`, `p-u`, `p-t`, `p-ş`, `p-s`, `p-ö`, `p-o`, `p-i`, `p-ı`, `p-h`, `p-ğ`, `p-g`, `p-d`, `p-ç`, `p-c` etiketleri yayımlanmış makalelerde vardır
- **WHEN** ziyaretçi `/tags` adresini açar
- **THEN** bu etiketlerin listedeki sırası `p-c`, `p-ç`, `p-d`, `p-g`, `p-ğ`, `p-h`, `p-ı`, `p-i`, `p-o`, `p-ö`, `p-s`, `p-ş`, `p-t`, `p-u`, `p-ü` olur

#### Scenario: AC-tag-directory-004 Sıra büyük/küçük harfe ve sayıya göre değişmez
- **GIVEN** yeni `p-Zeytin` etiketi iki, yeni `p-armut` ve `p-Çilek` etiketleri birer yayımlanmış makalede vardır
- **WHEN** ziyaretçi `/tags` adresini açar
- **THEN** bu etiketlerin listedeki sırası `p-armut`, `p-Çilek`, `p-Zeytin` olur

### Requirement: Etiketleri yazarak süzme
Web uygulaması, `/tags` sayfasında `Etiketlerde ara` adlı bir kutu sunmalı ve her yazışta yalnızca adı yazılan metni içeren etiketleri aynı sırayla göstermelidir (SHALL). Eşleşme büyük/küçük harfe duyarsız olmalı, `İ`/`i` ve `I`/`ı` çiftlerini tanımalı, baştaki ve sondaki boşluğu saymamalıdır (MUST).

#### Scenario: AC-tag-directory-005 Yazdıkça süzülür
- **GIVEN** yeni `p-elma`, `p-elmas` ve `p-armut` etiketleri yayımlanmış makalelerde vardır ve ziyaretçi `/tags` sayfasındadır
- **WHEN** `Etiketlerde ara` kutusuna başında ve sonunda boşlukla `p-elma` yazar
- **THEN** `.tag-directory` içinde `p-elma` ve `p-elmas` linkleri görünür
- **AND** `.tag-directory` içinde `p-armut` linki görünmez

#### Scenario: AC-tag-directory-006 Süzme Türkçe büyük harfleri tanır
- **GIVEN** yeni `p-İzmir`, `p-IŞIK` ve `p-API` etiketleri yayımlanmış makalelerde vardır ve ziyaretçi `/tags` sayfasındadır
- **WHEN** `Etiketlerde ara` kutusuna sırayla `p-izmir`, `p-ışık` ve `p-api` yazar
- **THEN** `p-izmir` yazılıyken `p-İzmir` linki görünür
- **AND** `p-ışık` yazılıyken `p-IŞIK` linki görünür
- **AND** `p-api` yazılıyken `p-API` linki görünür

#### Scenario: AC-tag-directory-007 Eşleşen etiket yok ve kutuyu boşaltma
- **GIVEN** yeni `t` etiketli bir yayımlanmış makale vardır ve ziyaretçi `/tags` sayfasındadır
- **WHEN** `Etiketlerde ara` kutusuna hiçbir etikette geçmeyen bir metin yazar, sonra kutuya yalnızca boşluk bırakır
- **THEN** ilk metin yazılıyken `Eşleşen etiket yok` görünür ve hiçbir etiket linki görünmez
- **AND** kutuda yalnızca boşluk varken `t` etiketinin linki yeniden görünür

### Requirement: Listeden etiketin yazılarına gitme
Web uygulaması, `/tags` sayfasında bir etikete tıklanınca o etiketin `/tag/:tag` sayfasını açmalıdır (SHALL).

#### Scenario: AC-tag-directory-008 Özel karakterli etiket kendi sayfasını açar
- **GIVEN** yeni `c#/.net <benzersiz>` etiketli bir yayımlanmış makale vardır ve ziyaretçi `/tags` sayfasındadır
- **WHEN** bu etiketin linkine tıklar
- **THEN** adres etiketin URL kodlamalı adını taşıyan `/tag/<etiket>` olur
- **AND** sayfada o makalenin `.article-preview` kartı görünür

### Requirement: Ana sayfadan bütün etiketlere geçiş
Web uygulaması, ana sayfanın ve etiket sayfasının `.sidebar` bölümünde `/tags` adresini açan `Tüm etiketler` linkini göstermelidir (SHALL).

#### Scenario: AC-tag-directory-009 Kenar çubuğundan geçiş
- **GIVEN** ziyaretçi `/` sayfasındadır
- **WHEN** `.sidebar` içindeki `Tüm etiketler` linkine tıklar
- **THEN** adres `/tags` olur
- **AND** sayfada `Etiketler` başlığı görünür

### Requirement: Uzun etiket dar ekrana sığar
Web uygulaması, `/tags` sayfasında uzun etiket adını satır içinde kırmalı ya da kısaltmalı ve sayfayı yana kaydırılır hale getirmemelidir (SHALL NOT).

#### Scenario: AC-tag-directory-010 360 px genişlikte uzun etiket
- **GIVEN** 80 karakterlik boşluksuz yeni bir etiket bir yayımlanmış makalede vardır
- **WHEN** ziyaretçi `/tags` adresini 360 px genişlikte açar
- **THEN** sayfa yatayda kaymaz
- **AND** etiketin linki yatayda tamamen ekranın içindedir
