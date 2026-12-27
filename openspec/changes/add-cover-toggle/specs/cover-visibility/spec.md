## Purpose
Makale okuyan kişinin makale kapaklarını gizleyip yeniden gösterebilmesini ve bu seçimin tarayıcıda saklanmasını tanımlar.

## ADDED Requirements

### Requirement: Kapakları gizleme butonu
Web uygulaması, navbar'da herkese `Kapakları gizle` adlı bir aç-kapa butonu (`.cover-toggle`) göstermelidir (SHALL). Seçim yoksa buton basılı olmamalı ve kapaklar görünmelidir (MUST). Butona her basış seçimi tersine çevirmelidir (MUST).

#### Scenario: AC-cover-visibility-001 Seçim yapmayan ziyaretçi kapakları görür
- **GIVEN** yeni bir yazarın bir makalesi vardır ve `localStorage`'da `covers` anahtarı yoktur
- **WHEN** ziyaretçi yazarın `/profile/<username>` adresini açar
- **THEN** navbar'da erişilebilir adı `Kapakları gizle` olan `.cover-toggle` butonu görünür
- **AND** butonun `aria-pressed` değeri `false` olur
- **AND** makale kartındaki `.cover` öğesi görünür

#### Scenario: AC-cover-visibility-002 Kapakları gizleme
- **GIVEN** ziyaretçi, açıklaması ve etiketi olan bir makalenin kartını yazarın profil sayfasında kapağıyla görmektedir
- **WHEN** `Kapakları gizle` butonuna basar
- **THEN** butonun `aria-pressed` değeri `true` olur
- **AND** sayfadaki hiçbir `.cover` öğesinin görünen kutusu yoktur
- **AND** kartta başlık, açıklama, yazarın username'i ve etiket görünür

#### Scenario: AC-cover-visibility-003 Kapakları yeniden gösterme
- **GIVEN** ziyaretçi yazarın profil sayfasında kapakları gizlemiştir
- **WHEN** `Kapakları gizle` butonuna bir kez daha basar
- **THEN** butonun `aria-pressed` değeri `false` olur
- **AND** makale kartındaki `.cover` öğesi görünür
- **AND** `localStorage`'daki `covers` değeri `shown` olur

### Requirement: Gizlenen kapaklar hiçbir okuma sayfasında görünmez
Kapaklar gizliyken web uygulaması makale listelerinde ve makale sayfasında hiçbir `.cover` öğesine görünen bir kutu vermemelidir (MUST NOT). Kartların ve makalenin yazıları görünmeye devam etmelidir (SHALL).

#### Scenario: AC-cover-visibility-004 Makale sayfası
- **GIVEN** ziyaretçi `Kapakları gizle` butonuna basmıştır
- **WHEN** bir makalenin `/article/<slug>` adresini açar
- **THEN** sayfadaki hiçbir `.cover` öğesinin görünen kutusu yoktur
- **AND** makalenin başlığı ve gövdesi görünür

#### Scenario: AC-cover-visibility-005 Ana sayfa, etiket sayfası ve arama
- **GIVEN** etiketli bir makale vardır ve ziyaretçi `Kapakları gizle` butonuna basmıştır
- **WHEN** sırayla `/`, makalenin `/tag/<etiket>` adresini ve başlığını arayan `/?q=<başlık>` adresini açar
- **THEN** üç sayfada da hiçbir `.cover` öğesinin görünen kutusu yoktur
- **AND** üç sayfada da `.article-preview` kartları görünür

#### Scenario: AC-cover-visibility-006 Okuma listesi ve taslaklar
- **GIVEN** giriş yapmış kullanıcının okuma listesinde bir makale ve bir taslağı vardır, kullanıcı `Kapakları gizle` butonuna basmıştır
- **WHEN** okuma listesini ve taslaklar listesini açar
- **THEN** iki sayfada da hiçbir `.cover` öğesinin görünen kutusu yoktur
- **AND** iki sayfada da makalenin başlığı görünür

### Requirement: Kapak seçiminin saklanması
Web uygulaması kapak seçimini `localStorage`'da `covers` anahtarında `hidden` ya da `shown` olarak saklamalıdır (SHALL). Seçim sayfa yenilense ve oturum kapansa da geçerli kalmalıdır (MUST). Tanınmayan değer `shown` sayılmalıdır (MUST).

#### Scenario: AC-cover-visibility-007 Seçim yenilemede korunur
- **GIVEN** ziyaretçi bir makale sayfasında `Kapakları gizle` butonuna basmıştır
- **WHEN** sayfayı yeniler
- **THEN** `.cover-toggle` butonunun `aria-pressed` değeri `true` olur
- **AND** sayfadaki hiçbir `.cover` öğesinin görünen kutusu yoktur
- **AND** `localStorage`'daki `covers` değeri `hidden` olur

#### Scenario: AC-cover-visibility-008 Çıkış yapınca seçim korunur
- **GIVEN** giriş yapmış kullanıcı kapakları gizlemiştir ve `/settings` sayfasındadır
- **WHEN** `Çıkış Yap` butonuna basar
- **THEN** `.cover-toggle` butonunun `aria-pressed` değeri `true` olur
- **AND** `localStorage`'daki `covers` değeri `hidden` olur

#### Scenario: AC-cover-visibility-009 Tanınmayan saklı değer
- **GIVEN** bir yazarın makalesi vardır ve `localStorage`'daki `covers` değeri `mavi` olarak durmaktadır
- **WHEN** ziyaretçi yazarın `/profile/<username>` adresini açar
- **THEN** `.cover-toggle` butonunun `aria-pressed` değeri `false` olur
- **AND** makale kartındaki `.cover` öğesi görünür
