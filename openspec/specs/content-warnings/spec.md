# content-warnings Specification

## Purpose

Yazarın hassas yazısına kısa bir içerik uyarısı koyabilmesini ve okuyanın yazıyı açmadan önce bu uyarıyı görmesini sağlar.

## Requirements

### Requirement: Yazıya içerik uyarısı koyma
Sistem, makale oluşturma ve güncellemede isteğe bağlı `article.contentWarning` alanını kabul etmeli ve tek makale ile liste cevaplarında döndürmelidir (SHALL). Kenar boşlukları atılmalı, ardışık boşluk ve satır sonları tek boşluk olmalıdır (MUST). Boş değer ve `null` uyarıyı kaldırmalı, gönderilmeyen alan uyarıyı değiştirmemelidir (MUST).

#### Scenario: AC-content-warnings-001 Uyarılı yazı oluşturma
- **GIVEN** giriş yapmış bir yazar
- **WHEN** `contentWarning` değeri `"  Kayıp ve   yas anlatılıyor "` olan bir makale oluşturur ve `GET /api/articles/<slug>` ister
- **THEN** oluşturma cevabı 201 döner
- **AND** `article.contentWarning` değeri `Kayıp ve yas anlatılıyor` olur

#### Scenario: AC-content-warnings-002 Uyarısız ve boş uyarılı yazı
- **GIVEN** giriş yapmış bir yazar
- **WHEN** biri `contentWarning` alanı olmadan, biri yalnızca boşluktan oluşan değerle iki makale oluşturur
- **THEN** iki cevapta da `article.contentWarning` değeri `null` olur

#### Scenario: AC-content-warnings-003 Gönderilmeyen alan uyarıyı korur
- **GIVEN** yazarın uyarılı bir makalesi
- **WHEN** yalnızca `body` alanıyla `PUT /api/articles/<slug>` gönderir
- **THEN** cevap 200 döner
- **AND** `article.contentWarning` eski uyarıdır

#### Scenario: AC-content-warnings-004 Uyarıyı kaldırma
- **GIVEN** yazarın uyarılı iki makalesi
- **WHEN** birine `contentWarning: null`, ötekine `contentWarning: ""` ile `PUT` gönderir
- **THEN** iki cevap da 200 döner
- **AND** iki cevapta da `article.contentWarning` değeri `null` olur

#### Scenario: AC-content-warnings-005 Uzunluk sınırı
- **GIVEN** yazarın uyarısız bir makalesi
- **WHEN** önce 201 karakterlik, sonra 200 karakterlik `contentWarning` ile `PUT` gönderir
- **THEN** ilk istek 422 ve `{"errors": {"contentWarning": ["is too long (maximum is 200 characters)"]}}` döner
- **AND** ikinci istek 200 döner ve `article.contentWarning` 200 karakterlik metindir

#### Scenario: AC-content-warnings-006 Yanlış tipte değer
- **GIVEN** yazarın uyarılı bir makalesi
- **WHEN** `contentWarning` değeri sayı olan bir `PUT` gönderir
- **THEN** cevap 422 ve `{"errors": {"contentWarning": ["is invalid"]}}` döner
- **AND** `GET /api/articles/<slug>` eski uyarıyı döndürür

#### Scenario: AC-content-warnings-007 Liste cevabında uyarı
- **GIVEN** bir yazarın biri uyarılı, biri uyarısız iki yayımlanmış makalesi
- **WHEN** `GET /api/articles?author=<username>` istenir
- **THEN** uyarılı makalenin `contentWarning` değeri uyarı metnidir
- **AND** öteki makalenin `contentWarning` değeri `null` olur

### Requirement: Yazı kartında uyarı etiketi
Web uygulaması, uyarılı yazının `.article-preview` kartında ve `Sıradaki yazı` alanında `İçerik uyarısı: <uyarı>` yazan `.content-warning-label` öğesini göstermelidir (SHALL). Uyarısız yazıda öğe bulunmamalıdır (MUST NOT).

#### Scenario: AC-content-warnings-008 Listelerde etiket
- **GIVEN** aynı yeni etiketi taşıyan, biri uyarılı biri uyarısız iki yayımlanmış yazı
- **WHEN** ziyaretçi etiket sayfasını ve yazarın profil sayfasını açar
- **THEN** iki sayfada da uyarılı yazının kartında `İçerik uyarısı: <uyarı>` görünür
- **AND** uyarısız yazının kartında `.content-warning-label` bulunmaz

#### Scenario: AC-content-warnings-009 Sıradaki yazıda etiket
- **GIVEN** sıradaki yazısı uyarılı olan yayımlanmış bir yazı
- **WHEN** ziyaretçi yazının sayfasını açar
- **THEN** `.next-article` alanında `İçerik uyarısı: <uyarı>` görünür

### Requirement: Yazıdan önce uyarı ekranı
Web uygulaması, uyarılı yazıyı yazarı olmayan birine açarken önce yalnızca başlığı, yazar adını, uyarıyı ve `Yine de oku` butonunu `.content-warning-gate` içinde göstermelidir (SHALL). Açıklama, gövde, kapak ve yorumlar butona basılmadan görünmemeli, okuma sayılmamalıdır (MUST NOT).

#### Scenario: AC-content-warnings-010 Ziyaretçi önce uyarıyı görür
- **GIVEN** uyarılı ve yorumlu bir yayımlanmış yazı
- **WHEN** ziyaretçi `/article/<slug>` adresini açar
- **THEN** `.content-warning-gate` başlığı, yazar adını, uyarı metnini ve `Yine de oku` butonunu gösterir
- **AND** sayfada yazının açıklaması, gövdesi ve yorumu bulunmaz

#### Scenario: AC-content-warnings-011 Yine de oku
- **GIVEN** uyarı ekranındaki giriş yapmış, yazar olmayan bir okuyucu
- **WHEN** `Yine de oku` butonuna basar
- **THEN** yazının gövdesi görünür
- **AND** gövdenin üstünde `.content-warning-note` öğesi `İçerik uyarısı: <uyarı>` gösterir
- **AND** `.content-warning-gate` kalmaz

#### Scenario: AC-content-warnings-012 Onaylanmadan okuma sayılmaz
- **GIVEN** hiç okunmamış uyarılı bir yazı
- **WHEN** ziyaretçi sayfayı açar ve butona basmadan birkaç saniye bekler
- **THEN** yazarın `GET /api/articles/<slug>/reads` isteğinde `readCount` `0` olur

#### Scenario: AC-content-warnings-013 Uyarısız yazı doğrudan açılır
- **GIVEN** uyarısız bir yayımlanmış yazı
- **WHEN** ziyaretçi sayfasını açar
- **THEN** yazının gövdesi görünür
- **AND** sayfada `.content-warning-gate` ve `.content-warning-note` bulunmaz

### Requirement: Okuma geçmişinde uyarılı yazı
Web uygulaması, `Yine de oku` denmeden uyarılı yazıyı okuma geçmişine yazdırmamalıdır (MUST NOT). `GET /api/user/history` her kaydın `article.contentWarning` alanında uyarı metnini ya da `null` vermelidir (SHALL). `/history` sayfası uyarılı yazının satırında `İçerik uyarısı: <uyarı>` yazan `.content-warning-label` öğesini göstermelidir (MUST).

#### Scenario: AC-content-warnings-023 Onaylanmadan geçmişe yazılmaz
- **GIVEN** okuma geçmişi açık, giriş yapmış yeni bir okuyucu başkasının uyarılı yazısının sayfasını açmıştır
- **WHEN** butona basmadan birkaç saniye bekleyip `GET /api/user/history` çağırır, sonra `Yine de oku` butonuna basıp yeniden çağırır
- **THEN** ilk cevapta `historyCount` `0` olur
- **AND** ikinci cevapta `history` alanında yalnızca bu yazı bulunur

#### Scenario: AC-content-warnings-024 Geçmiş cevabında uyarı
- **GIVEN** yeni bir kullanıcı biri uyarılı, biri uyarısız iki yazı için `POST /api/articles/:slug/reads` çağırmıştır
- **WHEN** `GET /api/user/history` çağırır
- **THEN** uyarılı kaydın `article.contentWarning` değeri uyarı metnidir
- **AND** öteki kaydın `article.contentWarning` değeri `null` olur

#### Scenario: AC-content-warnings-025 Geçmiş sayfasında etiket
- **GIVEN** okuyucunun geçmişinde biri uyarılı, biri uyarısız iki yazı vardır
- **WHEN** `/history` adresini açar
- **THEN** uyarılı yazının satırında `İçerik uyarısı: <uyarı>` görünür
- **AND** uyarısız yazının satırında `.content-warning-label` bulunmaz

### Requirement: Aynı yazıda bir daha sorulmaz
Web uygulaması, `Yine de oku` denen yazıyı aynı tarayıcıda yeniden açınca uyarı ekranını göstermemelidir (SHALL). Başlığın değişmesi yeniden sordurmamalı; uyarı metni değişirse yeniden sorulmalıdır (MUST). Paylaşılan taslakta verilen onay, yazı yayımlandıktan sonra da geçerli olmalıdır (MUST).

#### Scenario: AC-content-warnings-014 Yeniden açınca sorulmaz
- **GIVEN** okuyucu uyarılı bir yazıda `Yine de oku` butonuna basmıştır
- **WHEN** sayfayı yeniler
- **THEN** yazının gövdesi görünür
- **AND** sayfada `.content-warning-gate` bulunmaz

#### Scenario: AC-content-warnings-015 Başlık değişince sorulmaz
- **GIVEN** okuyucu yazıyı onayladıktan sonra yazar başlığı değiştirmiştir
- **WHEN** okuyucu yazıyı yeni adresinden açar
- **THEN** yazının gövdesi uyarı ekranı olmadan görünür

#### Scenario: AC-content-warnings-016 Uyarı değişince yeniden sorulur
- **GIVEN** okuyucu yazıyı onayladıktan sonra yazar uyarı metnini değiştirmiştir
- **WHEN** okuyucu yazıyı yeniden açar
- **THEN** `.content-warning-gate` yeni uyarı metnini gösterir

#### Scenario: AC-content-warnings-017 Onay yalnızca o yazıyadır
- **GIVEN** okuyucu uyarılı bir yazıyı onaylamıştır
- **WHEN** aynı uyarı metnini taşıyan başka bir yazıyı açar
- **THEN** `.content-warning-gate` görünür

#### Scenario: AC-content-warnings-026 Taslaktaki onay yayımdan sonra geçerli
- **GIVEN** okuyucu uyarılı bir taslağı `/draft/<token>` adresinde onaylamış, sonra yazar taslağı uyarıyı değiştirmeden yeni bir başlıkla yayımlamıştır
- **WHEN** okuyucu yazıyı `/article/<slug>` adresinden açar, sonra aynı `/draft/<token>` adresini yeniden açar
- **THEN** iki açılışta da yazının gövdesi görünür
- **AND** iki açılışta da sayfada `.content-warning-gate` bulunmaz

#### Scenario: AC-content-warnings-027 Yayımda uyarı değiştiyse sorulur
- **GIVEN** okuyucu uyarılı bir taslağı `/draft/<token>` adresinde onaylamış, sonra yazar uyarı metnini değiştirip taslağı yayımlamıştır
- **WHEN** okuyucu yazıyı `/article/<slug>` adresinden açar
- **THEN** `.content-warning-gate` yeni uyarı metnini gösterir

### Requirement: Yazara kendi yazısında sorulmaz
Web uygulaması, yazara kendi uyarılı yazısında ve kendi paylaşılan taslağında uyarı ekranı göstermemeli, yazıyı `.content-warning-note` satırıyla birlikte doğrudan açmalıdır (SHALL).

#### Scenario: AC-content-warnings-018 Kendi yazısı
- **GIVEN** giriş yapmış yazarın uyarılı bir yazısı
- **WHEN** yazar sayfasını açar
- **THEN** yazının gövdesi görünür
- **AND** `.content-warning-note` uyarı metnini gösterir
- **AND** sayfada `Yine de oku` butonu bulunmaz

### Requirement: Paylaşılan taslakta uyarı
`GET /api/draft-links/:token` cevabı `article.contentWarning` alanını taşımalıdır (SHALL). Web uygulaması, `/draft/:token` adresinde uyarılı taslağı yazarı olmayan birine, yayımlanmış yazıdaki uyarı ekranı ve `Yine de oku` butonuyla açmalıdır (MUST).

#### Scenario: AC-content-warnings-019 Paylaşım linkiyle açma
- **GIVEN** linki olan uyarılı bir taslak
- **WHEN** ziyaretçi `/draft/<token>` adresini açar
- **THEN** `.content-warning-gate` uyarı metnini gösterir ve taslağın gövdesi bulunmaz
- **AND** `Yine de oku` butonuna basınca gövde görünür

### Requirement: Editörde içerik uyarısı
Web uygulaması, editörde yer tutucusu `İçerik uyarısı (isteğe bağlı)` olan tek satırlık bir alan göstermelidir (SHALL). Düzenlemede alan kayıtlı uyarıyla dolu gelmeli, boşaltıp kaydetmek uyarıyı kaldırmalıdır (MUST).

#### Scenario: AC-content-warnings-020 Editörden uyarı ekleme
- **GIVEN** giriş yapmış yazar yeni makale editöründedir
- **WHEN** zorunlu alanları ve uyarı alanını doldurup makaleyi yayımlar
- **THEN** `GET /api/articles/<slug>` cevabında `contentWarning` yazılan metindir

#### Scenario: AC-content-warnings-021 Editörden kaldırma
- **GIVEN** yazar uyarılı makalesini düzenlemek için açmıştır ve alan uyarıyla doludur
- **WHEN** alanı boşaltıp kaydeder
- **THEN** `GET /api/articles/<slug>` cevabında `contentWarning` `null` olur

#### Scenario: AC-content-warnings-022 Uzun uyarı editörde reddedilir
- **GIVEN** yazar editörde zorunlu alanları doldurmuştur
- **WHEN** 201 karakterlik bir uyarıyla yayımlamayı dener
- **THEN** `.error-messages` listesinde `İçerik uyarısı en fazla 200 karakter olabilir` görünür
- **AND** adres editörde kalır
