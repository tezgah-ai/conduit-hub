# article-reactions Specification

## Purpose

Kullanıcının yayımlanmış bir yazıya dört tepkiden birini vermesini, değiştirmesini, geri almasını ve tepki sayılarının görünmesini tanımlar.

## Requirements

### Requirement: Tepki verme, değiştirme ve geri alma
Sistem, geçerli token'lı `PUT /api/articles/:slug/reactions` isteğindeki `reaction.type` (`funny`, `thought`, `surprised`, `moved`) değerini kullanıcının o yazıdaki tek tepkisi yapmalı, `DELETE` ile tepkiyi kaldırmalıdır (SHALL). İkisi de 200 ile `reactions.counts` (dört türün sayısı) ve `reactions.mine` (tür ya da `null`) döndürmeli, tekrarlanınca sayıları değiştirmemelidir (MUST).

#### Scenario: AC-article-reactions-001 Tepki verme
- **GIVEN** başka bir yazarın tepkisiz, yayımlanmış bir makalesi vardır ve `veli` giriş yapmıştır
- **WHEN** `veli` `{"reaction": {"type": "funny"}}` gövdesiyle `PUT /api/articles/:slug/reactions` çağırır
- **THEN** HTTP status 200 döner
- **AND** `reactions.counts` değeri `{"funny": 1, "thought": 0, "surprised": 0, "moved": 0}` olur
- **AND** `reactions.mine` değeri `funny` olur

#### Scenario: AC-article-reactions-002 Aynı tepki isteği ikinci kez
- **GIVEN** `veli` bir makaleye `funny` tepkisi vermiştir
- **WHEN** `veli` aynı `PUT` isteğini yeniden gönderir
- **THEN** HTTP status 200 döner
- **AND** `reactions.counts.funny` değeri `1` olur

#### Scenario: AC-article-reactions-003 Tepkiyi değiştirme
- **GIVEN** `veli` bir makaleye `funny` tepkisi vermiştir
- **WHEN** `veli` `type` değeri `moved` olan `PUT` isteği gönderir
- **THEN** HTTP status 200 döner
- **AND** `reactions.counts.funny` değeri `0`, `reactions.counts.moved` değeri `1` olur
- **AND** `reactions.mine` değeri `moved` olur

#### Scenario: AC-article-reactions-004 Tepkiyi geri alma
- **GIVEN** `veli` bir makaleye `thought` tepkisi vermiştir
- **WHEN** `veli` iki kez `DELETE /api/articles/:slug/reactions` çağırır
- **THEN** iki istek de HTTP status 200 döner
- **AND** iki cevapta da `reactions.counts.thought` değeri `0` olur
- **AND** iki cevapta da `reactions.mine` değeri `null` olur

### Requirement: Tepki sayılarını okuma
Sistem, `GET /api/articles/:slug/reactions` isteğine oturum istemeden 200 ile `reactions.counts` ve `reactions.mine` döndürmelidir (SHALL). `mine` yalnızca geçerli token sahibinin kendi tepkisi olmalı, token yoksa `null` olmalıdır (MUST).

#### Scenario: AC-article-reactions-005 Sayılar herkese, mine isteği yapana göre
- **GIVEN** bir makaleye `veli` `surprised`, `ayse` de `surprised` tepkisi vermiştir
- **WHEN** `veli`, tepki vermemiş bir kullanıcı ve oturumsuz istemci tepkileri okur
- **THEN** üç istek de HTTP status 200 döner
- **AND** üç cevapta da `reactions.counts.surprised` değeri `2` olur
- **AND** `veli` cevabında `reactions.mine` değeri `surprised` olur
- **AND** öteki iki cevapta `reactions.mine` değeri `null` olur

### Requirement: Kimlik, hedef ve sahiplik kontrolü
Sistem, `PUT` ve `DELETE` isteğinde token yoksa ya da geçersizse 401 döndürmelidir (SHALL). Makale yoksa, taslaksa ya da silinmişse üç istek de 404 döndürmelidir (MUST). Yazarın kendi makalesindeki `PUT` ve `DELETE` isteği 403 ve `{"errors": {"reaction": ["forbidden"]}}` döndürmelidir (MUST). Kimlik kontrolü öteki kontrollerden önce yapılmalıdır (MUST).

#### Scenario: AC-article-reactions-006 Oturumsuz tepki
- **GIVEN** yayımlanmış bir makale vardır
- **WHEN** istemci `Authorization` header'ı olmadan tepki adresine `PUT` ve `DELETE` gönderir
- **THEN** iki istek de HTTP status 401 döner
- **AND** iki gövde de `{"errors": {"token": ["is missing"]}}` olur

#### Scenario: AC-article-reactions-007 Kendi yazısına tepki
- **GIVEN** `ali` kullanıcısının yayımlanmış bir makalesi vardır
- **WHEN** `ali` bu makale için `PUT` ve `DELETE` tepki isteği gönderir
- **THEN** iki istek de HTTP status 403 döner
- **AND** iki gövde de `{"errors": {"reaction": ["forbidden"]}}` olur
- **AND** tepkiler okununca dört sayı da `0` olur

#### Scenario: AC-article-reactions-008 Taslak ve olmayan makale
- **GIVEN** `ali` kullanıcısının bir taslağı vardır
- **WHEN** `ali` taslak ve var olmayan bir `slug` için tepki adresine `GET`, `PUT` ve `DELETE` gönderir
- **THEN** bütün istekler HTTP status 404 döner
- **AND** bütün gövdeler `{"errors": {"article": ["not found"]}}` olur

### Requirement: Tepki türünün doğrulanması
Sistem, `reaction.type` eksik ya da boşsa 422 ve `{"errors": {"type": ["can't be blank"]}}`, dört türden biri değilse ya da string değilse 422 ve `{"errors": {"type": ["is invalid"]}}` döndürmeli, mevcut tepkiyi değiştirmemelidir (SHALL).

#### Scenario: AC-article-reactions-009 Eksik ve geçersiz tür
- **GIVEN** `veli` bir makaleye `funny` tepkisi vermiştir
- **WHEN** `veli` sırayla `{}`, `{"reaction": {"type": "like"}}` ve `{"reaction": {"type": 5}}` gövdeli `PUT` istekleri gönderir
- **THEN** üç istek de HTTP status 422 döner
- **AND** gövdeler sırasıyla `{"errors": {"type": ["can't be blank"]}}`, `{"errors": {"type": ["is invalid"]}}` ve `{"errors": {"type": ["is invalid"]}}` olur
- **AND** `veli` tepkileri okuyunca `reactions.mine` değeri `funny` olur

### Requirement: Engellenen yazarın yazısına tepki
Sistem, kullanıcının engellediği yazarın makalesine `PUT` isteğini 403 ve `{"errors": {"reaction": ["blocked"]}}` ile reddetmelidir (SHALL). Engelden önceki tepki korunmalı ve `DELETE` ile kaldırılabilmelidir (MUST). Yazarın engellediği kullanıcının tepkisi kabul edilmelidir (MUST).

#### Scenario: AC-article-reactions-010 Engellediği yazarın yazısı
- **GIVEN** `veli`, `ali` kullanıcısını engellemiştir ve `ali` kullanıcısının tepkisiz bir makalesi vardır
- **WHEN** `veli` bu makaleye `funny` tepkisi gönderir
- **THEN** HTTP status 403 döner
- **AND** gövde `{"errors": {"reaction": ["blocked"]}}` olur
- **AND** tepkiler okununca `reactions.counts.funny` değeri `0` olur

#### Scenario: AC-article-reactions-011 Engelden önceki tepki
- **GIVEN** `veli`, `ali` kullanıcısının makalesine `funny` tepkisi verdikten sonra `ali` kullanıcısını engellemiştir
- **WHEN** `veli` önce `moved` türüyle `PUT`, sonra `DELETE` gönderir
- **THEN** `PUT` isteği 403 ile `{"errors": {"reaction": ["blocked"]}}` döner
- **AND** `DELETE` isteği HTTP status 200 döner
- **AND** `DELETE` cevabında `reactions.counts.funny` değeri `0` olur

#### Scenario: AC-article-reactions-012 Yazarın engellediği kullanıcı
- **GIVEN** `ali`, `veli` kullanıcısını engellemiştir ve `ali` kullanıcısının bir makalesi vardır
- **WHEN** `veli` bu makaleye `thought` tepkisi gönderir
- **THEN** HTTP status 200 döner
- **AND** `reactions.counts.thought` değeri `1` olur

### Requirement: Tepkinin bildirim ve hesap etkisi
Tepki bildirim oluşturmamalıdır (MUST NOT). Hesabını silen kullanıcının tepkileri sayılardan düşmelidir (SHALL).

#### Scenario: AC-article-reactions-013 Tepki bildirim üretmez
- **GIVEN** yeni `ali` kullanıcısının bir makalesi vardır
- **WHEN** `veli` bu makaleye tepki verir
- **THEN** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` değeri `0` olur

#### Scenario: AC-article-reactions-014 Tepki verenin hesabı silinir
- **GIVEN** bir makaleye yalnızca `veli` `moved` tepkisi vermiştir
- **WHEN** `veli` hesabını siler
- **THEN** tepkiler okununca `reactions.counts.moved` değeri `0` olur

### Requirement: Yazının altında tepki düğmeleri
Web uygulaması, yayımlanmış yazının gövdesinin altında, yorumların üstünde `.article-reactions` alanında `Güldürdü`, `Düşündürdü`, `Şaşırttı`, `Duygulandırdı` düğmelerini sayılarıyla göstermelidir (SHALL). Erişilebilir ad `<ad> (<sayı>)` olmalı, seçili düğme `aria-pressed="true"` taşımalı, basış sayfa yenilenmeden işlemelidir (MUST).

#### Scenario: AC-article-reactions-015 Sayfadan tepki verme
- **GIVEN** oturumlu kullanıcı başkasının tepkisiz bir makalesinin sayfasındadır
- **WHEN** `Güldürdü (0)` düğmesine basar
- **THEN** sayfa yenilenmeden `Güldürdü (1)` düğmesinin `aria-pressed` değeri `true` olur
- **AND** `Düşündürdü (0)`, `Şaşırttı (0)` ve `Duygulandırdı (0)` düğmelerinin `aria-pressed` değeri `false` olur
- **AND** sayfa yenilendikten sonra `Güldürdü (1)` düğmesinin `aria-pressed` değeri `true` olur

#### Scenario: AC-article-reactions-016 Sayfadan değiştirme ve kaldırma
- **GIVEN** oturumlu kullanıcı, yalnızca kendisinin `Güldürdü` tepkisi verdiği makalenin sayfasındadır
- **WHEN** önce `Şaşırttı (0)` düğmesine, sonra `Şaşırttı (1)` düğmesine basar
- **THEN** ilk basıştan sonra `Güldürdü (0)` ve `Şaşırttı (1)` düğmeleri görünür
- **AND** ikinci basıştan sonra `Şaşırttı (0)` düğmesinin `aria-pressed` değeri `false` olur

#### Scenario: AC-article-reactions-017 Oturumsuz ziyaretçi
- **GIVEN** bir makaleye bir `Duygulandırdı` tepkisi verilmiştir ve oturumsuz ziyaretçi makale sayfasındadır
- **WHEN** `Duygulandırdı (1)` düğmesine basar
- **THEN** adres `/login` olur

### Requirement: Yazarın ve taslağın tepki alanı
Web uygulaması, yazara kendi yayımlanmış yazısında dört tepkinin adını ve sayısını `.article-reactions` içinde düğme olmadan göstermelidir (SHALL). Taslak sayfasında bu alan bulunmamalıdır (MUST NOT).

#### Scenario: AC-article-reactions-018 Yazar yalnızca sayıları görür
- **GIVEN** `ali` kullanıcısının bir `Güldürdü` tepkisi almış bir makalesi ve bir taslağı vardır
- **WHEN** `ali` önce makalenin, sonra taslağın sayfasını açar
- **THEN** makale sayfasında `.article-reactions` içinde `Güldürdü` adının yanında `1` görünür
- **AND** makale sayfasında `.article-reactions` içinde düğme bulunmaz
- **AND** taslak sayfasında `.article-reactions` öğesi bulunmaz

### Requirement: Tepki hataları
Web uygulaması, reddedilen ya da başarısız tepki isteğinde sayıları ve seçimi değiştirmemeli, `.article-reactions` içindeki `.error-messages` listesinde mesaj göstermelidir (SHALL): engelde `Engellediğiniz yazarın yazısına tepki veremezsiniz`, öteki hatalarda `İstek tamamlanamadı`.

#### Scenario: AC-article-reactions-019 Sayfadan engelli tepki
- **GIVEN** oturumlu kullanıcı, engellediği yazarın tepkisiz makalesinin sayfasındadır
- **WHEN** `Güldürdü (0)` düğmesine basar
- **THEN** `Engellediğiniz yazarın yazısına tepki veremezsiniz` metni görünüm alanında görünür
- **AND** `Güldürdü (0)` düğmesinin `aria-pressed` değeri `false` olur

#### Scenario: AC-article-reactions-020 Tepki isteği başarısız olur
- **GIVEN** oturumlu kullanıcı başkasının tepkisiz makalesinin sayfasındadır ve tepki isteği 500 döner
- **WHEN** `Düşündürdü (0)` düğmesine basar
- **THEN** `.article-reactions` içinde `İstek tamamlanamadı` metni görünür
- **AND** `Düşündürdü (0)` düğmesi görünür

### Requirement: Tepki alanının görünümü
Web uygulaması, tepki alanını 360 px genişlikte sayfayı yana kaydırmadan göstermeli, koyu temada ad ve sayıları zemine en az 4.5 WCAG kontrastıyla okunur tutmalı (SHALL), yazdırma görünümünde göstermemelidir (MUST NOT).

#### Scenario: AC-article-reactions-021 Dar ekran
- **GIVEN** oturumlu kullanıcı 360x740 px görünümde başkasının makalesinin sayfasındadır
- **WHEN** tepki alanına kaydırır
- **THEN** dört tepki düğmesinin her biri yatayda görünüm alanının içindedir
- **AND** sayfa yana kaymaz

#### Scenario: AC-article-reactions-022 Koyu temada okunur
- **GIVEN** koyu tema seçilidir ve oturumlu kullanıcı, `Güldürdü` tepkisi verdiği makalenin sayfasındadır
- **WHEN** sayfa açılır
- **THEN** dört düğmenin metninin görünen zemine kontrast oranı en az `4.5` olur

#### Scenario: AC-article-reactions-023 Çıktıda görünmez
- **GIVEN** ziyaretçi yayımlanmış bir makalenin sayfasındadır
- **WHEN** sayfa yazdırma görünümünde gösterilir
- **THEN** `.article-reactions` öğesi görünmez
