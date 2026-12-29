# polls Specification

## Purpose

Yazarın yazısına tek seçimli bir anket eklemesini, giriş yapmış okuyucuların bir kez oy vermesini ve sonuçların yüzde olarak gösterilmesini tanımlar.

## Requirements

### Requirement: Anket ekleme ve okuma
Sistem, yazarın `PUT /api/articles/:slug/poll` isteğiyle makaleye bir soru ve 2-5 seçenekten oluşan tek anketi kaydetmeli ve 200 dönmelidir (SHALL). `GET` aynı adreste oturum istemeden `poll` nesnesini, anket yoksa `null` döndürmelidir (MUST). Soru ve seçenekler kenar boşluğu atılarak, gönderilen sırayla saklanmalıdır (MUST).

#### Scenario: AC-polls-001 Yazar anket ekler
- **GIVEN** yazarın anketsiz, yayımlanmış bir makalesi vardır
- **WHEN** yazar `{"poll": {"question": " Hangisi? ", "options": ["Go", " Rust "]}}` gövdesiyle `PUT /api/articles/:slug/poll` çağırır
- **THEN** HTTP status 200 döner
- **AND** `poll.question` alanı `Hangisi?` olur
- **AND** `poll.options` dizisindeki `text` değerleri sırasıyla `Go` ve `Rust` olur
- **AND** her seçeneğin bir `id` sayısı vardır
- **AND** `poll.totalVotes` alanı `0` olur

#### Scenario: AC-polls-002 Oy vermeyen sonuçları görmez
- **GIVEN** bir okuyucunun oy verdiği anketli bir makale vardır
- **WHEN** oturumsuz istemci ve oy vermemiş, yazar olmayan bir kullanıcı `GET /api/articles/:slug/poll` çağırır
- **THEN** iki cevapta da HTTP status 200 döner
- **AND** `poll.question` ve seçeneklerin `text` değerleri döner
- **AND** her seçeneğin `percent` alanı `null` olur
- **AND** `poll.totalVotes` ve `poll.votedOptionId` alanları `null` olur

#### Scenario: AC-polls-003 Anketi olmayan makale
- **GIVEN** anketsiz, yayımlanmış bir makale vardır
- **WHEN** istemci `GET /api/articles/:slug/poll` çağırır
- **THEN** HTTP status 200 döner
- **AND** gövde `{"poll": null}` olur

### Requirement: Anket alan doğrulaması
Sistem, `PUT .../poll` isteğinde boş soru ya da seçenek için `can't be blank`, yanlış tip için `is invalid`, 2-5 dışındaki seçenek sayısı için `must have 2 to 5 items`, yalnızca harf büyüklüğü farklı olanlar dahil tekrar eden seçenek için `has duplicates` ile 422 döndürmelidir (SHALL). Soru 200, seçenek 100 karakteri aşmamalıdır (MUST). Reddedilen istek anketi değiştirmemelidir (MUST).

#### Scenario: AC-polls-004 Eksik ve boş alanlar
- **GIVEN** yazarın anketsiz bir makalesi vardır
- **WHEN** yazar önce `{}`, sonra `{"poll": {"question": "   ", "options": ["a", " "]}}` gövdesiyle `PUT .../poll` çağırır
- **THEN** iki istek de HTTP status 422 döner
- **AND** iki gövde de `{"errors": {"question": ["can't be blank"], "options": ["can't be blank"]}}` olur

#### Scenario: AC-polls-005 Seçenek sayısı sınırı
- **GIVEN** yazarın anketsiz bir makalesi vardır
- **WHEN** yazar geçerli bir soruyla sırayla 1, 6 ve 5 seçenek gönderir
- **THEN** ilk iki istek 422 ve `{"errors": {"options": ["must have 2 to 5 items"]}}` döner
- **AND** üçüncü istek 200 döner

#### Scenario: AC-polls-006 Uzunluk, tip ve tekrar hataları
- **GIVEN** yazarın anketsiz bir makalesi vardır
- **WHEN** yazar sırayla 201 karakterlik soru, 101 karakterlik seçenek, `5` değerli soru, `"a"` değerli `options` ve `["Evet", "evet "]` seçenekleri gönderir
- **THEN** beş istek de HTTP status 422 döner
- **AND** hata mesajları sırasıyla `question` için `is too long (maximum is 200 characters)`, `options` için `is too long (maximum is 100 characters)`, `question` için `is invalid`, `options` için `is invalid` ve `options` için `has duplicates` olur
- **AND** `GET .../poll` cevabında `poll` alanı `null` olur

### Requirement: Anketi yalnızca yazarı yönetir
Sistem, `PUT` ve `DELETE .../poll` isteklerinde token yoksa ya da geçersizse 401, makale yoksa ya da başkasının taslağıysa 404, istek yapan yazar değilse 403 döndürmelidir (SHALL). Kontroller bu sırayla ve alan doğrulamasından önce yapılmalıdır (MUST). Oy almamış anket `PUT` ile değiştirilebilmeli, `DELETE` ile kaldırılıp 204 dönmelidir (MUST).

#### Scenario: AC-polls-007 Yetkisiz istekler
- **GIVEN** yazarın anketli bir makalesi ve anketli bir taslağı vardır
- **WHEN** oturumsuz istemci ve başka bir kullanıcı makaleye `PUT` ve `DELETE .../poll` gönderir, aynı kullanıcı taslağa `PUT` gönderir
- **THEN** oturumsuz istekler 401 döner
- **AND** başka kullanıcının makaleye istekleri 403 ve `{"errors": {"article": ["forbidden"]}}` döner
- **AND** taslağa isteği 404 döner
- **AND** makalenin anketi değişmez

#### Scenario: AC-polls-008 Oy gelmeden değiştirme ve kaldırma
- **GIVEN** yazarın oy almamış anketli bir makalesi vardır
- **WHEN** yazar anketi yeni soru ve seçeneklerle `PUT` eder, sonra iki kez `DELETE .../poll` çağırır
- **THEN** `PUT` cevabında `poll.question` yeni soru olur
- **AND** iki `DELETE` isteği de 204 döner
- **AND** `GET .../poll` cevabında `poll` alanı `null` olur

#### Scenario: AC-polls-009 Oy geldikten sonra değiştirilemez
- **GIVEN** yazarın anketine bir okuyucu oy vermiştir
- **WHEN** yazar `PUT` ve `DELETE .../poll` çağırır
- **THEN** iki istek de HTTP status 403 döner
- **AND** iki cevabın gövdesi `{"errors": {"poll": ["has votes"]}}` olur
- **AND** soru, seçenekler ve toplam oy sayısı değişmez

### Requirement: Bir kez oy verme
Sistem, geçerli token'lı `POST .../poll/vote` isteğindeki `{"vote": {"optionId"}}` seçeneğine oyu kaydedip 200 ve sonuçlu `poll` döndürmelidir (SHALL). Yazar da oy verebilmelidir (MUST). Her kullanıcının anket başına tek oyu olmalı, ikinci istek 403 dönmeli ve oyu değiştirmemelidir (MUST). Oyu kimin verdiği hiçbir cevapta görünmemelidir (MUST NOT).

#### Scenario: AC-polls-010 Oy verme ve yüzdeler
- **GIVEN** `A`, `B`, `C` seçenekli ankete iki kullanıcı `A` oyu vermiştir
- **WHEN** üçüncü bir kullanıcı `B` seçeneğine oy verir
- **THEN** HTTP status 200 döner
- **AND** `percent` değerleri sırasıyla `67`, `33`, `0` olur
- **AND** `poll.totalVotes` alanı `3` olur
- **AND** `poll.votedOptionId` alanı `B` seçeneğinin `id` değeridir

#### Scenario: AC-polls-011 Oy değiştirilemez
- **GIVEN** kullanıcı `A` seçeneğine oy vermiştir
- **WHEN** aynı kullanıcı önce `B`, sonra `A` seçeneği için `POST .../poll/vote` çağırır
- **THEN** iki istek de HTTP status 403 döner
- **AND** iki gövde de `{"errors": {"poll": ["already voted"]}}` olur
- **AND** `GET .../poll` cevabında `votedOptionId` `A` seçeneğinin `id` değeri, `totalVotes` `1` olur

#### Scenario: AC-polls-012 Yazar sonuçları oy vermeden görür
- **GIVEN** yazarın anketine bir okuyucu `A` oyu vermiştir
- **WHEN** yazar oy vermeden `GET .../poll` çağırır
- **THEN** `percent` değerleri `100` ve `0` olur
- **AND** `poll.totalVotes` alanı `1` olur
- **AND** `poll.votedOptionId` alanı `null` olur
- **AND** cevap metninde oy veren okuyucunun username'i geçmez

### Requirement: Oy isteği kontrolleri
Sistem, oy isteğinde sırasıyla token yoksa ya da geçersizse 401, yayımlanmış makale yoksa 404, anket yoksa 404 ve `{"errors": {"poll": ["not found"]}}` döndürmelidir (SHALL). Eksik `optionId` `can't be blank`, ankete ait olmayan ya da tam sayı olmayan değer `is invalid` ile 422 almalıdır (MUST). Yazar anketi değiştirince eski seçenek `id` değerleri geçersiz olmalıdır (MUST).

#### Scenario: AC-polls-013 Oturumsuz, taslak ve anketsiz oy
- **GIVEN** anketli bir makale, anketli bir taslak ve anketsiz bir makale vardır
- **WHEN** ilkine oturumsuz, taslağa yazarı, anketsiz makaleye bir kullanıcı oy isteği gönderir
- **THEN** istekler sırasıyla 401, 404 ve 404 döner
- **AND** anketsiz makalenin gövdesi `{"errors": {"poll": ["not found"]}}` olur

#### Scenario: AC-polls-014 Geçersiz seçenek
- **GIVEN** anketli, yayımlanmış bir makale vardır
- **WHEN** kullanıcı önce `{}`, sonra `{"vote": {"optionId": "x"}}` gövdesiyle oy isteği gönderir
- **THEN** iki istek de HTTP status 422 döner
- **AND** gövdeler sırasıyla `{"errors": {"optionId": ["can't be blank"]}}` ve `{"errors": {"optionId": ["is invalid"]}}` olur

#### Scenario: AC-polls-015 Değiştirilen anketin eski seçeneği
- **GIVEN** okuyucu anketi okuduktan sonra yazar anketin seçeneklerini değiştirmiştir
- **WHEN** okuyucu eski bir `optionId` ile oy isteği gönderir
- **THEN** HTTP status 422 döner
- **AND** yazarın okuduğu `totalVotes` alanı `0` olur

### Requirement: Anketin ve oyların ömrü
Sistem, silinen yazının anket adreslerine 404 döndürmeli, yazı geri getirilince anketi oylarıyla göstermelidir (SHALL). Hesabı silinen kullanıcının oyları silinmeli ve sonuçlar kalan oylardan hesaplanmalıdır (MUST).

#### Scenario: AC-polls-016 Silinip geri getirilen yazı
- **GIVEN** yazarın oy almış anketli bir makalesi vardır
- **WHEN** yazar makaleyi siler ve sonra geri getirir
- **THEN** silinmişken `GET .../poll` 404 döner
- **AND** geri getirilince aynı soru, seçenekler ve `totalVotes` döner

#### Scenario: AC-polls-017 Oy verenin hesabı silinir
- **GIVEN** bir kullanıcı `A`, başka bir kullanıcı `B` seçeneğine oy vermiştir
- **WHEN** ilk kullanıcı hesabını siler
- **THEN** yazarın okuduğu `totalVotes` alanı `1` olur
- **AND** `percent` değerleri sırasıyla `0` ve `100` olur

### Requirement: Makale sayfasında oy verme
Web uygulaması, anketli yayımlanmış makalenin metni altında soruyu ve seçenekleri göstermelidir (SHALL). Oy vermemiş oturumlu kullanıcıya tek seçimli liste ve `Oy ver` butonu, oy verince sayfa yenilenmeden yüzdeler, `<N> oy` ve seçtiğinde `Senin oyun` görünmelidir (MUST). Oturumsuz ziyaretçiye sonuç yerine giriş bağlantısı gösterilmelidir (MUST).

#### Scenario: AC-polls-018 Sayfadan oy verme
- **GIVEN** oturumlu okuyucu oy almamış `Go`, `Rust` seçenekli anketin makale sayfasındadır ve hiçbir yüzde görmemektedir
- **WHEN** `Go` seçeneğini işaretleyip `Oy ver` butonuna basar
- **THEN** `Go` satırında `%100`, `Rust` satırında `%0` görünür
- **AND** `1 oy` metni görünür
- **AND** `Go` satırında `Senin oyun` görünür
- **AND** sayfa yenilendikten sonra da `Oy ver` butonu bulunmaz

#### Scenario: AC-polls-019 Ziyaretçi
- **GIVEN** oy almış anketli bir makale vardır
- **WHEN** oturumsuz ziyaretçi sayfayı açar
- **THEN** soru ve seçenekler görünür
- **AND** `.poll` içinde `%` işareti ve `Oy ver` butonu bulunmaz
- **AND** `Oy vermek için giriş yap` bağlantısı `/login` adresine gider

#### Scenario: AC-polls-020 Başka yerde verilmiş oy
- **GIVEN** okuyucu makale sayfası açıkken aynı ankete API üzerinden oy vermiştir
- **WHEN** sayfada bir seçenek işaretleyip `Oy ver` butonuna basar
- **THEN** `Bu ankette zaten oy kullandınız` metni görünür
- **AND** ilk verdiği oyun satırında `Senin oyun` görünür

### Requirement: Makale sayfasında anketi yönetme
Web uygulaması, yazara anketsiz makalesinde `Anket ekle` butonunu ve `Soru` ile 2-5 `Seçenek <n>` alanlı formu sunmalıdır (SHALL). Oy yokken `Anketi düzenle` ve `Anketi kaldır` butonları, oy varken bunların yerine `Oy verildiği için anket değiştirilemez` metni görünmelidir (MUST). Reddedilen kayıtta hata Türkçe görünmeli ve yazılanlar korunmalıdır (MUST).

#### Scenario: AC-polls-021 Yazar sayfadan anket ekler ve kaldırır
- **GIVEN** yazar anketsiz taslağının sayfasındadır
- **WHEN** `Anket ekle` ile `Soru`, `Seçenek 1`, `Seçenek 2` alanlarını doldurup `Anketi kaydet` butonuna, sonra `Anketi kaldır` butonuna basar
- **THEN** kayıttan sonra soru ve iki seçenek sayfada görünür
- **AND** kaldırdıktan sonra soru görünmez ve `Anket ekle` butonu görünür

#### Scenario: AC-polls-022 Formda hata ve seçenek sınırı
- **GIVEN** yazar anket formunu açmıştır
- **WHEN** `Seçenek ekle` butonuna üç kez basar ve alanlar boşken `Anketi kaydet` butonuna basar
- **THEN** `Seçenek 5` alanı görünür ve `Seçenek ekle` butonu bulunmaz
- **AND** `Soru boş bırakılamaz` ve `Seçenekler boş bırakılamaz` metinleri görünür

#### Scenario: AC-polls-023 Oy almış anketin yazarı
- **GIVEN** yazarın anketine bir okuyucu oy vermiştir
- **WHEN** yazar makale sayfasını açar
- **THEN** yüzdeler ve `1 oy` metni görünür
- **AND** `Oy verildiği için anket değiştirilemez` metni görünür
- **AND** `Anketi düzenle` ve `Anketi kaldır` butonları bulunmaz

### Requirement: Anketin yazdırma ve dar ekran görünümü
Web uygulaması, anketi yazdırma görünümünde göstermemelidir (MUST NOT). 360 px genişlikte uzun soru ve seçenekler alt satıra sarılmalı, sayfa yana kaymamalıdır (SHALL).

#### Scenario: AC-polls-024 Çıktıda anket yoktur
- **GIVEN** anketli bir makalenin sayfası açıktır
- **WHEN** sayfa yazdırma görünümünde gösterilir
- **THEN** `.poll` öğesi görünmez

#### Scenario: AC-polls-025 Telefonda uzun metin
- **GIVEN** sorusu 200, bir seçeneği 100 karakterlik boşluksuz metin olan anketli bir makale vardır
- **WHEN** okuyucu sayfayı 360 px genişlikte açar
- **THEN** sayfanın `scrollWidth` değeri 360'ı aşmaz
