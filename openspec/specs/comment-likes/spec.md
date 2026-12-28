# comment-likes Specification

## Purpose

Kullanıcının başkasının yorumunu API ve web uygulaması üzerinden beğenmesini, beğeniyi geri almasını ve herkesin beğeni sayısını görmesini tanımlar.

## Requirements

### Requirement: Yorumu beğenme ve beğeniyi geri alma
Sistem, geçerli token'lı `POST /api/articles/:slug/comments/:id/like` isteğiyle yorumu beğenmeli, aynı adrese `DELETE` isteğiyle beğeniyi geri almalı ve 200 ile güncel Comment döndürmelidir (SHALL). Tekrarlanan istek sayıyı yeniden değiştirmemelidir (MUST). Yorumun `updatedAt` ve `editedAt` değerleri değişmemelidir (MUST NOT).

#### Scenario: AC-comment-likes-001 Başkasının yorumunu beğenme
- **GIVEN** bir makalede `ali` kullanıcısının hiç beğenilmemiş bir yorumu vardır ve `veli` giriş yapmıştır
- **WHEN** `veli` `POST /api/articles/:slug/comments/:id/like` çağırır
- **THEN** HTTP status 200 döner
- **AND** `comment.id` alanı beğenilen yorumun `id` değeridir
- **AND** `comment.likesCount` alanı `1` olur
- **AND** `comment.liked` alanı `true` olur
- **AND** `comment.updatedAt` alanı önceki değeridir
- **AND** `comment.editedAt` alanı `null` olur

#### Scenario: AC-comment-likes-002 Aynı yorumu iki kez beğenme
- **GIVEN** `veli` bir yorumu beğenmiştir
- **WHEN** `veli` aynı `POST` isteğini yeniden gönderir
- **THEN** HTTP status 200 döner
- **AND** `comment.likesCount` alanı `1` olur

#### Scenario: AC-comment-likes-003 Beğeniyi geri alma
- **GIVEN** `veli` bir yorumu beğenmiştir
- **WHEN** `veli` aynı yorum için iki kez `DELETE .../like` çağırır
- **THEN** iki istek de HTTP status 200 döner
- **AND** iki cevapta da `comment.likesCount` alanı `0` olur
- **AND** iki cevapta da `comment.liked` alanı `false` olur

#### Scenario: AC-comment-likes-004 Cevabı beğenme
- **GIVEN** bir yorumun başka bir kullanıcıya ait bir cevabı vardır
- **WHEN** kullanıcı cevabın `id` değeriyle `POST .../like` çağırır
- **THEN** HTTP status 200 döner
- **AND** `comment.likesCount` alanı `1` olur
- **AND** yorum listesinde üst yorumun `likesCount` alanı `0` olur

### Requirement: Comment cevabında beğeni alanları
Sistem, Comment döndüren bütün cevaplarda `likesCount` alanında yorumu beğenen kullanıcı sayısını döndürmelidir (SHALL). `liked`, yalnızca geçerli token'ın sahibi yorumu beğenmişse `true` olmalıdır (MUST).

#### Scenario: AC-comment-likes-005 Sayı herkese, liked isteği yapana göre
- **GIVEN** bir yorumu iki farklı kullanıcı beğenmiştir
- **WHEN** beğenenlerden biri, beğenmemiş bir kullanıcı ve oturumsuz istemci yorumları okur
- **THEN** üç cevapta da `likesCount` alanı `2` olur
- **AND** beğenen kullanıcının cevabında `liked` alanı `true` olur
- **AND** öteki iki cevapta `liked` alanı `false` olur

### Requirement: Kimlik ve sahiplik kontrolü
Sistem, beğenme ve geri alma isteklerinde token yoksa ya da geçersizse 401, istek yapan yorumun sahibiyse 403 ve `{"errors": {"comment": ["forbidden"]}}` döndürmeli, beğeni sayısını değiştirmemelidir (SHALL).

#### Scenario: AC-comment-likes-006 Kendi yorumunu beğenememe
- **GIVEN** kullanıcının bir makalede yorumu vardır
- **WHEN** kullanıcı kendi yorumu için `POST .../like` ve `DELETE .../like` çağırır
- **THEN** iki istek de HTTP status 403 döner
- **AND** iki cevabın gövdesi `{"errors": {"comment": ["forbidden"]}}` olur
- **AND** yorum listesinde yorumun `likesCount` alanı `0` olur

#### Scenario: AC-comment-likes-007 Oturumsuz beğenme
- **GIVEN** bir makalede bir yorum vardır
- **WHEN** istemci `Authorization` header'ı olmadan `POST .../like` ve `DELETE .../like` gönderir
- **THEN** iki istek de HTTP status 401 döner
- **AND** iki cevabın gövdesi `{"errors": {"token": ["is missing"]}}` olur
- **AND** yorum listesinde yorumun `likesCount` alanı `0` olur

### Requirement: Beğenilemeyen hedef
Sistem, beğenme ve geri alma isteklerinde makale yoksa, taslaksa ya da silinmişse 404, o makalede isteği yapanın görebildiği bu `id` ile yorum yoksa 404 döndürmelidir (SHALL). Kimlik kontrolü bunlardan önce yapılmalıdır (MUST).

#### Scenario: AC-comment-likes-008 Olmayan yorum ve makale
- **GIVEN** A ve B makaleleri ve A makalesinde bir yorum vardır
- **WHEN** kullanıcı `POST .../like` isteğini B makalesiyle bu yorumun `id` değerine, A makalesiyle `abc` değerine ve `no-such-article` makalesine gönderir
- **THEN** ilk iki istek HTTP status 404 ve `{"errors": {"comment": ["not found"]}}` döner
- **AND** üçüncü istek HTTP status 404 ve `{"errors": {"article": ["not found"]}}` döner

#### Scenario: AC-comment-likes-009 Gizli yorum
- **GIVEN** makale yazarı bir yorumu gizlemiştir
- **WHEN** önce ne yazar ne yorum sahibi olan bir kullanıcı, sonra makale yazarı `POST .../like` çağırır
- **THEN** ilk istek HTTP status 404 ve `{"errors": {"comment": ["not found"]}}` döner
- **AND** yazarın isteği HTTP status 200 döner
- **AND** yazarın cevabında `comment.likesCount` alanı `1` olur

### Requirement: Kapalı makale ve engelde beğenme
Sistem, yorumlara kapatılmış makaledeki yorumların beğenilmesine ve makale yazarının ya da yorum sahibinin engellediği kullanıcının beğenisine izin vermelidir (SHALL). Yorum beğenisi bildirim oluşturmamalıdır (MUST NOT).

#### Scenario: AC-comment-likes-010 Kapalı makalede beğenme
- **GIVEN** yorumu olan bir makale sonradan yorumlara kapatılmıştır
- **WHEN** başka bir kullanıcı yorum için `POST .../like` çağırır
- **THEN** HTTP status 200 döner
- **AND** `comment.likesCount` alanı `1` olur

#### Scenario: AC-comment-likes-011 Engellenen kullanıcının beğenisi
- **GIVEN** yeni `ali` kullanıcısının makalesinde kendi yorumu vardır ve `ali`, `veli` kullanıcısını engellemiştir
- **WHEN** `veli` bu yorum için `POST .../like` çağırır
- **THEN** HTTP status 200 döner
- **AND** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur

#### Scenario: AC-comment-likes-012 Beğeni bildirim üretmez
- **GIVEN** yeni `ali` kullanıcısının başka bir yazarın makalesinde yorumu vardır
- **WHEN** `veli` bu yorumu beğenir
- **THEN** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur

### Requirement: Beğenilerin ömrü
Yorum düzenlendiğinde ya da gizlendiğinde beğenileri korunmalıdır (SHALL). Beğenilmiş yorum silinebilmeli, hesabı silinen kullanıcının beğenileri sayılardan düşmelidir (MUST).

#### Scenario: AC-comment-likes-013 Düzenleme ve gizleme beğeniyi korur
- **GIVEN** bir yorum bir kez beğenilmiştir
- **WHEN** sahibi yorumun metnini değiştirir, ardından makale yazarı yorumu gizler
- **THEN** düzenleme cevabında `comment.likesCount` alanı `1` olur
- **AND** gizleme cevabında `comment.likesCount` alanı `1` olur

#### Scenario: AC-comment-likes-014 Beğenilmiş yorumu silme
- **GIVEN** bir yorum başka bir kullanıcı tarafından beğenilmiştir
- **WHEN** sahibi yorumu siler
- **THEN** HTTP status 204 döner
- **AND** yorum listesinde bu `id` bulunmaz

#### Scenario: AC-comment-likes-015 Beğenenin hesabı silinir
- **GIVEN** bir yorumu yalnızca `veli` beğenmiştir
- **WHEN** `veli` hesabını siler
- **THEN** yorum listesinde yorumun `likesCount` alanı `0` olur

### Requirement: Yorum kartında beğeni düğmesi
Web uygulaması, başkasının yorum kartında kalp simgesi ve beğeni sayısı taşıyan `.comment-like` düğmesi göstermelidir (SHALL). Beğenilmişse kalp dolu olmalı, düğme sayfa yenilenmeden çalışmalıdır (MUST). Erişilebilir adı `Yorumu beğen (<sayı>)` ya da `Yorum beğenisini geri al (<sayı>)` olmalıdır (MUST).

#### Scenario: AC-comment-likes-016 Sayfadan beğenme
- **GIVEN** oturumlu kullanıcı, başkasının hiç beğenilmemiş yorumunun olduğu makale sayfasındadır
- **WHEN** `Yorumu beğen (0)` düğmesine basar
- **THEN** düğmenin erişilebilir adı sayfa yenilenmeden `Yorum beğenisini geri al (1)` olur
- **AND** düğmede içi dolu bir kalp simgesi ve `1` görünür
- **AND** sayfa yenilendikten sonra `Yorum beğenisini geri al (1)` düğmesi görünür

#### Scenario: AC-comment-likes-017 Sayfadan beğeniyi geri alma
- **GIVEN** oturumlu kullanıcı, yalnızca kendisinin beğendiği yorumun olduğu makale sayfasındadır
- **WHEN** `Yorum beğenisini geri al (1)` düğmesine basar
- **THEN** düğmenin erişilebilir adı `Yorumu beğen (0)` olur
- **AND** düğmede içi boş bir kalp simgesi ve `0` görünür

#### Scenario: AC-comment-likes-018 Oturumsuz ziyaretçi
- **GIVEN** bir yorum bir kez beğenilmiştir ve oturumsuz ziyaretçi makale sayfasındadır
- **WHEN** `Yorumu beğen (1)` düğmesine basar
- **THEN** adres `/login` olur

#### Scenario: AC-comment-likes-019 Beğeni isteği başarısız olur
- **GIVEN** oturumlu kullanıcı başkasının hiç beğenilmemiş yorumunu görmektedir ve beğeni isteği 500 döner
- **WHEN** `Yorumu beğen (0)` düğmesine basar
- **THEN** `.error-messages` listesinde `İstek tamamlanamadı` görünür
- **AND** `Yorumu beğen (0)` düğmesi görünür

### Requirement: Kendi yorumunda beğeni sayısı
Web uygulaması, kullanıcının kendi yorum kartında beğeni düğmesi göstermemelidir (MUST NOT). Yorum beğenilmişse kartta kalp simgesi ve sayıyı `.comment-like-count` öğesinde düğme olmadan göstermeli, beğenilmemişse bu öğeyi göstermemelidir (SHALL).

#### Scenario: AC-comment-likes-020 Kendi yorumunda yalnızca sayı
- **GIVEN** oturumlu kullanıcının biri bir kez beğenilmiş, biri hiç beğenilmemiş iki yorumu vardır
- **WHEN** kullanıcı makale sayfasını açar
- **THEN** iki kartta da `.comment-like` düğmesi bulunmaz
- **AND** beğenilmiş yorumun kartında `.comment-like-count` öğesi `1` gösterir
- **AND** öteki yorumun kartında `.comment-like-count` öğesi bulunmaz

### Requirement: Koyu temada yorum beğenisi
Koyu temada web uygulaması, beğeni düğmesinin sayısını beğenilmiş ve beğenilmemiş durumda okunur göstermelidir (SHALL): sayının görünen zemine WCAG kontrast oranı en az 4.5 olmalıdır (MUST).

#### Scenario: AC-comment-likes-021 Koyu temada sayı okunur
- **GIVEN** koyu tema seçilidir ve oturumlu kullanıcı başkasına ait, birini beğendiği birini beğenmediği iki yorumu olan makale sayfasındadır
- **WHEN** sayfa açılır
- **THEN** iki `.comment-like` düğmesindeki sayının görünen zemine kontrast oranı en az `4.5` olur

### Requirement: Beğenilmemiş düğme dolu görünmez
Web uygulaması, beğenilmemiş `.comment-like` düğmesini fare üstündeyken ve odaktayken dolu zeminle göstermemelidir (MUST NOT): görünen zeminin yorum kartının alt bandına kontrast oranı 1.5'i geçmemelidir. Sayı okunur kalmalı (kontrast en az 4.5) ve klavye odağı görünür bir çerçeveyle belli olmalıdır (SHALL).

#### Scenario: AC-comment-likes-022 Geri alınan beğeni fare üstündeyken dolu kalmaz
- **GIVEN** oturumlu kullanıcı, yalnızca kendisinin beğendiği yorumun olduğu makale sayfasındadır
- **WHEN** `Yorum beğenisini geri al (1)` düğmesine fareyle basar ve imleci düğmenin üstünde bırakır
- **THEN** `Yorumu beğen (0)` düğmesinin zemininin kart alt bandına kontrast oranı `1.5` değerini geçmez
- **AND** imleç düğmeden çekildikten sonra da bu oran `1.5` değerini geçmez

#### Scenario: AC-comment-likes-023 Koyu temada fare üstünde
- **GIVEN** koyu tema seçilidir ve oturumlu kullanıcı başkasının beğenmediği yorumunun olduğu makale sayfasındadır
- **WHEN** imleci `Yorumu beğen (0)` düğmesinin üstüne getirir
- **THEN** düğmenin zemininin kart alt bandına kontrast oranı `1.5` değerini geçmez
- **AND** düğmedeki sayının zemine kontrast oranı en az `4.5` olur

#### Scenario: AC-comment-likes-024 Klavye odağı görünür
- **GIVEN** oturumlu kullanıcı başkasının beğenmediği yorumunun olduğu makale sayfasındadır
- **WHEN** `Tab` tuşuyla `Yorumu beğen (0)` düğmesine gelir
- **THEN** düğmenin çevresinde görünür bir odak çerçevesi (`outline`) vardır
- **AND** düğmenin zemininin kart alt bandına kontrast oranı `1.5` değerini geçmez
