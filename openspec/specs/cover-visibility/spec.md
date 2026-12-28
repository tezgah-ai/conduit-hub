# cover-visibility Specification

## Purpose

Giriş yapmış kullanıcının makale kapaklarını ayarlar sayfasından gizleyip yeniden gösterebilmesini ve bu tercihin hesapta saklanmasını tanımlar.

## Requirements

### Requirement: Kapak tercihinin hesapta saklanması
Sistem her hesap için `hideCovers` tercihini saklamalı ve User döndüren cevaplarda `true` ya da `false` olarak vermelidir (SHALL). Yeni hesapta değer `false` olmalıdır (MUST). Gönderilmeyen tercih değişmemeli, boolean olmayan değer 422 almalı ve hiçbir alanı değiştirmemelidir (MUST).

#### Scenario: AC-cover-visibility-001 Yeni hesapta tercih kapalıdır
- **GIVEN** API çalışıyor
- **WHEN** istemci `POST /api/users` ile yeni bir hesap açar
- **THEN** `user.hideCovers` alanı `false` olur
- **AND** dönen token ile `GET /api/user` cevabında `user.hideCovers` alanı `false` olur

#### Scenario: AC-cover-visibility-002 Tercih hesaba kaydedilir
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** istemci `PUT /api/user` isteğini `{"user": {"hideCovers": true}}` gövdesiyle gönderir
- **THEN** HTTP status 200 döner
- **AND** `user.hideCovers` alanı `true` olur
- **AND** aynı hesapla yapılan yeni bir `POST /api/users/login` cevabında `user.hideCovers` alanı `true` olur

#### Scenario: AC-cover-visibility-003 Gönderilmeyen tercih korunur
- **GIVEN** kullanıcının `hideCovers` değeri `true` olarak durmaktadır
- **WHEN** istemci `PUT /api/user` isteğini `{"user": {"bio": "yeni"}}` gövdesiyle gönderir
- **THEN** HTTP status 200 döner
- **AND** `user.hideCovers` alanı `true` kalır

#### Scenario: AC-cover-visibility-004 Boolean olmayan değer reddedilir
- **GIVEN** `bio` ve `hideCovers` değerleri sırasıyla `null` ve `false` olan bir kullanıcı vardır
- **WHEN** istemci `PUT /api/user` isteğini önce `hideCovers` değeri `"true"`, sonra `null` olacak ve `bio` değeri `yeni` olacak şekilde gönderir
- **THEN** iki cevapta da HTTP status 422 döner
- **AND** iki gövde de `{"errors": {"hideCovers": ["is invalid"]}}` olur
- **AND** `GET /api/user` cevabında `bio` değeri `null`, `hideCovers` değeri `false` kalır

### Requirement: Ayarlar sayfasında kapak tercihi
`/settings` sayfasının `Profil` formu, `Ayarları Kaydet` butonunun üstünde `Kapakları gizle` etiketli `input[name="hideCovers"]` onay kutusunu hesaptaki değerle açmalı ve bu butonla kaydetmelidir (SHALL). Kutu için yeni bölüm açılmamalı, navbar'a kapak için bir öğe eklenmemelidir (MUST NOT).

#### Scenario: AC-cover-visibility-005 Onay kutusu
- **GIVEN** yeni kayıt olmuş kullanıcı giriş yapmıştır
- **WHEN** `/settings` adresini açar
- **THEN** erişilebilir adı `Kapakları gizle` olan `input[name="hideCovers"]` onay kutusu işaretsiz görünür
- **AND** onay kutusu `Profil` başlığından sonra, `Ayarları Kaydet` butonundan önce gelir
- **AND** navbar'da `Kapakları gizle` metni ya da adı taşıyan bir öğe bulunmaz

#### Scenario: AC-cover-visibility-006 Formdan kapatma
- **GIVEN** kullanıcı `/settings` sayfasındadır
- **WHEN** `Kapakları gizle` kutusunu işaretleyip `Ayarları Kaydet` butonuna basar
- **THEN** adres `/settings` olarak kalır
- **AND** `GET /api/user` cevabında `user.hideCovers` alanı `true` olur
- **AND** sayfa yenilendiğinde kutu işaretli görünür

#### Scenario: AC-cover-visibility-007 Formdan yeniden açma
- **GIVEN** kapakları gizlemiş kullanıcı `/settings` sayfasındadır
- **WHEN** kutunun işaretini kaldırıp `Ayarları Kaydet` butonuna basar ve navbar'dan bir makalesi olan kendi profiline geçer
- **THEN** makale kartındaki `.cover` öğesi görünür
- **AND** `GET /api/user` cevabında `user.hideCovers` alanı `false` olur

### Requirement: Gizlenen kapaklar okuma sayfalarında görünmez
`hideCovers` değeri `true` olan oturumda web uygulaması, `.article-preview` kartlarındaki ve makale sayfasının `.banner` alanındaki `.cover` öğelerine görünen bir kutu vermemelidir (MUST NOT). Kartların ve makalenin yazıları görünmeye devam etmelidir (SHALL). Profil bandındaki desen ve editördeki kapak önizlemesi gizlenmemelidir (MUST NOT).

#### Scenario: AC-cover-visibility-008 Profil ve makale sayfası
- **GIVEN** kapakları gizlemiş kullanıcının açıklaması ve etiketi olan bir makalesi vardır
- **WHEN** kullanıcı kendi profilini, sonra makalenin `/article/<slug>` adresini açar
- **THEN** kartta başlık, açıklama, yazarın username'i ve etiket görünür
- **AND** kartta görünen kutusu olan `.cover` öğesi yoktur
- **AND** makale sayfasında başlık ve gövde görünür
- **AND** `.article-page .banner` içinde görünen kutusu olan `.cover` öğesi yoktur

#### Scenario: AC-cover-visibility-009 Ana sayfa, etiket sayfası ve arama
- **GIVEN** etiketli bir makale vardır ve giriş yapmış kullanıcı kapakları gizlemiştir
- **WHEN** sırayla `/`, makalenin `/tag/<etiket>` adresini ve başlığını arayan `/?q=<başlık>` adresini açar
- **THEN** üç sayfada da `.article-preview` kartları görünür
- **AND** üç sayfada da `.article-preview` içinde görünen kutusu olan `.cover` öğesi yoktur

#### Scenario: AC-cover-visibility-010 Okuma listesi ve taslaklar
- **GIVEN** kapakları gizlemiş kullanıcının okuma listesinde bir makale ve bir taslağı vardır
- **WHEN** okuma listesini ve taslaklar listesini açar
- **THEN** iki sayfada da makalenin başlığı görünür
- **AND** iki sayfada da `.article-preview` içinde görünen kutusu olan `.cover` öğesi yoktur

#### Scenario: AC-cover-visibility-015 Profil deseni ve editör önizlemesi kalır
- **GIVEN** kapakları gizlemiş kullanıcı giriş yapmıştır
- **WHEN** kendi profilini, sonra `/editor` adresini açar
- **THEN** profil sayfasında `.user-info .cover` öğesi görünür
- **AND** editör sayfasında `.editor-page .cover` öğesi görünür

### Requirement: Gizlenen kapağın rengi ve yeri kalmaz
`hideCovers` değeri `true` olan oturumda web uygulaması, `.lead-article` ve `.article-page .banner` zeminini kapak rengine boyamamalı, sayfa zeminiyle aynı göstermelidir (MUST NOT). Bu iki alandaki yazılar açık, koyu ve kâğıt görünümde okunmalıdır (SHALL). Gizlenen kapağa yerleşimde yer ayrılmamalıdır (MUST NOT).

#### Scenario: AC-cover-visibility-016 Manşet sade zemindedir
- **GIVEN** yayımlanmış bir makale vardır, kullanıcı kapakları gizlemiştir ve görünüm 1280x720 px'tir
- **WHEN** kullanıcı `/` adresini önce açık, sonra koyu temada açar
- **THEN** iki temada da `.lead-article` görünen zemini `body` görünen zeminiyle aynıdır
- **AND** iki temada da manşetin başlığı, açıklaması ve yazar adının görünen zemine kontrast oranı en az `4.5` olur
- **AND** `.lead-article .preview-body` genişliği `.lead-article` öğesinin iç boşluk hariç genişliğine eşittir

#### Scenario: AC-cover-visibility-017 Makale bandı sade zemindedir
- **GIVEN** açıklaması ve etiketi olan yayımlanmış bir makale vardır, kullanıcı kapakları gizlemiştir ve görünüm 1280x720 px'tir
- **WHEN** kullanıcı `/article/<slug>` adresini açık, koyu ve kâğıt görünümde açar
- **THEN** üç görünümde de `.article-page .banner` görünen zemini `body` görünen zeminiyle aynıdır
- **AND** üç görünümde de banddaki başlık, açıklama ve yazar adının görünen zemine kontrast oranı en az `4.5` olur
- **AND** `.article-page .banner > .container` öğesinin yatay merkezi `.banner` öğesinin yatay merkeziyle en çok 1 px farklıdır

#### Scenario: AC-cover-visibility-018 Liste satırında kapağın yeri kalmaz
- **GIVEN** kapakları gizlemiş kullanıcının etiketli bir makalesi okuma listesindedir
- **WHEN** kullanıcı kendi profilini ve `/reading-list` adresini 360x740 px ve 1280x720 px görünümde açar
- **THEN** her durumda satırdaki `.preview-body` genişliği `.article-preview` öğesinin iç boşluk hariç genişliğine eşittir

### Requirement: Kapak tercihi hesabı izler
Web uygulaması tercihi oturumdaki hesaptan almalıdır (SHALL): giriş yapılınca ve sayfa yüklenince hesaptaki değer uygulanmalıdır (MUST). Oturumsuz ziyaretçi ve tercihi kapalı kullanıcılar kapakları görmelidir (MUST).

#### Scenario: AC-cover-visibility-011 Başka cihazda da geçerlidir
- **GIVEN** bir makalesi olan kullanıcı iki ayrı tarayıcıda giriş yapmıştır ve ikisinde de kendi profilinde kapağı görmektedir
- **WHEN** birinci tarayıcıda `/settings` sayfasından kapakları gizler ve ikinci tarayıcıda sayfayı yeniler
- **THEN** ikinci tarayıcıda makale kartında görünen kutusu olan `.cover` öğesi yoktur

#### Scenario: AC-cover-visibility-012 Giriş yapınca tercih uygulanır
- **GIVEN** bir makalesi olan kullanıcının `hideCovers` değeri `true` olarak durmaktadır ve tarayıcıda oturum yoktur
- **WHEN** `/login` formundan giriş yapıp sayfayı yenilemeden kendi profiline geçer
- **THEN** makale kartında görünen kutusu olan `.cover` öğesi yoktur

#### Scenario: AC-cover-visibility-013 Tercih başkalarını etkilemez
- **GIVEN** bir makalesi olan yazarın `hideCovers` değeri `true` olarak durmaktadır
- **WHEN** oturumsuz bir ziyaretçi ve tercihi kapalı başka bir kullanıcı yazarın profilini açar
- **THEN** ikisinde de makale kartındaki `.cover` öğesi görünür

#### Scenario: AC-cover-visibility-014 Çıkış yapınca kapaklar geri gelir
- **GIVEN** bir makalesi olan ve kapakları gizlemiş kullanıcı `/settings` sayfasındadır
- **WHEN** `Çıkış Yap` butonuna basar ve ardından kendi eski profil adresini açar
- **THEN** makale kartındaki `.cover` öğesi görünür
