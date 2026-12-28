# member-pages Specification

## Purpose

Web uygulamasının profil, okuma listesi ve bildirimler sayfalarının `docs/design` tasarımındaki başlık, buton, sekme ve satır yerleşimini tanımlar.

## Requirements

### Requirement: Profilin renkli başlık bandı
Profil sayfasının `.user-info` bölümü sayfa genişliğinde renkli bir band olmalıdır (SHALL). Bandda, `aria-hidden="true"` taşıyan `.cover` öğesinde `docs/design/kanal.html`'deki `art(username)` deseni bulunmalıdır (MUST). Bandın zemin ve yazı rengi aynı dosyadaki `pal(username)` kuralından gelmeli, iki temada aynı olmalıdır (MUST).

#### Scenario: AC-member-pages-001 Bandın rengi username'den gelir
- **GIVEN** bir kullanıcı vardır
- **WHEN** ziyaretçi onun `/profile/<username>` adresini önce açık, sonra koyu temada açar
- **THEN** `.user-info` zemin rengi iki temada da `PAL` listesinin `hash(username) % 6` sırasındaki ilk renktir
- **AND** `.user-info .cover` öğesi `aria-hidden="true"` taşır ve içinde bir `svg` vardır
- **AND** `.user-info` genişliği sayfanın `clientWidth` değerine eşittir

#### Scenario: AC-member-pages-002 Aynı kullanıcı aynı deseni alır
- **GIVEN** username'leri farklı iki kullanıcı vardır
- **WHEN** ziyaretçi birincinin profilini, sonra ikincinin profilini, sonra yeniden birincinin profilini açar
- **THEN** birinci profilin iki açılışında `.user-info .cover` içindeki `path` öğelerinin `d` değerleri aynıdır
- **AND** ikinci profildeki `d` değerleri birincininkilerden farklıdır

### Requirement: Profil bandının yerleşimi
900 px ve üstünde profil bandında avatar, username, `bio`, takipçi sayısı ve butonlar sola yaslı durmalı, desen bunların sağında olmalıdır (SHALL). 900 px'ten dar ekranda desen 110 px yüksekliğinde, bu içeriğin üstünde durmalıdır (MUST).

#### Scenario: AC-member-pages-003 Geniş ekranda desen sağdadır
- **GIVEN** `bio` değeri dolu bir kullanıcı vardır ve pencere 1280x720'dir
- **WHEN** ziyaretçi onun profilini açar
- **THEN** `.cover` öğesinin sol kenarı username, `bio` ve takipçi sayısı metinlerinin sağ kenarından sağdadır
- **AND** `.user-img`, username ve takipçi sayısının sol kenarları arasındaki fark en çok 2 px'tir

#### Scenario: AC-member-pages-004 Dar ekranda desen üsttedir
- **GIVEN** bir kullanıcı vardır ve pencere 360x740'tır
- **WHEN** ziyaretçi onun profilini açar
- **THEN** `.cover` öğesinin alt kenarı `.user-img` öğesinin üst kenarından yukarıdadır
- **AND** `.cover` yüksekliği 110 px olur

### Requirement: Profil bandındaki yazılar okunur
Profil bandındaki username, `bio`, takipçi sayısı, buton ve hata metinleri, iki temada da kendi zeminine en az 4.5 WCAG kontrast oranıyla görünmelidir (SHALL).

#### Scenario: AC-member-pages-005 Altı band renginde okunurluk
- **GIVEN** `PAL` listesinin altı renginin her birine denk gelen username'li, `bio` değeri dolu kullanıcılar ve oturumlu başka bir kullanıcı vardır
- **WHEN** oturumlu kullanıcı altı profili açık ve koyu temada açar
- **THEN** her profilde username, `bio`, takipçi sayısı, `Takip et:` ve `Engelle:` metinlerinin kontrast oranı en az `4.5` olur

#### Scenario: AC-member-pages-006 Banddaki hata metni okunur
- **GIVEN** oturumlu kullanıcı `PAL` sırası `2` olan bir username'in profilindedir ve takip isteği 500 döner
- **WHEN** `Takip et: <username>` butonuna basar
- **THEN** `İstek tamamlanamadı` metni `.user-info` içinde görünür
- **AND** metnin görünen zemine kontrast oranı en az `4.5` olur

### Requirement: Profil butonları birbirine değmez
Profil bandındaki takip, engelleme ve `Profil Ayarlarını Düzenle` butonları hap biçiminde, en az 44 px yüksekliğinde olmalıdır (SHALL). Yan yana ya da alt alta iki buton arasında en az 8 px boşluk bulunmalı ve butonlar ekranın içinde kalmalıdır (MUST).

#### Scenario: AC-member-pages-007 Takip et ile Engelle ayrı durur
- **GIVEN** oturumlu kullanıcı 1280x720 pencerede başka bir kullanıcının profilindedir
- **WHEN** sayfa yüklenir
- **THEN** `Takip et:` ve `Engelle:` butonları arasında en az 8 px boşluk vardır
- **AND** iki butonun yüksekliği en az 44 px'tir
- **AND** iki butonun `border-radius` değeri yüksekliğinin yarısından küçük değildir

#### Scenario: AC-member-pages-008 Telefonda uzun username
- **GIVEN** username'i 100 karakterlik boşluksuz metin olan bir kullanıcı ve oturumlu başka bir kullanıcı vardır, pencere 360x740'tır
- **WHEN** oturumlu kullanıcı o profili açar
- **THEN** `Takip et:` ve `Engelle:` butonları yatayda tamamen ekranın içindedir
- **AND** iki buton üst üste binmez ve aralarında en az 8 px boşluk vardır
- **AND** `document.documentElement.scrollWidth` değeri `clientWidth` değerini aşmaz

#### Scenario: AC-member-pages-009 Kendi profilindeki ayar linki
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** kendi profilini açar
- **THEN** `Profil Ayarlarını Düzenle` linkinin yüksekliği en az 44 px'tir
- **AND** linkin `border-radius` değeri yüksekliğinin yarısından küçük değildir

### Requirement: Profil sekmeleri hap biçimindedir
Profil sekmeleri en az 44 px yüksekliğinde hap biçiminde olmalıdır (SHALL). Etkin sekme, sayfa zemininden farklı bir zemin rengiyle belirtilmeli, etkin olmayanların zemini saydam kalmalıdır (MUST). Sekmelerde alt çizgi bulunmamalıdır (MUST NOT).

#### Scenario: AC-member-pages-010 Etkin sekme zeminle belli olur
- **GIVEN** ziyaretçi bir kullanıcının profilindedir
- **WHEN** `Favori Makaleler` sekmesine basar
- **THEN** `Favori Makaleler` sekmesinin zemin rengi saydam değildir ve sayfa zemininden farklıdır
- **AND** `Makaleler` sekmesinin zemin rengi saydamdır
- **AND** iki sekmenin yüksekliği en az 44 px, alt kenarlık kalınlığı `0px` olur

#### Scenario: AC-member-pages-011 Telefonda üç sekme
- **GIVEN** kullanıcı giriş yapmıştır ve pencere 360x740'tır
- **WHEN** kendi profilini açıp `Taslaklar` sekmesine basar
- **THEN** adres `/profile/<username>/drafts` olur
- **AND** `document.documentElement.scrollWidth` değeri `clientWidth` değerini aşmaz

### Requirement: Profil ve okuma listesi satırları
Profil ve okuma listesindeki `.article-preview` satırları en çok 800 px genişliğinde olmalıdır (SHALL). Satırda önce başlık ve açıklama, sonra yazar ve tarih durmalıdır (MUST). Favori butonu en az 44 px yüksekliğinde olmalı, satırın metinlerine binmemelidir (MUST).

#### Scenario: AC-member-pages-012 Başlık yazarın üstündedir
- **GIVEN** kullanıcının bir makalesi vardır ve makale okuma listesindedir
- **WHEN** kullanıcı kendi profilini ve `/reading-list` adresini açar
- **THEN** iki sayfada da satırda başlık açıklamanın, açıklama yazar adının üstündedir
- **AND** iki sayfada da favori butonunun yüksekliği en az 44 px'tir
- **AND** favori butonu başlık, açıklama ve yazar adıyla üst üste binmez

#### Scenario: AC-member-pages-013 Geniş ekranda satır genişliği
- **GIVEN** kullanıcının okuma listesinde ve profilinde bir makale vardır, pencere 1280x720'dir
- **WHEN** kullanıcı `/reading-list` adresini ve kendi profilini açar
- **THEN** iki sayfada da `.article-preview` genişliği en çok 800 px'tir
- **AND** `Okuma Listesi` başlığının `font-size` değeri `48px` olur

### Requirement: Bildirim satırları
Her `.notification-item`, eylemi yapanın 40 px'lik avatarını ve kalın username'iyle bugünkü cümleyi taşıyan, en az 72 px yüksekliğinde bir satır olmalıdır (SHALL). Satırın tamamı bildirimin linki olarak tıklanabilmelidir (MUST). Liste en çok 660 px genişliğinde olmalıdır (MUST).

#### Scenario: AC-member-pages-014 Satırda avatar ve kalın ad
- **GIVEN** `ali` yazarı takip etmiştir ve yazarın penceresi 1280x720'dir
- **WHEN** yazar `/notifications` adresini açar
- **THEN** `.notification-item` içinde 40x40 px bir `img` görünür
- **AND** `<ali>` metninin `font-weight` değeri en az `700` olur
- **AND** `.notification-item` metni `<ali> sizi takip etmeye başladı` olur
- **AND** satırın yüksekliği en az 72 px, genişliği en çok 660 px'tir

#### Scenario: AC-member-pages-015 Satırın boş yeri de linktir
- **GIVEN** kullanıcının bir takip bildirimi vardır ve `/notifications` sayfasındadır
- **WHEN** `.notification-item` satırının sağ ucuna yakın boş bir noktaya basar
- **THEN** adres `/profile/<takip eden>` olur

#### Scenario: AC-member-pages-016 Telefonda uzun başlıklı bildirim
- **GIVEN** kullanıcının 80 karakterlik boşluksuz başlıklı makalesine yorum yazılmıştır ve pencere 360x740'tır
- **WHEN** kullanıcı `/notifications` adresini açar
- **THEN** avatar, cümle ve okunmadı işareti yatayda tamamen ekranın içindedir
- **AND** `document.documentElement.scrollWidth` değeri `clientWidth` değerini aşmaz

### Requirement: Okunmamış bildirim işareti
Bildirimler sayfası, açıldığı anda okunmamış olan bildirimlerin satırında `.unread-mark` noktasını göstermelidir (SHALL). Nokta `role="img"` ve `aria-label="Okunmadı"` taşımalı, metin içermemelidir (MUST). Sayfanın bildirimleri okunmuş yapması, o açılışta gösterilen noktaları kaldırmamalıdır (MUST NOT).

#### Scenario: AC-member-pages-017 Yalnızca yeni bildirim işaretlidir
- **GIVEN** `ali` kullanıcıyı takip etmiş, kullanıcı bildirimlerini okunmuş yapmış ve sonra `ayse` onu takip etmiştir
- **WHEN** kullanıcı `/notifications` adresini açar ve navbar'daki sayı kaybolana kadar bekler
- **THEN** `ayse` satırında `Okunmadı` adlı `.unread-mark` görünür
- **AND** `ali` satırında `.unread-mark` bulunmaz

#### Scenario: AC-member-pages-018 Yeniden açınca işaret kalkar
- **GIVEN** kullanıcı okunmamış bildirimi olan `/notifications` sayfasını açmış ve navbar'daki sayı kaybolmuştur
- **WHEN** sayfayı yeniler
- **THEN** sayfada `.unread-mark` öğesi bulunmaz

### Requirement: Telefonda profil sekmeleri tek satırdadır
360 px genişlikte kendi profilindeki `Makaleler`, `Favori Makaleler` ve `Taslaklar` sekmeleri, hangisi etkin olursa olsun, tek satırda ve tamamen ekranın içinde durmalıdır (SHALL). Sekme adları alt satıra bölünmemelidir (MUST NOT).

#### Scenario: AC-member-pages-019 Üç sekme yan yana sığar
- **GIVEN** kullanıcı giriş yapmıştır ve pencere 360x740'tır
- **WHEN** kendi profilini açıp sırayla `Makaleler`, `Favori Makaleler` ve `Taslaklar` sekmelerine basar
- **THEN** her adımda üç sekmenin üst kenarları arasındaki fark en çok 1 px'tir
- **AND** her adımda üç sekme yatayda tamamen ekranın içindedir
- **AND** her adımda her sekmenin adı tek satırdadır
- **AND** her adımda her sekmenin yüksekliği en az 44 px'tir
