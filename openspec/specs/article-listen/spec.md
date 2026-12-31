# article-listen Specification

## Purpose

Makaleyi o an okuyamayan kişinin, tarayıcının sesli okuma özelliğiyle yazıyı dinlemesini ve okumayı yönetmesini tanımlar.

## Requirements

### Requirement: Dinle düğmesi
Web uygulaması, tarayıcıda sesli okuma özelliği varsa makale sayfasında gövdenin üstünde `Dinle` düğmesi göstermelidir (SHALL). Özellik yoksa sesli okumaya ait hiçbir düğme görünmemelidir (MUST NOT). Okuma yalnızca düğmeye basılınca başlamalıdır (MUST).

#### Scenario: AC-article-listen-001 Düğme görünür, okuma kendiliğinden başlamaz
- **GIVEN** sesli okuyabilen bir tarayıcı ve yayımlanmış bir makale vardır
- **WHEN** oturumsuz ziyaretçi `/article/<slug>` adresini açar
- **THEN** gövdenin üstünde `Dinle` düğmesi görünür
- **AND** tarayıcıya okunacak hiçbir metin verilmez

#### Scenario: AC-article-listen-002 Sesli okuyamayan tarayıcıda düğme yoktur
- **GIVEN** `speechSynthesis` özelliği olmayan bir tarayıcı vardır
- **WHEN** ziyaretçi yayımlanmış bir makalenin sayfasını açar
- **THEN** sayfada `Dinle` adlı düğme bulunmaz
- **AND** makalenin gövdesi görünür

#### Scenario: AC-article-listen-003 Uyarı ekranında düğme yoktur
- **GIVEN** içerik uyarılı yayımlanmış bir makale vardır
- **WHEN** yazarı olmayan ziyaretçi makale adresini açar
- **THEN** uyarı ekranında `Dinle` düğmesi bulunmaz
- **AND** `Yine de oku` butonuna basınca `Dinle` düğmesi görünür

### Requirement: Okunan metin
`Dinle` düğmesine basılınca web uygulaması önce başlığı, sonra gövde metnini sırayla ve sonuna kadar Türkçe sesle okutmalıdır (SHALL). Kod blokları, satır içi kod, gövdedeki düğme yazıları, resimler ve link adresleri okunmamalıdır (MUST NOT).

#### Scenario: AC-article-listen-004 Başlık ve gövde sırayla okunur
- **GIVEN** gövdesinde bir `##` başlık, bir paragraf, bir liste ve bir tablo olan makalenin sayfası açıktır
- **WHEN** ziyaretçi `Dinle` düğmesine basar
- **THEN** okunan ilk metin makalenin başlığıdır
- **AND** ardından `##` başlığı, paragraf, liste maddeleri ve tablo hücreleri sayfadaki sırayla okunur
- **AND** okumanın dili `tr` ile başlar

#### Scenario: AC-article-listen-005 Kod ve adres okunmaz
- **GIVEN** gövdesinde kod bloğu, cümle içinde satır içi kod, linkli bir sözcük ve alt metinli bir resim olan makalenin sayfası açıktır
- **WHEN** ziyaretçi `Dinle` düğmesine basıp okumanın bitmesini bekler
- **THEN** okunan metinde kod bloğunun ve satır içi kodun içeriği geçmez
- **AND** `Kopyala` sözcüğü, resmin alt metni ve linkin adresi geçmez
- **AND** kodun çevresindeki cümle ve linkin sözcüğü okunur

#### Scenario: AC-article-listen-006 Uzun yazı sonuna kadar okunur
- **GIVEN** gövdesi 5000 karakterden uzun, ilk paragrafı noktasız 600 karakter olan makalenin sayfası açıktır
- **WHEN** ziyaretçi `Dinle` düğmesine basıp okumanın bitmesini bekler
- **THEN** gövdenin ilk ve son sözcüğü dahil bütün sözcükleri sırayla okunur
- **AND** tarayıcıya tek seferde verilen hiçbir metin 200 karakteri aşmaz
- **AND** okuma bitince yeniden yalnızca `Dinle` düğmesi görünür

### Requirement: Duraklatma, sürdürme ve durdurma
Okuma sürerken web uygulaması `Dinle` yerine `Duraklat` ve `Durdur`, duraklatılmışken `Sürdür` ve `Durdur` düğmelerini göstermelidir (SHALL). `Sürdür` yarıda kalan cümlenin başından devam etmeli, `Durdur` okumayı bitirmelidir (MUST).

#### Scenario: AC-article-listen-007 Duraklatma
- **GIVEN** ziyaretçi bir makaleyi dinliyordur
- **WHEN** `Duraklat` düğmesine basar
- **THEN** tarayıcının sesli okuması susar
- **AND** `Sürdür` ve `Durdur` düğmeleri görünür

#### Scenario: AC-article-listen-008 Kaldığı cümleden sürdürme
- **GIVEN** ziyaretçi okumayı gövdenin üçüncü cümlesi okunurken duraklatmıştır
- **WHEN** `Sürdür` düğmesine basar
- **THEN** okuma üçüncü cümlenin başından devam eder
- **AND** başlık ve önceki cümleler yeniden okunmaz
- **AND** `Duraklat` ve `Durdur` düğmeleri görünür

#### Scenario: AC-article-listen-009 Durdurup yeniden dinleme
- **GIVEN** ziyaretçi bir makalenin gövdesini dinliyordur
- **WHEN** `Durdur` düğmesine basar
- **THEN** tarayıcının sesli okuması susar ve yalnızca `Dinle` düğmesi görünür
- **AND** `Dinle` düğmesine yeniden basınca okuma başlıktan başlar

### Requirement: Sayfadan çıkınca susma
Okuma sürerken ya da duraklatılmışken kullanıcı makale sayfasından ayrılırsa web uygulaması okumayı iptal etmelidir (SHALL). Uygulama içi geçiş, sayfayı yenileme ve başka adrese gitme ayrılma sayılır.

#### Scenario: AC-article-listen-010 Uygulama içinde başka sayfaya geçiş
- **GIVEN** ziyaretçi bir makaleyi dinliyordur
- **WHEN** üst menüden ana sayfaya geçer
- **THEN** tarayıcının sesli okuması susar ve kalan cümleler okunmaz

#### Scenario: AC-article-listen-011 Sayfayı yenileme
- **GIVEN** ziyaretçi bir makaleyi dinliyordur
- **WHEN** sayfayı yeniler
- **THEN** ayrılınan sayfanın okuması iptal edilir
- **AND** açılan sayfada yalnızca `Dinle` düğmesi görünür

### Requirement: Okuma başarısız olursa
Tarayıcı okuma sırasında hata bildirirse web uygulaması okumayı bitirmeli, `Sesli okunamadı` yazısını ve `Dinle` düğmesini göstermelidir (SHALL). Kullanıcının duraklatması ya da durdurması hata sayılmamalıdır (MUST NOT).

#### Scenario: AC-article-listen-012 Tarayıcı okuyamaz
- **GIVEN** tarayıcısının sesli okuması hata veren ziyaretçi bir makalenin sayfasındadır
- **WHEN** `Dinle` düğmesine basar
- **THEN** `Sesli okunamadı` yazısı görünür
- **AND** `Dinle` düğmesi yeniden görünür
