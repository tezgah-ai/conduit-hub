## MODIFIED Requirements

### Requirement: Editor ile makale yayımlama
Web uygulaması, oturumlu kullanıcıya `/editor` sayfasında `input[name="title"]`, `input[name="description"]`, `textarea[name="body"]`, `input[placeholder="Etiket girin"]` alanlarını ve `Makaleyi Yayımla` butonunu sunmalı, başarılı kayıttan sonra `/article/<slug>` sayfasını açmalıdır (SHALL).

#### Scenario: AC-articles-025 Formdan yayımlama
- **GIVEN** `jake` kullanıcısı `/editor` sayfasındadır
- **WHEN** başlık, açıklama ve gövdeyi doldurup `Makaleyi Yayımla` butonuna basar
- **THEN** adres oluşturulan makalenin `/article/<slug>` adresi olur
- **AND** sayfada makalenin başlığı görünür

### Requirement: Editor'de etiket ekleme ve çıkarma
Web uygulaması, editor'ün etiket alanında Enter'a basıldığında formu göndermeden etiketi `.tag-list` içine eklemeli, etiketteki `.ion-close-round` ikonuna tıklandığında etiketi çıkarmalıdır (SHALL).

#### Scenario: AC-articles-026 Etiket ekleme ve çıkarma
- **GIVEN** kullanıcı `/editor` sayfasında zorunlu alanları doldurmuştur
- **WHEN** etiket alanına sırayla `a` ve `b` yazıp her birinden sonra Enter'a basar, `a` etiketini çıkarır ve `Makaleyi Yayımla` butonuna basar
- **THEN** oluşan makalenin `GET /api/articles/:slug` cevabında `article.tagList` alanı `["b"]` olur

#### Scenario: AC-articles-027 Enter formu göndermez
- **GIVEN** kullanıcı `/editor` sayfasındadır
- **WHEN** etiket alanına `a` yazıp Enter'a basar
- **THEN** `.tag-list` içinde `a` etiketi görünür
- **AND** etiket alanı boşalır
- **AND** adres `/editor` olarak kalır

### Requirement: Editor'de API hataları
Web uygulaması, editor'den gönderilen kaydı API reddettiğinde hataları `.error-messages` listesinde Türkçe göstermeli ve editor sayfasında kalmalıdır (SHALL).

#### Scenario: AC-articles-028 Boş form
- **GIVEN** kullanıcı `/editor` sayfasındadır
- **WHEN** hiçbir alanı doldurmadan `Makaleyi Yayımla` butonuna basar
- **THEN** `.error-messages` listesinde `Başlık boş bırakılamaz` görünür
- **AND** `.error-messages` listesinde `Açıklama boş bırakılamaz` görünür
- **AND** `.error-messages` listesinde `Metin boş bırakılamaz` görünür
- **AND** adres `/editor` olarak kalır

### Requirement: Editor ile makale düzenleme
Web uygulaması, `/editor/:slug` sayfasını yazara makalenin mevcut değerleriyle dolu açmalı, `Makaleyi Yayımla` ile değişiklikleri kaydedip `/article/<slug>` sayfasını açmalıdır (SHALL). Yazar olmayan oturumlu kullanıcı `/article/<slug>` sayfasına yönlendirilmelidir (MUST). Olmayan `slug` için form yerine `Makale bulunamadı` metni gösterilmelidir (MUST).

#### Scenario: AC-articles-029 Düzenleme formu dolu açılır
- **GIVEN** yazarın etiketli bir makalesi vardır
- **WHEN** yazar `/editor/<slug>` adresini açar
- **THEN** `input[name="title"]` değeri makalenin başlığıdır
- **AND** `input[name="description"]` değeri makalenin açıklamasıdır
- **AND** `textarea[name="body"]` değeri makalenin gövdesidir
- **AND** `.tag-list` makalenin etiketlerini gösterir

#### Scenario: AC-articles-030 Düzenlemeyi kaydetme
- **GIVEN** yazar `/editor/<slug>` sayfasındadır
- **WHEN** gövdeyi değiştirip bütün etiketleri çıkarır ve `Makaleyi Yayımla` butonuna basar
- **THEN** adres `/article/<slug>` olur
- **AND** `.article-content` yeni gövdeyi gösterir
- **AND** `GET /api/articles/:slug` cevabında `article.tagList` alanı `[]` olur

#### Scenario: AC-articles-031 Yazar olmayan kullanıcı düzenleme sayfasını açar
- **GIVEN** yazar olmayan bir kullanıcı giriş yapmıştır
- **WHEN** makalenin `/editor/<slug>` adresini açar
- **THEN** adres `/article/<slug>` olur

#### Scenario: AC-articles-032 Olmayan makalenin düzenleme sayfası
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** `/editor/no-such-article` adresini açar
- **THEN** sayfada `Makale bulunamadı` metni görünür
- **AND** sayfada `input[name="title"]` alanı bulunmaz

### Requirement: Editor sayfasına erişim
Web uygulaması, `/editor` ve `/editor/:slug` adreslerini açan oturumsuz ziyaretçiyi `/login` sayfasına yönlendirmelidir (SHALL). Kayıtlı token ile oturum geri yüklenirken yönlendirme yapmamalıdır (MUST NOT). Oturumlu kullanıcının navbar'ında `/editor` adresine giden `Yeni Makale` linki görünmelidir (MUST).

#### Scenario: AC-articles-033 Oturumsuz ziyaretçi yeni makale sayfasını açar
- **GIVEN** `localStorage`'da `jwtToken` yoktur
- **WHEN** ziyaretçi `/editor` adresini açar
- **THEN** adres `/login` olur

#### Scenario: AC-articles-034 Oturumsuz ziyaretçi düzenleme sayfasını açar
- **GIVEN** `localStorage`'da `jwtToken` yoktur ve bir makale vardır
- **WHEN** ziyaretçi `/editor/<slug>` adresini açar
- **THEN** adres `/login` olur

#### Scenario: AC-articles-035 Sayfa yenilemede editor korunur
- **GIVEN** `jake` kullanıcısı `/editor` sayfasındadır
- **WHEN** sayfayı yeniler
- **THEN** adres `/editor` olarak kalır
- **AND** `input[name="title"]` alanı görünür

#### Scenario: AC-articles-036 Navbar'da New Article linki
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** navbar'daki `Yeni Makale` linkine tıklar
- **THEN** adres `/editor` olur

### Requirement: Makale sayfası
Web uygulaması, `/article/:slug` adresinde oturum istemeden `.article-page` içinde makalenin başlığını, yazarını, etiketlerini ve `.article-content` içinde Markdown'dan üretilmiş HTML gövdesini göstermelidir (SHALL). Gövdedeki HTML ve script çalıştırılmamalıdır (MUST NOT). Olmayan `slug` için `Makale bulunamadı` metni gösterilmelidir (MUST).

#### Scenario: AC-articles-037 Markdown gövde
- **GIVEN** gövdesi `## Başlık` satırı ve `**kalın**` metni içeren, `dragons` etiketli bir makale vardır
- **WHEN** oturumsuz ziyaretçi `/article/<slug>` adresini açar
- **THEN** `.article-content` içinde `Başlık` metinli bir `h2` öğesi vardır
- **AND** `.article-content` içinde `kalın` metinli bir `strong` öğesi vardır
- **AND** sayfada makalenin başlığı görünür
- **AND** sayfada yazarın username'i görünür
- **AND** sayfada `dragons` etiketi görünür

#### Scenario: AC-articles-038 Gövdedeki HTML ve script çalışmaz
- **GIVEN** gövdesi `<script>window.__xss = 1</script>` ve `<img src="x" onerror="window.__xss = 2">` içeren bir makale vardır
- **WHEN** `/article/<slug>` adresi açılır
- **THEN** `window.__xss` tanımsız kalır
- **AND** `.article-content` içinde `script` öğesi bulunmaz
- **AND** `.article-content` içinde `onerror` attribute'u taşıyan öğe bulunmaz

#### Scenario: AC-articles-039 javascript linki etkisizdir
- **GIVEN** gövdesi `[tıkla](javascript:window.__xss=3)` olan bir makale vardır
- **WHEN** `/article/<slug>` adresi açılır
- **THEN** `.article-content` içinde `href` değeri `javascript:` ile başlayan link bulunmaz

#### Scenario: AC-articles-040 Olmayan makalenin sayfası
- **GIVEN** `no-such-article` slug'lı bir makale yoktur
- **WHEN** ziyaretçi `/article/no-such-article` adresini açar
- **THEN** sayfada `Makale bulunamadı` metni görünür

### Requirement: Makale sayfasında yazar işlemleri
Web uygulaması, makale sayfasında `Makaleyi Düzenle` linkini ve `Makaleyi Sil` butonunu yalnızca makalenin yazarına göstermelidir (SHALL). `Makaleyi Sil` makaleyi silip ana sayfayı açmalıdır (MUST).

#### Scenario: AC-articles-041 Yazar düzenleme sayfasına gider
- **GIVEN** yazar kendi makalesinin sayfasındadır
- **WHEN** `Makaleyi Düzenle` linkine tıklar
- **THEN** adres `/editor/<slug>` olur

#### Scenario: AC-articles-042 Yazar makaleyi sayfadan siler
- **GIVEN** yazar kendi makalesinin sayfasındadır
- **WHEN** `Makaleyi Sil` butonuna basar
- **THEN** adres `/` olur
- **AND** `GET /api/articles/:slug` 404 döner

#### Scenario: AC-articles-043 Başka kullanıcı yazar işlemlerini görmez
- **GIVEN** yazar olmayan bir kullanıcı giriş yapmıştır
- **WHEN** makalenin `/article/<slug>` sayfasını açar
- **THEN** sayfada `Makaleyi Düzenle` linki bulunmaz
- **AND** sayfada `Makaleyi Sil` butonu bulunmaz

#### Scenario: AC-articles-044 Oturumsuz ziyaretçi yazar işlemlerini görmez
- **GIVEN** `localStorage`'da `jwtToken` yoktur
- **WHEN** ziyaretçi bir makalenin `/article/<slug>` sayfasını açar
- **THEN** sayfada `Makaleyi Düzenle` linki bulunmaz
- **AND** sayfada `Makaleyi Sil` butonu bulunmaz

### Requirement: Uzun gövdeli makale sayfası
Web uygulaması, uzun ya da kötü niyetle hazırlanmış gövdeli bir makalenin sayfasını tarayıcıyı kilitlemeden açmalıdır (SHALL).

#### Scenario: AC-articles-045 Tekrar eden kalın işareti
- **GIVEN** gövdesi `**a ` parçasının 102400 kez tekrarından oluşan (400 KB) bir makale vardır
- **WHEN** oturumsuz ziyaretçi `/article/<slug>` adresini açar ve başlık görününce navbar'daki `Ana Sayfa` linkine tıklar
- **THEN** makalenin başlığı adres açıldıktan sonra 5 saniye içinde görünür
- **AND** adres, `/article/<slug>` açıldıktan sonra 5 saniye içinde `/` olur

#### Scenario: AC-articles-046 Tekrar eden yarım link
- **GIVEN** gövdesi `[a](b` parçasının 81920 kez tekrarından oluşan (400 KB) bir makale vardır
- **WHEN** oturumsuz ziyaretçi `/article/<slug>` adresini açar ve başlık görününce navbar'daki `Ana Sayfa` linkine tıklar
- **THEN** makalenin başlığı adres açıldıktan sonra 5 saniye içinde görünür
- **AND** adres, `/article/<slug>` açıldıktan sonra 5 saniye içinde `/` olur

#### Scenario: AC-articles-047 Çok derin iç içe alıntı
- **GIVEN** gövdesi `> ` parçasının 102400 kez tekrarından oluşan (200 KB) bir makale vardır
- **WHEN** oturumsuz ziyaretçi `/article/<slug>` adresini açar
- **THEN** makalenin başlığı 5 saniye içinde görünür
- **AND** `.article-content` içinde en az bir `blockquote` öğesi vardır

### Requirement: Makale sayfasında okuma süresi
Web uygulaması, makale sayfasında `.article-meta` içindeki `.reading-time` öğesinde tahmini okuma süresini `<N> dk okuma` biçiminde göstermelidir (SHALL). `N`, gövdedeki sözcük sayısının 200'e bölümünün yukarı yuvarlanmışıdır ve en az 1'dir. Sözcük, boşluklarla ayrılan ve en az bir harf ya da rakam içeren parçadır.

#### Scenario: AC-articles-053 Uzun makalenin okuma süresi
- **GIVEN** gövdesi 450 sözcükten oluşan bir makale vardır
- **WHEN** oturumsuz ziyaretçi `/article/<slug>` adresini açar
- **THEN** `.article-meta .reading-time` metni `3 dk okuma` olur

#### Scenario: AC-articles-054 Tam 200 sözcük
- **GIVEN** gövdesi 200 sözcükten oluşan bir makale vardır
- **WHEN** `/article/<slug>` adresi açılır
- **THEN** `.article-meta .reading-time` metni `1 dk okuma` olur

#### Scenario: AC-articles-055 200 sözcüğün bir fazlası
- **GIVEN** gövdesi 201 sözcükten oluşan bir makale vardır
- **WHEN** `/article/<slug>` adresi açılır
- **THEN** `.article-meta .reading-time` metni `2 dk okuma` olur

#### Scenario: AC-articles-056 Markdown işaretleri sözcük sayılmaz
- **GIVEN** gövdesi 200 sözcük ile bunlardan boşlukla ayrılmış `##`, `-` ve `>` işaretlerini içeren bir makale vardır
- **WHEN** `/article/<slug>` adresi açılır
- **THEN** `.article-meta .reading-time` metni `1 dk okuma` olur

#### Scenario: AC-articles-057 Sözcük içermeyen gövde
- **GIVEN** gövdesi `***` olan bir makale vardır
- **WHEN** `/article/<slug>` adresi açılır
- **THEN** `.article-meta .reading-time` metni `1 dk okuma` olur

### Requirement: Web'de güncel makale adresi
Web uygulaması, `/article/:slug` ya da `/editor/:slug` sayfası eski bir `slug` ile açıldığında adresi güncel `slug` ile değiştirmeli, editor'de başlık değiştirilip kaydedildiğinde yeni adresteki makale sayfasını açmalıdır (SHALL).

#### Scenario: AC-articles-066 Eski makale linki
- **GIVEN** bir makalenin başlığı değiştirilmiştir
- **WHEN** oturumsuz ziyaretçi eski `/article/<slug>` adresini açar
- **THEN** sayfada yeni başlık görünür
- **AND** adres güncel `/article/<slug>` olur

#### Scenario: AC-articles-067 Eski düzenleme linki
- **GIVEN** yazarın başlığı değiştirilmiş bir makalesi vardır
- **WHEN** yazar eski `/editor/<slug>` adresini açar
- **THEN** `input[name="title"]` değeri yeni başlıktır
- **AND** adres güncel `/editor/<slug>` olur

#### Scenario: AC-articles-068 Editor'de başlık değiştirme
- **GIVEN** yazar `/editor/<slug>` sayfasındadır
- **WHEN** başlığı daha önce kullanılmamış bir değerle değiştirip `Makaleyi Yayımla` butonuna basar
- **THEN** adres yeni `slug` değerinin `/article/<slug>` adresi olur
- **AND** sayfada yeni başlık görünür
