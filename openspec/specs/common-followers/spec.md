# common-followers Specification

## Purpose

Oturumlu kullanıcının başka birinin profilinde, kendi takip ettiklerinden kimlerin o kişiyi takip ettiğini API ve web uygulaması üzerinden görmesini tanımlar.

## Requirements

### Requirement: Profil cevabında ortak takipçiler
Sistem, profil cevaplarındaki `profile.commonFollowers` alanında, token sahibinin takip ettiği ve profildeki kullanıcıyı takip edenleri `count` (toplam sayı) ve `usernames` (en çok 3 ad, büyük/küçük harfe bakmadan alfabetik) olarak döndürmelidir (SHALL). Token yoksa ya da geçersizse ve kendi profilinde `count` 0, `usernames` boş olmalıdır (MUST).

#### Scenario: AC-common-followers-001 Ortak takipçiler döner
- **GIVEN** `ali`, `can` ve `veli` kullanıcılarını takip eder; ikisi de `hedef` kullanıcısını takip eder
- **AND** `ali`nin takip etmediği `oya` `hedef` kullanıcısını takip eder, `ali`nin takip ettiği `ece` ise `hedef` kullanıcısını takip etmez
- **WHEN** `ali` token'ı ile `GET /api/profiles/<hedef>` çağrılır
- **THEN** HTTP status 200 döner
- **AND** `profile.commonFollowers.count` alanı `2` olur
- **AND** `profile.commonFollowers.usernames` alanı `["<can>", "<veli>"]` olur

#### Scenario: AC-common-followers-002 Üçten fazla ortak takipçi
- **GIVEN** `ali`, adları `a`, `B`, `c` ve `d` harfleriyle başlayan dört kullanıcıyı takip eder ve dördü de `hedef` kullanıcısını takip eder
- **WHEN** `ali` token'ı ile `GET /api/profiles/<hedef>` çağrılır
- **THEN** `profile.commonFollowers.count` alanı `4` olur
- **AND** `profile.commonFollowers.usernames` sırasıyla `a`, `B` ve `c` ile başlayan üç addır

#### Scenario: AC-common-followers-003 Ortak takipçi yok
- **GIVEN** `ali`nin takip ettiklerinden hiçbiri `hedef` kullanıcısını takip etmez ve `hedef` kullanıcısının başka bir takipçisi vardır
- **WHEN** `ali` token'ı ile `GET /api/profiles/<hedef>` çağrılır
- **THEN** `profile.commonFollowers.count` alanı `0` olur
- **AND** `profile.commonFollowers.usernames` alanı `[]` olur

#### Scenario: AC-common-followers-004 Oturumsuz ya da geçersiz token
- **GIVEN** `hedef` kullanıcısının takipçileri vardır
- **WHEN** istemci `GET /api/profiles/<hedef>` isteğini önce `Authorization` header'ı olmadan, sonra `Authorization: Token abc.def.ghi` ile gönderir
- **THEN** iki istek de HTTP status 200 döner
- **AND** iki cevapta da `profile.commonFollowers.count` alanı `0` ve `usernames` alanı `[]` olur

#### Scenario: AC-common-followers-005 Kendi profili
- **GIVEN** `ali` ve `veli` birbirini takip eder
- **WHEN** `ali` token'ı ile `GET /api/profiles/<ali>` çağrılır
- **THEN** `profile.commonFollowers.count` alanı `0` olur
- **AND** `profile.commonFollowers.usernames` alanı `[]` olur

#### Scenario: AC-common-followers-006 Takibi bırakan sayılmaz
- **GIVEN** `ali`, `veli` kullanıcısını takip eder ve `veli` `hedef` kullanıcısını takip eder
- **WHEN** `veli` `hedef` kullanıcısını bırakır ve `ali` `hedef` profilini okur
- **THEN** `profile.commonFollowers.count` alanı `0` olur

### Requirement: Ortak takipçilerde engelleme
Sistem, `commonFollowers` içinde token sahibiyle ya da profildeki kullanıcıyla arasında herhangi bir yönde engel olan kişiyi saymamalıdır (MUST NOT). Token sahibi ile profildeki kullanıcı arasında herhangi bir yönde engel varsa `count` 0 ve `usernames` boş olmalıdır (SHALL).

#### Scenario: AC-common-followers-007 Bakanla arasında engel olan kişi
- **GIVEN** `ali`nin takip ettiği `can`, `ece` ve `veli` `hedef` kullanıcısını takip eder
- **AND** sonra `ali` `can` kullanıcısını, `ece` de `ali` kullanıcısını engeller
- **WHEN** `ali` token'ı ile `GET /api/profiles/<hedef>` çağrılır
- **THEN** `profile.commonFollowers.count` alanı `1` olur
- **AND** `profile.commonFollowers.usernames` alanı `["<veli>"]` olur

#### Scenario: AC-common-followers-008 Profil sahibiyle arasında engel olan kişi
- **GIVEN** `ali`nin takip ettiği `can`, `ece` ve `veli` `hedef` kullanıcısını takip eder
- **AND** sonra `hedef` `can` kullanıcısını, `ece` de `hedef` kullanıcısını engeller
- **WHEN** `ali` token'ı ile `GET /api/profiles/<hedef>` çağrılır
- **THEN** `profile.commonFollowers.count` alanı `1` olur
- **AND** `profile.commonFollowers.usernames` alanı `["<veli>"]` olur

#### Scenario: AC-common-followers-009 Bakan ile profil sahibi arasında engel
- **GIVEN** `ali`nin takip ettiği `veli` hem `birinci` hem `ikinci` kullanıcısını takip eder
- **AND** `ali` `birinci` kullanıcısını, `ikinci` de `ali` kullanıcısını engellemiştir
- **WHEN** `ali` token'ı ile iki profil okunur
- **THEN** iki cevapta da `profile.commonFollowers.count` alanı `0` olur
- **AND** iki cevapta da `profile.commonFollowers.usernames` alanı `[]` olur

### Requirement: Profil sayfasında ortak takipçiler
Web uygulaması, ortak takipçi varsa profil sayfasının `.user-info` bölümündeki `.common-followers` öğesinde `Takip ettiklerinizden N kişi takip ediyor: ad1, ad2, ad3` metnini, her ad o profile link olacak biçimde göstermelidir (SHALL). `N` 0 ise öğe bulunmamalıdır (MUST NOT). Engelleme düğmesiyle durum değişince sayfa yenilenmeden güncellenmelidir (MUST).

#### Scenario: AC-common-followers-010 Sayı ve adlar görünür
- **GIVEN** oturumlu `ali`nin takip ettiği dört kullanıcı `hedef` kullanıcısını takip eder
- **WHEN** `ali` `/profile/<hedef>` adresini açar
- **THEN** `.common-followers` metni, alfabetik ilk üç adla `Takip ettiklerinizden 4 kişi takip ediyor: <ad1>, <ad2>, <ad3>` olur
- **AND** dördüncü ad `.common-followers` içinde görünmez

#### Scenario: AC-common-followers-011 Ada tıklayınca profil açılır
- **GIVEN** `ali` `.common-followers` içinde `veli` adını görmektedir
- **WHEN** `veli` adına tıklar
- **THEN** adres `/profile/<veli>` olur
- **AND** `.user-info` içinde `veli` username'i başlık olarak görünür

#### Scenario: AC-common-followers-012 Görünmediği durumlar
- **GIVEN** `veli` `hedef` kullanıcısını takip eder, `ali` de `veli` kullanıcısını takip eder; `veli` `ali` kullanıcısını takip eder
- **WHEN** oturumsuz ziyaretçi `hedef` profilini, `ali` kendi profilini ve ortak takipçisi olmayan bir profili açar
- **THEN** üç sayfada da `.common-followers` öğesi bulunmaz

#### Scenario: AC-common-followers-013 Profil sahibini engellemek satırı kaldırır
- **GIVEN** `ali` `hedef` profilinde `.common-followers` satırını görmektedir
- **WHEN** `Engelle: <hedef>` düğmesine basar
- **THEN** sayfa yenilenmeden `.common-followers` öğesi kaybolur
- **AND** ardından `Engeli kaldır: <hedef>` düğmesine basınca `.common-followers` satırı yeniden görünür

#### Scenario: AC-common-followers-014 Dar ekranda uzun adlar
- **GIVEN** ekran 360 px genişliktedir ve `ali`nin üç ortak takipçisinin adları boşluksuz 40 karakterdir
- **WHEN** `ali` `/profile/<hedef>` adresini açar
- **THEN** `.common-followers` içinde üç ad da görünür
- **AND** sayfa yatay kaydırılamaz
