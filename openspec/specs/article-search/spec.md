# article-search Specification

## Purpose

Ziyaretçilerin yayımlanmış makaleleri API ve ana sayfadaki arama kutusu üzerinden metinle arayıp bulmasını tanımlar.

## Requirements

### Requirement: Makalelerde metin araması
Sistem, `GET /api/articles` isteğindeki `q` parametresiyle yalnızca aranan kelimeleri içeren yayımlanmış makaleleri döndürmelidir (SHALL). `q` boşluklardan kelimelere ayrılır; her kelime başlık, açıklama, gövde ya da etiketlerden en az birinde büyük/küçük harfe bakılmadan, metin parçası olarak geçmelidir (MUST). Sonuçlar en yeniden eskiye sıralanmalıdır (MUST).

#### Scenario: AC-article-search-001 Başlık, açıklama ve gövdede arama
- **GIVEN** yeni bir kullanıcı sırayla dört makale yayımlamıştır: benzersiz `u` kelimesi `A`'nın yalnızca başlığında, `B`'nin yalnızca açıklamasında, `C`'nin yalnızca gövdesinde vardır, `D`'de yoktur
- **WHEN** istemci `GET /api/articles?q=<u>` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 200 döner
- **AND** `articles` alanındaki makaleler sırasıyla `C`, `B`, `A` olur
- **AND** `articlesCount` alanı `3` olur

#### Scenario: AC-article-search-002 Etikette parça eşleşmesi
- **GIVEN** benzersiz `u` metni yalnızca bir makalenin `x<u>y` etiketinde geçer
- **WHEN** istemci `GET /api/articles?q=<u>` çağırır
- **THEN** `articles` alanında yalnızca o makale döner

#### Scenario: AC-article-search-003 Büyük/küçük harf fark etmez
- **GIVEN** başlığında küçük harfli benzersiz `u` kelimesi olan bir makale vardır
- **WHEN** istemci `q` değeri olarak `u`'nun büyük harfli halini gönderir
- **THEN** `articles` alanında o makale döner

#### Scenario: AC-article-search-004 Bütün kelimeler aranır
- **GIVEN** `A` makalesinin başlığında benzersiz `u1`, gövdesinde benzersiz `u2` kelimesi vardır, `B` makalesinde yalnızca `u1` vardır
- **WHEN** istemci `GET /api/articles?q=<u2> <u1>` çağırır (değer URL kodlanmıştır)
- **THEN** `articles` alanında yalnızca `A` döner
- **AND** `articlesCount` alanı `1` olur

#### Scenario: AC-article-search-005 Özel karakterler düz metindir
- **GIVEN** yeni bir kullanıcının `A` makalesinin başlığında `50%_` metni, `B` makalesinin başlığında `50ab` metni vardır
- **WHEN** istemci `GET /api/articles?author=<username>&q=50%_` çağırır (değer URL kodlanmıştır)
- **THEN** `articles` alanında yalnızca `A` döner

#### Scenario: AC-article-search-006 Taslaklar aramada çıkmaz
- **GIVEN** bir kullanıcının benzersiz `u` kelimesini içeren tek makalesi taslaktır
- **WHEN** yazar kendi token'ı ile `GET /api/articles?q=<u>` çağırır
- **THEN** gövde `{"articles": [], "articlesCount": 0}` olur

### Requirement: Aramanın süzgeç ve sayfalamayla kullanımı
Sistem, `q` ile birlikte gönderilen `tag`, `author` ve `favorited` süzgeçlerinin hepsine uyan makaleleri döndürmelidir (SHALL). `limit` ve `offset` arama sonucuna uygulanmalı, `articlesCount` sayfalamadan bağımsız toplam eşleşme sayısı olmalıdır (MUST).

#### Scenario: AC-article-search-007 Yazar süzgeci ve sayfalama ile arama
- **GIVEN** benzersiz `u` kelimesi ilk kullanıcının sırayla yayımlanmış `A` ve `B` makalelerinde ve ikinci kullanıcının bir makalesinde vardır
- **WHEN** istemci `GET /api/articles?q=<u>&author=<ilk kullanıcı>&limit=1&offset=1` çağırır
- **THEN** `articles` alanındaki tek makale `A` olur
- **AND** `articlesCount` alanı `2` olur

### Requirement: Arama metninin sınırları
Sistem, `q` değerinin baştaki ve sondaki boşluklarını yok saymalı, boş kalan `q` değerini hiç gönderilmemiş saymalıdır (SHALL). Kalan metin 100 karakterden uzunsa 422 dönmelidir (MUST). NUL karakteri içeren `q` hiçbir makaleyle eşleşmemelidir (MUST).

#### Scenario: AC-article-search-008 Boşluktan oluşan arama süzmez
- **GIVEN** yeni bir kullanıcının 2 makalesi vardır
- **WHEN** istemci `GET /api/articles?author=<username>&q=%20%20%20` çağırır
- **THEN** `articlesCount` alanı `2` olur

#### Scenario: AC-article-search-009 Uzunluk sınırı
- **GIVEN** API çalışıyor
- **WHEN** istemci `q` değeri 101 adet `a` karakteri olan `GET /api/articles` isteği gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"q": ["is too long (maximum is 100 characters)"]}}` olur
- **AND** aynı istek 100 adet `a` karakteriyle 200 döner

#### Scenario: AC-article-search-010 NUL karakteri
- **GIVEN** API çalışıyor
- **WHEN** istemci `GET /api/articles?q=%00` çağırır
- **THEN** HTTP status 200 döner
- **AND** gövde `{"articles": [], "articlesCount": 0}` olur

### Requirement: Ana sayfada arama kutusu
Web uygulaması, `/` adresinde oturum istemeden `.search-form` içinde `input[name="q"]` arama kutusu göstermelidir (SHALL). Kutuya yazıldıkça, Enter'a basmadan, `Global Feed` içinde arama sonuçları gösterilmeli ve adres `/?q=<metin>` olmalıdır (MUST). Kutu boşaltılınca bütün makaleler geri gelmelidir (MUST).

#### Scenario: AC-article-search-011 Yazınca sonuçlar çıkar
- **GIVEN** yalnızca birinin başlığında benzersiz `u` kelimesi bulunan iki makale vardır ve oturumsuz ziyaretçi `/` sayfasındadır
- **WHEN** `.search-form` içindeki `input[name="q"]` kutusuna `u` yazar
- **THEN** sayfada yalnızca `u` içeren makalenin `.article-preview` kartı görünür
- **AND** adres `/?q=<u>` olur
- **AND** `Global Feed` linki `active` class'ını taşır
- **AND** kutunun `maxlength` değeri `100` olur

#### Scenario: AC-article-search-012 Kutuyu boşaltmak listeyi geri getirir
- **GIVEN** ziyaretçi `/?q=no-match-<benzersiz>` sayfasındadır ve en az bir yayımlanmış makale vardır
- **WHEN** arama kutusunu boşaltır
- **THEN** adres `/` olur
- **AND** sayfada `.article-preview` kartları görünür

#### Scenario: AC-article-search-013 Arama adresi doğrudan açılır
- **GIVEN** başlığında benzersiz `u` kelimesi olan bir makale vardır
- **WHEN** ziyaretçi `/?q=<u>` adresini açar
- **THEN** `input[name="q"]` kutusunun değeri `u` olur
- **AND** sayfada yalnızca o makalenin kartı görünür

#### Scenario: AC-article-search-014 Sonuç yok
- **GIVEN** `no-match-<benzersiz>` metnini içeren makale yoktur
- **WHEN** ziyaretçi arama kutusuna bu metni yazar
- **THEN** `.empty-feed-message` görünür
- **AND** sayfada `.article-preview` öğesi bulunmaz

#### Scenario: AC-article-search-015 Your Feed sekmesinden arama
- **GIVEN** oturumlu kullanıcı `/?feed=following` sayfasındadır ve takip etmediği bir yazarın başlığında benzersiz `u` kelimesi olan makalesi vardır
- **WHEN** arama kutusuna `u` yazar
- **THEN** sayfada o makalenin kartı görünür
- **AND** `Global Feed` linki `active` class'ını taşır

#### Scenario: AC-article-search-016 Global Feed linki aramayı temizler
- **GIVEN** ziyaretçi `/?q=no-match-<benzersiz>` sayfasındadır
- **WHEN** `Global Feed` linkine tıklar
- **THEN** adres `/` olur
- **AND** `input[name="q"]` kutusu boş olur

### Requirement: Arama sonuçlarında sayfalama
Web uygulaması, arama sonuçlarını ana sayfadaki sayfalama kurallarıyla göstermeli ve sayfa değiştirirken arama metnini korumalıdır (SHALL). Arama metni değiştiğinde ilk sayfa gösterilmelidir (MUST).

#### Scenario: AC-article-search-017 Sayfa değiştirince arama korunur
- **GIVEN** benzersiz `u` kelimesini içeren 51 makale vardır ve ziyaretçi `/?q=<u>` sayfasındadır
- **WHEN** `.pagination` içinde `2` düğmesine tıklar
- **THEN** adres `/?q=<u>&page=2` olur
- **AND** sayfada yalnızca en eski eşleşen makalenin kartı görünür

#### Scenario: AC-article-search-018 Arama değişince ilk sayfaya dönülür
- **GIVEN** benzersiz `u` kelimesini içeren 51 makale vardır, en yenisinin başlığında benzersiz `v` kelimesi de vardır ve ziyaretçi `/?q=<u>&page=2` sayfasındadır
- **WHEN** arama kutusundaki metni `v` ile değiştirir
- **THEN** adres `/?q=<v>` olur
- **AND** sayfada `v` içeren makalenin kartı görünür
