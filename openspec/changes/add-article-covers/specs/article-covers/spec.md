## Purpose

Her makalenin başlığından ve ilk etiketinden hesaplanan renkli kapağının web uygulamasında nerede ve nasıl gösterildiğini tanımlar.

## ADDED Requirements

### Requirement: Listelerde ve makale sayfasında kapak
Web uygulaması, her `.article-preview` kartında ve makale sayfasının `.banner` alanında o makaleye ait tek bir `.cover` öğesi içinde SVG kapak göstermelidir (SHALL). Kapak süstür: `aria-hidden="true"` taşımalı ve metin içermemelidir (MUST).

#### Scenario: AC-article-covers-001 Kartta kapak vardır
- **GIVEN** yeni bir kullanıcının etiketli bir makalesi vardır
- **WHEN** ziyaretçi `/profile/<username>` adresini açar
- **THEN** makalenin `.article-preview` kartında tam olarak bir görünür `.cover` öğesi ve içinde bir `svg` bulunur
- **AND** `.cover` öğesinin `aria-hidden` değeri `true` olur
- **AND** `.cover` öğesinin metin içeriği boştur

#### Scenario: AC-article-covers-002 Aynı makale her yerde aynı kapağı alır
- **GIVEN** kullanıcının takip ettiği yeni bir yazarın etiketli bir makalesi vardır
- **WHEN** kullanıcı sırayla `/?feed=following`, `/profile/<yazar>` ve `/article/<slug>` adreslerini açar
- **THEN** üç sayfadaki `.cover svg` öğelerinin iç işaretlemesi aynıdır
- **AND** üç sayfadaki `.cover` öğelerinin zemin rengi aynıdır
- **AND** makale sayfasındaki kapak `.article-page .banner` içindedir

#### Scenario: AC-article-covers-003 Okuma listesi, etiket, arama ve taslak kartları
- **GIVEN** giriş yapmış kullanıcının etiketli bir yayımlanmış makalesi okuma listesindedir ve bir taslağı vardır
- **WHEN** kullanıcı okuma listesini, makalenin etiket sayfasını, başlığını aradığı `/?q=<başlık>` adresini ve taslaklar listesini açar
- **THEN** dört listedeki her `.article-preview` kartında bir `.cover svg` bulunur

### Requirement: Kapağın deseni başlıktan, rengi ilk etiketten
Web uygulaması, kapağın desenini yalnızca başlıktan, renklerini yalnızca ilk etiketten docs/design prototipindeki `art` ve `pal` kurallarıyla hesaplamalıdır (SHALL). Zemin rengi prototipin altı renginden biri olmalıdır (MUST). Etiketsiz makaleler de kapak almalıdır (MUST).

#### Scenario: AC-article-covers-004 Aynı başlık ve ilk etiket aynı kapağı verir
- **GIVEN** aynı başlıklı ve aynı ilk etiketli, ikinci etiketleri farklı iki makale vardır
- **WHEN** ziyaretçi ilk etiketin `/tag/<etiket>` sayfasını açar
- **THEN** iki kartın `.cover svg` iç işaretlemesi aynıdır
- **AND** iki kartın `.cover` zemin rengi aynıdır

#### Scenario: AC-article-covers-005 Aynı etiket, farklı başlık
- **GIVEN** aynı ilk etiketli, başlıkları farklı iki makale vardır
- **WHEN** ziyaretçi ilk etiketin `/tag/<etiket>` sayfasını açar
- **THEN** iki kartın `.cover svg` iç işaretlemesi birbirinden farklıdır
- **AND** iki kartın `.cover` zemin rengi aynıdır

#### Scenario: AC-article-covers-006 Rengi ilk etiket belirler
- **GIVEN** yeni bir kullanıcının aynı başlıklı 12 makalesi vardır ve her birinin ilk etiketi farklı, yeni bir etikettir
- **WHEN** ziyaretçi `/profile/<username>` adresini açar
- **THEN** 12 kartın `.cover svg` iç işaretlemesi aynıdır
- **AND** kartlar arasında en az iki farklı `.cover` zemin rengi vardır
- **AND** her zemin rengi `#0d5c3a`, `#1d3bc1`, `#e8502f`, `#571b45`, `#f3b62a`, `#0a4a57` renklerinden biridir

#### Scenario: AC-article-covers-007 Etiketsiz makaleler
- **GIVEN** yeni bir kullanıcının başlıkları farklı, etiketsiz iki makalesi vardır
- **WHEN** ziyaretçi `/profile/<username>` adresini açar
- **THEN** iki kartta da bir `.cover svg` bulunur
- **AND** iki kartın `.cover` zemin rengi aynıdır

#### Scenario: AC-article-covers-008 Başlık değişince desen değişir
- **GIVEN** yazar etiketli bir makalenin kapağını makale sayfasında görmüş, sonra makalenin başlığını değiştirmiştir
- **WHEN** ziyaretçi makalenin yeni `/article/<slug>` adresini açar
- **THEN** `.cover svg` iç işaretlemesi öncekinden farklıdır
- **AND** `.cover` zemin rengi öncekiyle aynıdır
