# article-highlights Specification

## Purpose

Giriş yapmış kullanıcının bir yazıdan seçtiği cümleleri yalnızca kendisinin göreceği biçimde saklamasını, yazıda işaretli görmesini ve kaldırmasını tanımlar.

## Requirements

### Requirement: Cümle saklama ve kaldırma
Sistem, giriş yapmış kullanıcının yayımlanmış makaleden sakladığı cümleleri `/api/articles/:slug/highlights` adresinde `POST` ile kaydetmeli, `GET` ile saklanma sırasıyla listelemeli, `DELETE .../:id` ile kaldırmalıdır (SHALL). Aynı `text` ve `occurrence` ikinci kayıt oluşturmamalıdır (MUST NOT).

#### Scenario: AC-article-highlights-001 Cümle saklanır ve listelenir
- **GIVEN** yeni bir kullanıcı ve yayımlanmış bir makale vardır
- **WHEN** kullanıcı `{"highlight": {"text": "Birinci cümle.", "occurrence": 0}}` gövdesiyle `POST` isteği gönderir
- **THEN** HTTP status 201 döner
- **AND** gövdedeki `highlight` nesnesinde bir `id`, `text` değeri `Birinci cümle.` ve `occurrence` değeri `0` bulunur
- **AND** sonraki `GET` cevabının `highlights` alanında yalnızca bu öğe vardır

#### Scenario: AC-article-highlights-002 Aynı cümle ikinci kez saklanmaz
- **GIVEN** kullanıcı bir cümleyi saklamıştır
- **WHEN** aynı gövdeyle `POST` isteğini yeniden gönderir
- **THEN** HTTP status 200 ve ilk kaydın `id` değeri döner
- **AND** `GET` cevabının `highlights` alanında tek öğe bulunur

#### Scenario: AC-article-highlights-003 Kaldırma tekrarlanabilir
- **GIVEN** kullanıcının makalede saklanan tek cümlesi vardır
- **WHEN** kullanıcı o kaydın `DELETE` isteğini iki kez gönderir
- **THEN** iki cevapta da HTTP status 204 döner
- **AND** `GET` cevabı `{"highlights": []}` olur

### Requirement: Saklanan cümle yalnızca sahibine aittir
Sistem, bir kullanıcının sakladığı cümleleri makalenin yazarı dahil başka hiç kimseye döndürmemeli ve sildirmemelidir (MUST NOT). Token'sız ya da geçersiz token'lı istek 401 almalıdır (SHALL).

#### Scenario: AC-article-highlights-004 Yazar ve başkası göremez, kaldıramaz
- **GIVEN** `ali` kullanıcısı `veli` kullanıcısının makalesinden bir cümle saklamıştır
- **WHEN** `veli` aynı makalenin listesini ister ve `ali` kullanıcısının kaydının `id` değeriyle `DELETE` gönderir
- **THEN** `veli` kullanıcısının `GET` cevabı `{"highlights": []}` olur
- **AND** `DELETE` cevabında HTTP status 204 döner
- **AND** `ali` kullanıcısının `GET` cevabında cümle durur

#### Scenario: AC-article-highlights-005 Oturumsuz istek
- **GIVEN** yayımlanmış bir makale vardır
- **WHEN** istemci `GET`, `POST` ve `DELETE` isteklerini `Authorization` header'ı olmadan gönderir
- **THEN** üç cevapta da HTTP status 401 döner
- **AND** her gövde `{"errors": {"token": ["is missing"]}}` olur

### Requirement: Saklanan cümlenin sınırları
Sistem, `text` eksik ya da yalnızca boşluksa, string değilse, NUL karakteri içeriyorsa ya da 1000 karakterden uzunsa; `occurrence` 0 ile 1000000 arasında tam sayı değilse 422 döndürmelidir (SHALL). Bir kullanıcı bir makalede en çok 100 cümle saklayabilmelidir (MUST).

#### Scenario: AC-article-highlights-006 Boş ve yanlış tipte metin
- **GIVEN** kullanıcı ve yayımlanmış bir makale vardır
- **WHEN** kullanıcı önce `{}`, sonra yalnızca boşluktan oluşan `text`, sonra `text` değeri `5` olan `POST` isteği gönderir
- **THEN** ilk iki cevap 422 `{"errors": {"text": ["can't be blank"]}}` olur
- **AND** üçüncü cevap 422 `{"errors": {"text": ["is invalid"]}}` olur

#### Scenario: AC-article-highlights-007 Uzunluk sınırı
- **GIVEN** kullanıcı ve yayımlanmış bir makale vardır
- **WHEN** kullanıcı önce 1000, sonra 1001 karakterlik `text` ile `POST` isteği gönderir
- **THEN** ilk cevapta HTTP status 201 döner
- **AND** ikinci cevap 422 `{"errors": {"text": ["is too long (maximum is 1000 characters)"]}}` olur

#### Scenario: AC-article-highlights-008 NUL karakteri ve geçersiz sıra
- **GIVEN** kullanıcı ve yayımlanmış bir makale vardır
- **WHEN** kullanıcı önce NUL karakteri içeren `text`, sonra `occurrence` değeri `-1` olan `POST` isteği gönderir
- **THEN** ilk cevap 422 `{"errors": {"text": ["is invalid"]}}` olur
- **AND** ikinci cevap 422 `{"errors": {"occurrence": ["is invalid"]}}` olur

#### Scenario: AC-article-highlights-009 Yazı başına cümle sınırı
- **GIVEN** kullanıcı bir makalede 100 farklı cümle saklamıştır
- **WHEN** 101. farklı cümle için `POST` isteği gönderir
- **THEN** HTTP status 422 ve `{"errors": {"highlights": ["limit reached"]}}` döner
- **AND** `GET` cevabının `highlights` alanında 100 öğe bulunur

### Requirement: Saklanan cümle makale değişse de korunur
Makale güncellendiğinde, cümle gövdeden çıkarılsa bile kayıt korunmalıdır (MUST). Taslak, silinmiş ya da olmayan makalenin adresi 404 `{"errors": {"article": ["not found"]}}` döndürmelidir (SHALL). Silinen makale geri getirilince kayıtlar korunmuş olmalıdır (MUST).

#### Scenario: AC-article-highlights-010 Taslak ve olmayan makale
- **GIVEN** yazarın bir taslağı vardır
- **WHEN** yazar taslağın ve olmayan bir `slug` değerinin adresine geçerli gövdeyle `POST` gönderir
- **THEN** iki cevapta da HTTP status 404 döner
- **AND** her gövde `{"errors": {"article": ["not found"]}}` olur

#### Scenario: AC-article-highlights-011 Gövde ve başlık değişince kayıt durur
- **GIVEN** kullanıcı bir makaleden bir cümle saklamıştır
- **WHEN** yazar makalenin başlığını ve o cümleyi içermeyen yeni gövdesini kaydeder
- **THEN** yeni `slug` adresindeki `GET` cevabında cümle aynı `text` değeriyle döner

#### Scenario: AC-article-highlights-012 Geri getirilen yazıda kayıt durur
- **GIVEN** kullanıcının cümle sakladığı makaleyi yazarı silmiştir ve liste adresi 404 döner
- **WHEN** yazar makaleyi geri getirir
- **THEN** kullanıcının `GET` cevabında cümle bulunur

### Requirement: Yazıda seçip saklama
Web uygulaması, giriş yapmış kullanıcı yayımlanmış makalenin gövdesinde (`.article-content`) metin seçince `Sakla` butonu göstermeli; basılınca seçilen yeri `mark.highlight` ile işaretlemelidir (SHALL). Gövde dışındaki seçimde ve ziyaretçide buton bulunmamalıdır (MUST NOT).

#### Scenario: AC-article-highlights-013 Cümle saklanır ve işaretli görünür
- **GIVEN** giriş yapmış kullanıcı yayımlanmış bir makalenin sayfasındadır
- **WHEN** gövdede bir cümleyi seçip `Sakla` butonuna basar
- **THEN** cümle `mark.highlight` ile işaretli görünür
- **AND** `.article-highlights` içinde `Sakladığım cümleler` başlığı ve cümle görünür
- **AND** sayfa yenilenince cümle yine işaretlidir

#### Scenario: AC-article-highlights-014 Gövde dışı ve ziyaretçi
- **GIVEN** `ali` bir makalede cümle saklamıştır
- **WHEN** `ali` makale başlığını seçer, sonra aynı sayfayı ziyaretçi açıp gövdede metin seçer
- **THEN** iki durumda da `Sakla` butonu görünmez
- **AND** ziyaretçinin sayfasında `mark.highlight` ve `.article-highlights` yoktur

#### Scenario: AC-article-highlights-015 Biçimli ve iki paragrafa yayılan seçim
- **GIVEN** gövdede içinde kalın sözcük olan bir paragraf ve ardından ikinci bir paragraf vardır
- **WHEN** kullanıcı ilk paragraftan ikinciye uzanan, kalın sözcüğü kapsayan metni seçip saklar ve sayfayı yeniler
- **THEN** seçilen metnin tamamı `mark.highlight` öğeleriyle işaretlidir
- **AND** seçim dışındaki metin işaretli değildir

#### Scenario: AC-article-highlights-016 Tekrarlanan cümlede seçilen yer işaretlenir
- **GIVEN** gövdede aynı cümle iki ayrı paragrafta geçer
- **WHEN** kullanıcı ikinci paragraftakini seçip saklar ve sayfayı yeniler
- **THEN** ikinci paragraftaki cümle işaretlidir
- **AND** birinci paragraftaki işaretli değildir

### Requirement: Saklanan cümleleri kaldırma ve bulunamayanlar
Web uygulaması, saklanan cümleleri gövdenin altında `.article-highlights` listesinde `Kaldır` butonuyla göstermelidir (SHALL). Gövdede artık bulunmayan cümle `Yazıda artık yok` notuyla listede kalmalıdır (MUST). Saklanan cümle yoksa alan görünmemelidir (MUST NOT).

#### Scenario: AC-article-highlights-017 Cümle kaldırılır
- **GIVEN** kullanıcının makalede saklanan tek cümlesi vardır
- **WHEN** `.article-highlights` içinde `Kaldır` butonuna basar
- **THEN** gövdede `mark.highlight` kalmaz
- **AND** `.article-highlights` görünmez
- **AND** sayfa yenilenince cümle işaretli değildir

#### Scenario: AC-article-highlights-018 Yazar cümleyi kaldırınca saklanan kaybolmaz
- **GIVEN** kullanıcı iki cümle saklamıştır
- **WHEN** yazar birini gövdeden çıkarıp ötekinin önüne yeni bir paragraf ekler ve kullanıcı sayfayı açar
- **THEN** çıkarılan cümle `.article-highlights` listesinde `Yazıda artık yok` notu ve `Kaldır` butonuyla görünür
- **AND** kalan cümle gövdede işaretlidir
- **AND** kalan cümlenin liste öğesinde `Yazıda artık yok` yazmaz

### Requirement: Saklama hataları
Web uygulaması, saklama, kaldırma ya da listeyi yükleme başarısız olursa `.article-highlights` içindeki `.error-messages` listesinde Türkçe hata göstermeli, sunucuda olmayan değişikliği sayfada göstermemelidir (SHALL). Makale okunabilir kalmalıdır (MUST).

#### Scenario: AC-article-highlights-019 Çok uzun seçim
- **GIVEN** giriş yapmış kullanıcı uzun bir makalenin sayfasındadır
- **WHEN** 1001 karakterlik metin seçip `Sakla` butonuna basar
- **THEN** `.article-highlights .error-messages` listesinde `Cümle en fazla 1000 karakter olabilir` görünür
- **AND** gövdede `mark.highlight` yoktur

#### Scenario: AC-article-highlights-020 Liste yüklenemez
- **GIVEN** saklanan cümleleri okuma isteği 500 döner
- **WHEN** kullanıcı makale sayfasını açar
- **THEN** `.article-highlights .error-messages` listesinde `İstek tamamlanamadı` görünür
- **AND** makale gövdesi görünür

### Requirement: İşaretin görünümü
Web uygulaması, `Sakla` butonunu dar ekranda görünür ve basılabilir tutmalı, işaretli metni bütün temalarda okunur göstermelidir (SHALL). Yazdırma görünümünde işaret bulunmamalıdır (MUST NOT).

#### Scenario: AC-article-highlights-021 Telefonda saklama
- **GIVEN** ekran 360x740 px'tir ve kullanıcı makale sayfasındadır
- **WHEN** ekranın alt yarısında görünen bir cümleyi seçer
- **THEN** `Sakla` butonu görünüm alanının içindedir ve alttaki işlem çubuğu onu örtmez
- **AND** butona dokununca cümle işaretlenir

#### Scenario: AC-article-highlights-022 Koyu temada okunurluk
- **GIVEN** kullanıcı bir cümle saklamıştır ve koyu tema seçilidir
- **WHEN** makale sayfasını açar
- **THEN** işaretli metnin işaret zeminine karşı kontrastı en az 4.5 olur
- **AND** işaretin zemin rengi sayfa zemininden farklıdır

#### Scenario: AC-article-highlights-023 Yazdırmada işaret yoktur
- **GIVEN** kullanıcı cümle sakladığı makalenin sayfasındadır
- **WHEN** sayfa yazdırma görünümünde gösterilir
- **THEN** `mark.highlight` öğesinin zemin rengi saydamdır
- **AND** `.article-highlights` görünmez
