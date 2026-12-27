## Purpose
Web uygulamasının dar ve geniş ekranda menüyü nereye koyduğunu ve sayfaların yana kaymadan ekrana oturmasını tanımlar.

## ADDED Requirements

### Requirement: Dar ekranda sayfa linkleri alttaki menüdedir
Web uygulaması, 900 px'ten dar ekranda sayfa linklerini ekranın altına sabit bir çubukta göstermeli, 900 px ve üstünde üstte göstermelidir (SHALL). Marka, `Ayarlar` linki ve `Koyu tema` butonu her genişlikte üstte kalmalıdır (MUST). Her link ve buton sayfada bir kez bulunmalıdır (MUST).

#### Scenario: AC-responsive-layout-001 Telefonda oturumlu kullanıcının menüsü
- **GIVEN** kullanıcı giriş yapmıştır ve ekran 360x740 px'tir
- **WHEN** `/` adresini açar
- **THEN** `Ana Sayfa`, `Okuma Listesi`, `Yeni Makale`, `Bildirimler` ve username linkleri ekranın alt kenarına bitişik tek bir sırada, tamamen ekranın içinde görünür
- **AND** bu linklerin her birinde adı yazılıdır ve adının üstünde bir simge ya da avatar vardır
- **AND** bu linklerin her birinin yüksekliği en az 44 px'tir
- **AND** `.navbar-brand`, `Ayarlar` linki ve `Koyu tema` butonu ekranın üst kısmında, tamamen ekranın içinde görünür

#### Scenario: AC-responsive-layout-002 Telefonda oturumsuz ziyaretçinin menüsü
- **GIVEN** `localStorage`'da `jwtToken` yoktur ve ekran 360x740 px'tir
- **WHEN** ziyaretçi `/` adresini açar
- **THEN** `Ana Sayfa`, `Giriş Yap` ve `Kayıt Ol` linkleri ekranın alt kenarına bitişik tek bir sırada, tamamen ekranın içinde görünür
- **AND** `.navbar-brand` ve `Koyu tema` butonu ekranın üst kısmında görünür

#### Scenario: AC-responsive-layout-003 Alt menü kaydırınca yerinde kalır ve içeriği örtmez
- **GIVEN** ekran 360x740 px'tir ve ana sayfada ekrandan uzun bir makale listesi vardır
- **WHEN** ziyaretçi sayfanın en altına kaydırır
- **THEN** `Ana Sayfa` linki ekranın alt kenarındaki çubukta görünmeye devam eder
- **AND** `footer` içindeki `API` metninin alt kenarı alt çubuğun üst kenarından yukarıdadır

#### Scenario: AC-responsive-layout-004 Menünün yeri 900 px'te değişir
- **GIVEN** kullanıcı giriş yapmıştır ve `/` sayfasındadır
- **WHEN** ekran genişliği önce 899 px, sonra 900 px yapılır
- **THEN** 899 px'te `Ana Sayfa` linki ekranın alt kenarındadır
- **AND** 900 px'te `Ana Sayfa` linki ekranın üst kısmındadır
- **AND** her iki genişlikte `.navbar` içinde `/` adresine giden `Ana Sayfa` adlı tek bir link vardır

#### Scenario: AC-responsive-layout-005 Alt menüde okunmamış bildirim sayısı
- **GIVEN** giriş yapmış kullanıcının 2 okunmamış bildirimi vardır ve ekran 360x740 px'tir
- **WHEN** `/` adresini açar
- **THEN** alt menüdeki `Bildirimler` linkinde `.notification-count` öğesi `2` metniyle, tamamen ekranın içinde görünür

#### Scenario: AC-responsive-layout-006 Çok uzun username menüyü taşırmaz
- **GIVEN** giriş yapmış kullanıcının username'i 100 karakterlik boşluksuz bir metindir
- **WHEN** `/` adresini sırayla 360 px ve 900 px genişlikte açar
- **THEN** iki genişlikte de `document.documentElement.scrollWidth` değeri `clientWidth` değerini aşmaz
- **AND** iki genişlikte de menüdeki her link ve `Koyu tema` butonu yatayda tamamen ekranın içindedir

### Requirement: Sayfalar yana kaymadan ekrana oturur
Web uygulaması, 360 px ve daha geniş ekranda hiçbir sayfayı yana kaydırmamalıdır (MUST NOT). Uzun kelime, adres, etiket ve resim de dahil içerik ekranın içinde kalmalıdır (SHALL). Kod bloğunun uzun satırı yalnızca bloğun içinde kaydırılmalıdır (MUST).

#### Scenario: AC-responsive-layout-007 Uzun metinli ana sayfa ve etiket sayfası
- **GIVEN** başlığında, açıklamasında ve etiketinde 80 karakterlik boşluksuz metin olan bir makale vardır ve ekran 360 px genişliktedir
- **WHEN** ziyaretçi `/` ve makalenin `/tag/<etiket>` adresini açar
- **THEN** iki sayfada da `document.documentElement.scrollWidth` değeri `clientWidth` değerini aşmaz
- **AND** makale kartının başlığı, açıklaması ve etiketi yatayda tamamen ekranın içindedir

#### Scenario: AC-responsive-layout-008 Uzun içerikli makale sayfası
- **GIVEN** başlığında ve etiketinde 80 karakterlik boşluksuz metin, gövdesinde 200 karakterlik bir adres, 200 karakterlik tek satırlı bir kod bloğu ve 1200 px genişliğinde bir resim, yorumunda 200 karakterlik boşluksuz metin olan bir makale vardır
- **WHEN** ziyaretçi makaleyi 360 px genişlikte açar
- **THEN** `document.documentElement.scrollWidth` değeri `clientWidth` değerini aşmaz
- **AND** başlık, adres metni, resim, etiket ve yorum metni yatayda tamamen ekranın içindedir
- **AND** kod bloğu yatayda ekranın içindedir ve kendi içinde yana kaydırılabilir

#### Scenario: AC-responsive-layout-009 Yazarın makale düğmeleri telefona sığar
- **GIVEN** yazar kendi yayımlanmış makalesinin sayfasındadır ve ekran 360 px genişliktedir
- **WHEN** sayfa yüklenir
- **THEN** `Makaleyi Düzenle`, `Makaleyi Sabitle`, `Yorumları Kapat`, `Makaleyi Sil` ve link kopyalama düğmelerinin her biri yatayda tamamen ekranın içindedir
- **AND** bu düğmelerin hiçbiri bir diğerinin üstüne binmez

#### Scenario: AC-responsive-layout-010 Diğer sayfalar telefona sığar
- **GIVEN** giriş yapmış kullanıcının `bio` değerinde 200 karakterlik boşluksuz metin, okuma listesinde ve bildirimlerinde 80 karakterlik boşluksuz başlıklı bir makale vardır ve ekran 360 px genişliktedir
- **WHEN** `/editor`, `/settings`, `/profile/<username>`, `/reading-list` ve `/notifications` adreslerini, oturumsuzken de `/login`, `/register`, `/forgot-password` ve `/reset-password?token=abc` adreslerini açar
- **THEN** her sayfada `document.documentElement.scrollWidth` değeri `clientWidth` değerini aşmaz
- **AND** her sayfada görünen bütün form alanları ve butonlar yatayda tamamen ekranın içindedir

#### Scenario: AC-responsive-layout-011 Alt menü form butonlarını örtmez
- **GIVEN** kullanıcı giriş yapmıştır ve ekran 360x740 px'tir
- **WHEN** `/editor` ve `/settings` sayfalarında en alta kaydırır
- **THEN** `/editor` sayfasında `Makaleyi Yayımla` butonunun alt kenarı alt menünün üst kenarından yukarıdadır
- **AND** `/settings` sayfasında `Hesabı Sil` butonunun alt kenarı alt menünün üst kenarından yukarıdadır
