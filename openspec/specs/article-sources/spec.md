# article-sources Specification

## Purpose

Yazarın yazısına, yazarken yararlandığı yerleri ad ve adresiyle sıralı bir kaynak listesi olarak eklemesini ve okuyucunun bu listeyi yazının altında görmesini tanımlar.

## Requirements

### Requirement: Kaynakların kaydedilmesi
Sistem, makale oluşturma ve güncellemede `article.sources` listesini (`name`, `url` çiftleri) gönderilen sırayla saklamalı ve tek makale cevaplarında `article.sources` olarak döndürmelidir (SHALL). Kaynağı olmayan makalede değer boş liste olmalıdır (MUST). Güncellemede alan gönderilmezse liste değişmemeli, boş liste bütün kaynakları kaldırmalıdır (MUST).

#### Scenario: AC-article-sources-001 Kaynaklı makale oluşturma
- **GIVEN** giriş yapmış bir yazar vardır
- **WHEN** yazar `POST /api/articles` isteğini iki kaynaklı `article.sources` listesiyle gönderir ve makaleyi `GET /api/articles/<slug>` ile okur
- **THEN** HTTP status sırasıyla 201 ve 200 döner
- **AND** iki cevapta da `article.sources` gönderilen `name` ve `url` değerlerini gönderilen sırayla içerir

#### Scenario: AC-article-sources-002 Kaynaksız makale
- **GIVEN** giriş yapmış bir yazar vardır
- **WHEN** yazar `sources` alanı olmadan bir makale oluşturur ve okur
- **THEN** `article.sources` boş bir dizidir

#### Scenario: AC-article-sources-003 Sırayı değiştirme
- **GIVEN** yazarın `A`, `B`, `C` sırasında üç kaynaklı bir makalesi vardır
- **WHEN** yazar `PUT /api/articles/<slug>` ile aynı kaynakları `C`, `A`, `B` sırasında gönderir
- **THEN** HTTP status 200 döner
- **AND** `GET /api/articles/<slug>` cevabında kaynaklar `C`, `A`, `B` sırasındadır

#### Scenario: AC-article-sources-004 Alan gönderilmeyen güncelleme
- **GIVEN** yazarın iki kaynaklı bir makalesi vardır
- **WHEN** yazar `PUT /api/articles/<slug>` ile yalnızca `description` gönderir
- **THEN** cevaptaki `article.sources` iki kaynağı aynı sırayla içerir

#### Scenario: AC-article-sources-005 Kaynakları kaldırma
- **GIVEN** yazarın iki kaynaklı bir makalesi vardır
- **WHEN** yazar `PUT /api/articles/<slug>` ile `sources` değerini `[]` gönderir
- **THEN** `GET /api/articles/<slug>` cevabında `article.sources` boş bir dizidir

### Requirement: Kaynak sayısı ve alanlarının sınırları
Sistem en çok 10 kaynak kabul etmelidir (SHALL). `name` ve `url` kenar boşluğu atılarak saklanmalı, boş olmamalı; `name` en çok 200, `url` en çok 2000 karakter olmalı; `url` `http://` ya da `https://` ile başlayan, boşluksuz bir adres olmalıdır (MUST). Geçersiz istek 422 almalı, hiçbir şey kaydetmemeli ya da değiştirmemelidir (MUST).

#### Scenario: AC-article-sources-006 On kaynak sınırı
- **GIVEN** yazarın bir kaynaklı bir makalesi vardır
- **WHEN** yazar `PUT /api/articles/<slug>` isteğini önce 11, sonra 10 kaynakla gönderir
- **THEN** ilk istek 422 ve `{"errors": {"sources": ["can't have more than 10 items"]}}` döner
- **AND** ikinci istek 200 döner ve `article.sources` 10 kaynak içerir

#### Scenario: AC-article-sources-007 Eksik ya da boş alan
- **GIVEN** yazarın kaynaksız bir makalesi vardır
- **WHEN** yazar `name` değeri yalnızca boşluk olan bir kaynakla ve `url` alanı olmayan bir kaynakla iki ayrı `PUT /api/articles/<slug>` isteği gönderir
- **THEN** ilk istek 422 ve `{"errors": {"sourceName": ["can't be blank"]}}` döner
- **AND** ikinci istek 422 ve `{"errors": {"sourceUrl": ["can't be blank"]}}` döner
- **AND** makalenin `sources` değeri boş dizi olarak kalır

#### Scenario: AC-article-sources-008 Web adresi olmayan url
- **GIVEN** giriş yapmış bir yazar vardır
- **WHEN** yazar `url` değeri sırasıyla `javascript:alert(1)`, `example.com` ve `https://example.com/a b` olan kaynaklarla `POST /api/articles` gönderir
- **THEN** üç istek de 422 ve `{"errors": {"sourceUrl": ["is invalid"]}}` döner

#### Scenario: AC-article-sources-009 Uzunluk sınırları
- **GIVEN** giriş yapmış bir yazar vardır
- **WHEN** yazar 201 karakterlik `name` ile, 2001 karakterlik `url` ile ve 200 karakterlik `name` ile 2000 karakterlik `url` taşıyan kaynakla üç `POST /api/articles` isteği gönderir
- **THEN** ilk istek 422 ve `{"errors": {"sourceName": ["is too long (maximum is 200 characters)"]}}` döner
- **AND** ikinci istek 422 ve `{"errors": {"sourceUrl": ["is too long (maximum is 2000 characters)"]}}` döner
- **AND** üçüncü istek 201 döner

#### Scenario: AC-article-sources-010 Yanlış tipte değer
- **GIVEN** yazarın bir makalesi vardır
- **WHEN** yazar `sources` değeri sırasıyla `"x"`, `null` ve `[1]` olan üç `PUT /api/articles/<slug>` isteği gönderir
- **THEN** üç istek de 422 ve `{"errors": {"sources": ["is invalid"]}}` döner

#### Scenario: AC-article-sources-011 Kenar boşluğu atılır
- **GIVEN** giriş yapmış bir yazar vardır
- **WHEN** yazar `name` değeri `  Vikipedi  `, `url` değeri `  https://tr.wikipedia.org/  ` olan bir kaynakla makale oluşturur
- **THEN** `article.sources[0].name` değeri `Vikipedi` olur
- **AND** `article.sources[0].url` değeri `https://tr.wikipedia.org/` olur

### Requirement: Kaynaklar eski sürümlere girmez
Yalnızca kaynakları değiştiren güncelleme eski sürüm oluşturmamalıdır (MUST NOT). Eski bir sürüme dönmek makalenin şimdiki kaynak listesini değiştirmemelidir (MUST NOT).

#### Scenario: AC-article-sources-012 Sürümler ve kaynaklar
- **GIVEN** yazarın yeni bir makalesi vardır
- **WHEN** yazar önce yalnızca `sources`, sonra yalnızca gövdeyi değiştirir ve oluşan eski sürüme döner
- **THEN** ilk değişiklikten sonra `GET /api/articles/<slug>/versions` cevabında `versionsCount` `0` olur
- **AND** sürüme dönüş cevabındaki `article.sources` ilk değişiklikte gönderilen listedir

### Requirement: Paylaşılan taslakta kaynaklar
`GET /api/draft-links/:token` cevabı ve `/draft/:token` sayfası taslağın kaynaklarını sırasıyla içermelidir (SHALL).

#### Scenario: AC-article-sources-013 Linkle okunan taslağın kaynakları
- **GIVEN** iki kaynaklı, paylaşım linki olan bir taslak vardır
- **WHEN** ziyaretçi `GET /api/draft-links/<token>` çağırır ve `/draft/<token>` adresini açar
- **THEN** cevaptaki `article.sources` iki kaynağı sırasıyla içerir
- **AND** sayfada `Kaynaklar` başlığı altında iki kaynak aynı sırayla görünür

### Requirement: Makale sayfasında kaynak listesi
Web uygulaması, kaynağı olan makalede gövdenin altında `Kaynaklar` başlığıyla numaralı bir liste göstermeli; her öğede kaynağın adı ve adresine giden link olarak adresi bulunmalıdır (SHALL). Kaynağı olmayan makalede başlık da liste de gösterilmemelidir (MUST NOT).

#### Scenario: AC-article-sources-014 Numaralı liste
- **GIVEN** iki kaynaklı yayımlanmış bir makale vardır
- **WHEN** ziyaretçi makalenin sayfasını açar
- **THEN** gövdenin altında `Kaynaklar` başlıklı numaralı bir listede iki kaynağın adı kayıtlı sırayla görünür
- **AND** her öğedeki linkin metni ve `href` değeri o kaynağın adresidir

#### Scenario: AC-article-sources-015 Kaynak yoksa bölüm yoktur
- **GIVEN** kaynaksız yayımlanmış bir makale vardır
- **WHEN** ziyaretçi makalenin sayfasını açar
- **THEN** sayfada `Kaynaklar` metinli bir başlık bulunmaz

#### Scenario: AC-article-sources-024 Telefonda uzun adres
- **GIVEN** bir kaynağının adı ve adresi 100 karakterlik boşluksuz metin içeren yayımlanmış bir makale vardır
- **WHEN** ziyaretçi makalenin sayfasını 360 piksel genişliğinde açar
- **THEN** sayfa yatay olarak kaymaz

### Requirement: Editörde kaynak ekleme ve sıralama
Editör `Kaynak ekle` butonuyla `Kaynak adı` ve `Kaynak adresi` alanlı satır eklemeli; her satırda `Yukarı taşı`, `Aşağı taşı` ve `Kaynağı sil` butonları bulunmalıdır (SHALL). 10 satırda `Kaynak ekle` devre dışı olmalıdır (MUST). İki alanı da boş satır kaydedilmemeli; reddedilen kayıtta hata Türkçe gösterilip yazılanlar korunmalıdır (MUST).

#### Scenario: AC-article-sources-016 Editörden ekleme
- **GIVEN** yazar yeni makale editörünü doldurmuştur
- **WHEN** `Kaynak ekle` ile iki kaynak girer ve `Makaleyi Yayımla` butonuna basar
- **THEN** açılan makale sayfasında `Kaynaklar` listesi iki kaynağı girilen sırayla gösterir

#### Scenario: AC-article-sources-017 Editörden sıralama
- **GIVEN** yazar `A` ve `B` kaynaklı makalesinin editörünü açmıştır
- **WHEN** ikinci satırda `Yukarı taşı` butonuna basar ve makaleyi yayımlar
- **THEN** makale sayfasında kaynaklar `B`, `A` sırasındadır

#### Scenario: AC-article-sources-018 Editörden silme
- **GIVEN** yazar tek kaynaklı makalesinin editörünü açmıştır
- **WHEN** `Kaynağı sil` butonuna basar ve makaleyi yayımlar
- **THEN** makale sayfasında `Kaynaklar` başlığı bulunmaz

#### Scenario: AC-article-sources-019 Onuncu satırdan sonrası
- **GIVEN** yazar editörde dokuz kaynak satırı eklemiştir
- **WHEN** `Kaynak ekle` butonuna bir kez daha basar
- **THEN** editörde on kaynak satırı bulunur
- **AND** `Kaynak ekle` butonu devre dışıdır

#### Scenario: AC-article-sources-020 Boş ve yarım satır
- **GIVEN** yazar editörde bir boş satır ve yalnızca adı yazılmış bir satır eklemiştir
- **WHEN** `Makaleyi Yayımla` butonuna basar, sonra yarım satırın adresini doldurup yeniden basar
- **THEN** ilk basışta `Kaynak adresi boş bırakılamaz` metni görünür ve yazılan ad alanda kalır
- **AND** ikinci basıştan sonra makale sayfasındaki listede yalnızca bir kaynak bulunur

### Requirement: Kaynaklar editör kopyasında ve önizlemede
Editörün tarayıcıda sakladığı kopya kaynak satırlarını sırasıyla içermeli, yalnızca kaynakların değişmesi de kopya oluşturmalıdır (SHALL). Önizleme, adı ve adresi dolu satırları makale sayfasındaki görünümle göstermelidir (MUST).

#### Scenario: AC-article-sources-021 Kopyadan geri getirme
- **GIVEN** yazar yeni makale editöründe yalnızca bir kaynak girmiş ve kaydetmeden başka sayfaya geçmiştir
- **WHEN** editöre döner ve `Geri getir` butonuna basar
- **THEN** `Kaynak adı` ve `Kaynak adresi` alanları girilen değerleri gösterir

#### Scenario: AC-article-sources-022 Önizlemede kaynaklar
- **GIVEN** yazar editörde iki kaynak girmiştir
- **WHEN** `Önizle` butonuna basar
- **THEN** `.editor-preview` alanında `Kaynaklar` listesi iki kaynağı girilen sırayla gösterir
