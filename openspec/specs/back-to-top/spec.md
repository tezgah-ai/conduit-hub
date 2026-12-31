# back-to-top Specification

## Purpose

Makale sayfasında aşağı inen okuyucuyu tek basışla sayfanın başına götüren `Başa dön` düğmesini tanımlar.

## Requirements

### Requirement: Başa dön düğmesi
Web uygulaması, makale sayfasında `Başa dön` adlı düğmeyi yalnızca sayfa bir görünüm yüksekliğinden fazla aşağı kaydırılmışken göstermelidir (SHALL). Düğmeye basılınca sayfa en başa dönmeli, adres değişmemelidir (MUST). Düğme yazdırma görünümünde görünmemelidir (MUST NOT).

#### Scenario: AC-back-to-top-001 Yukarıdayken görünmez
- **GIVEN** uzun gövdeli bir makale vardır ve görünüm 1280x720 px'tir
- **WHEN** ziyaretçi makale sayfasını açar, sonra 600 px aşağı kaydırır
- **THEN** açılışta `Başa dön` düğmesi görünmez
- **AND** 600 px aşağıda `Başa dön` düğmesi görünmez

#### Scenario: AC-back-to-top-002 Aşağıda sağ altta çıkar
- **GIVEN** uzun gövdeli bir makale vardır ve görünüm 1280x720 px'tir
- **WHEN** ziyaretçi makale sayfasını açıp 1500 px aşağı kaydırır
- **THEN** `Başa dön` düğmesi görünüm alanının sağ yarısında ve alt yarısında görünür
- **AND** düğmenin kutusu `.article-content` öğesiyle ve `İşlemler` çubuğuyla kesişmez

#### Scenario: AC-back-to-top-003 Basınca başa döner
- **GIVEN** ziyaretçi `##` başlıklı uzun bir makaleyi adresin sonunda o başlığın `#` parçasıyla açmış ve sayfanın sonuna kaydırmıştır
- **WHEN** `Başa dön` düğmesine basar
- **THEN** sayfanın `scrollY` değeri 0 olur
- **AND** sayfanın adresi değişmez
- **AND** `Başa dön` düğmesi görünmez olur

#### Scenario: AC-back-to-top-004 Elle yukarı çıkınca kaybolur
- **GIVEN** ziyaretçi uzun bir makalede aşağıdadır ve `Başa dön` düğmesi görünmektedir
- **WHEN** sayfayı kendisi en başa kaydırır
- **THEN** `Başa dön` düğmesi görünmez olur

#### Scenario: AC-back-to-top-005 Kaydırılacak yeri az olan sayfa
- **GIVEN** tek cümlelik, yorumsuz bir makale vardır, görünüm 1280x720 px'tir ve sayfa bir görünüm yüksekliğinden az kaydırılabilmektedir
- **WHEN** ziyaretçi sayfanın en sonuna kaydırır
- **THEN** `Başa dön` düğmesi görünmez

#### Scenario: AC-back-to-top-006 Yazdırmada görünmez
- **GIVEN** ziyaretçi uzun bir makalede aşağıdadır ve `Başa dön` düğmesi görünmektedir
- **WHEN** sayfa yazdırma görünümüne (`print` media) geçer
- **THEN** `Başa dön` düğmesi görünmez

### Requirement: Başa dön klavyeyle kullanılır
Web uygulaması, görünen `Başa dön` düğmesini `Tab` ile odaklanabilir ve `Enter` ile `Boşluk` tuşlarıyla basılabilir yapmalıdır (SHALL). Basılınca odak makalenin başlığına geçmelidir (MUST). Görünmeyen düğme odak almamalıdır (MUST NOT).

#### Scenario: AC-back-to-top-007 Klavyeyle başa dönme
- **GIVEN** ziyaretçi uzun bir makalede aşağıdadır ve `Başa dön` düğmesi görünmektedir
- **WHEN** `Tab` tuşuyla düğmeye gelip `Enter` tuşuna basar
- **THEN** sayfanın `scrollY` değeri 0 olur
- **AND** odak `.banner` içindeki makale başlığında olur

#### Scenario: AC-back-to-top-008 Boşluk tuşu
- **GIVEN** uzun bir makalede aşağıdayken `Başa dön` düğmesi klavye odağındadır
- **WHEN** ziyaretçi `Boşluk` tuşuna basar
- **THEN** sayfanın `scrollY` değeri 0 olur

#### Scenario: AC-back-to-top-009 Gizli düğme odak almaz
- **GIVEN** uzun gövdeli bir makalenin sayfası en baştadır
- **WHEN** ziyaretçi `Tab` tuşuna sayfadaki bütün öğeleri dolaşana kadar basar ve her basışta sayfayı en başa geri kaydırır
- **THEN** odak hiçbir basışta `Başa dön` düğmesine gelmez

### Requirement: Telefonda Başa dön alt çubuktadır
Web uygulaması, 1100 px altında `Başa dön` düğmesini `İşlemler` alt çubuğunun içinde, sağ uçta göstermelidir (SHALL). Tek satıra sığmazsa çubuk iki satır olmalıdır (MUST). Düğme görünüp kaybolurken çubuğun yüksekliği ve öteki düğmelerin yeri değişmemelidir (MUST NOT).

#### Scenario: AC-back-to-top-010 Yazının üstünü kapatmaz
- **GIVEN** oturumlu ve yazar olmayan kullanıcı uzun bir makalenin sayfasındadır ve görünüm 360x740 px'tir
- **WHEN** 1500 px aşağı kaydırır
- **THEN** `Başa dön` düğmesinin kutusu `İşlemler` çubuğunun kutusunun içindedir
- **AND** çubuktaki bütün düğmeler görünüm alanının içindedir
- **AND** `Başa dön` en az 44 px yüksekliğindedir
- **AND** çubuktaki her iki düğme arasında yatayda ya da dikeyde en az 8 px boşluk vardır
- **AND** `Başa dön` düğmesinin sağ kenarından daha sağda biten düğme yoktur

#### Scenario: AC-back-to-top-011 Çubuk yerinden oynamaz
- **GIVEN** oturumlu ve yazar olmayan kullanıcı uzun bir makalenin sayfasını 360x740 px görünümde açmıştır
- **WHEN** `Başa dön` düğmesi görünene kadar aşağı kaydırır
- **THEN** `İşlemler` çubuğunun yüksekliği açılıştakiyle aynıdır
- **AND** çubuktaki öteki düğmelerin kutuları açılıştaki yerindedir

#### Scenario: AC-back-to-top-012 Sayfa sonu örtülmez
- **GIVEN** oturumlu ve yazar olmayan kullanıcı uzun bir makalenin sayfasındadır ve görünüm 360x740 px'tir
- **WHEN** sayfanın en sonuna kaydırır
- **THEN** `footer` öğesinin alt kenarı `İşlemler` çubuğunun üst kenarının üstünde ya da hizasındadır
