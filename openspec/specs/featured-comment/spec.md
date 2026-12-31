# featured-comment Specification

## Purpose

Makale yazarının kendi yazısındaki bir yorumu "Yazarın seçimi" olarak öne çıkarmasını, seçimi değiştirip kaldırmasını ve yorum sahibinin bundan haberdar olmasını tanımlar.

## Requirements

### Requirement: Yorumu öne çıkarma ve kaldırma
Sistem, makale yazarının `POST /api/articles/:slug/comments/:id/pick` isteğiyle yorumu makalenin tek seçimi yapmalı, `DELETE` ile o yorumun seçimini kaldırmalı ve 200 ile güncel Comment döndürmelidir (SHALL). Bütün Comment cevaplarında boolean `picked` alanı bulunmalıdır (MUST). Tekrarlanan istek aynı sonucu vermelidir (MUST).

#### Scenario: AC-featured-comment-001 Yazar bir yorumu seçer
- **GIVEN** yazarın makalesinde başka bir kullanıcının yorumu vardır ve oluşturma cevabında `comment.picked` alanı `false` olmuştur
- **WHEN** yazar yorum için `POST .../pick` çağırır
- **THEN** HTTP status 200 döner
- **AND** `comment.picked` alanı `true` olur
- **AND** oturumsuz `GET /api/articles/:slug/comments` cevabında yorumun `picked` alanı `true` olur

#### Scenario: AC-featured-comment-002 Başka yorum seçilince seçim değişir
- **GIVEN** yazarın makalesinde iki yorum vardır ve ilki seçilidir
- **WHEN** yazar ikinci yorum için `POST .../pick` çağırır
- **THEN** HTTP status 200 döner
- **AND** `GET /api/articles/:slug/comments` cevabında yalnızca ikinci yorumun `picked` alanı `true` olur

#### Scenario: AC-featured-comment-003 Seçimi kaldırma
- **GIVEN** yazarın makalesinde seçili bir yorum vardır
- **WHEN** yazar o yorum için `DELETE .../pick` çağırır
- **THEN** HTTP status 200 döner
- **AND** `comment.picked` alanı `false` olur
- **AND** yorum listesinde `picked` alanı `true` olan yorum bulunmaz

#### Scenario: AC-featured-comment-004 Tekrarlanan ve seçili olmayan yorumdaki istekler
- **GIVEN** yazarın makalesinde iki yorum vardır ve ilki seçilidir
- **WHEN** yazar ilk yorum için yeniden `POST .../pick`, sonra ikinci yorum için `DELETE .../pick` çağırır
- **THEN** iki istek de HTTP status 200 döner
- **AND** yorum listesinde yalnızca ilk yorumun `picked` alanı `true` olur

### Requirement: Öne çıkarma isteğinin kontrolleri
Sistem, `POST` ve `DELETE .../comments/:id/pick` isteklerinde token yoksa ya da geçersizse 401, makale yoksa ya da yayımda değilse 404, o makalede yorum yoksa 404, istek yapan makalenin yazarı değilse 403 döndürmeli ve seçimi değiştirmemelidir (SHALL). Kontroller bu sırayla yapılmalıdır (MUST).

#### Scenario: AC-featured-comment-005 Oturumsuz istek
- **GIVEN** yazarın makalesinde seçili bir yorum vardır
- **WHEN** istemci `Authorization` header'ı olmadan bu yorum için `POST` ve `DELETE .../pick` gönderir
- **THEN** iki istek de HTTP status 401 döner
- **AND** iki cevabın gövdesi `{"errors": {"token": ["is missing"]}}` olur
- **AND** yorumun `picked` alanı `true` kalır

#### Scenario: AC-featured-comment-006 Makale yazarı olmayan seçemez
- **GIVEN** yazarın makalesinde bir kullanıcının yorumu vardır
- **WHEN** yorum sahibi ve üçüncü bir kullanıcı `POST .../pick` çağırır
- **THEN** iki istek de HTTP status 403 döner
- **AND** iki cevabın gövdesi `{"errors": {"comment": ["forbidden"]}}` olur
- **AND** yorumun `picked` alanı `false` kalır

#### Scenario: AC-featured-comment-007 Olmayan makale ve yorum
- **GIVEN** yazarın A ve B makaleleri vardır ve A makalesinde bir yorum vardır
- **WHEN** yazar `no-such-article` için, B makalesinde A'nın yorum `id` değeri için ve `abc` yorum `id` değeri için `POST .../pick` çağırır
- **THEN** üç istek de HTTP status 404 döner
- **AND** ilk gövde `{"errors": {"article": ["not found"]}}` olur
- **AND** öteki iki gövde `{"errors": {"comment": ["not found"]}}` olur

### Requirement: Öne çıkarılamayan yorumlar
Sistem, `POST .../pick` isteği bir cevap yorumu için gelirse 422 ve `{"errors": {"comment": ["is a reply"]}}`, gizli bir yorum için gelirse 422 ve `{"errors": {"comment": ["is hidden"]}}` döndürmeli, mevcut seçimi değiştirmemelidir (SHALL).

#### Scenario: AC-featured-comment-008 Cevap ve gizli yorum seçilemez
- **GIVEN** yazarın makalesinde seçili bir yorum, ona yazılmış bir cevap ve gizlenmiş başka bir yorum vardır
- **WHEN** yazar cevap ve gizli yorum için `POST .../pick` çağırır
- **THEN** iki istek de HTTP status 422 döner
- **AND** ilk gövde `{"errors": {"comment": ["is a reply"]}}` olur
- **AND** ikinci gövde `{"errors": {"comment": ["is hidden"]}}` olur
- **AND** yorum listesinde yalnızca ilk seçilen yorumun `picked` alanı `true` olur

### Requirement: Seçimin yorumla birlikte değişmesi
Sistem, seçili yorum silinince ya da gizlenince seçimi kaldırmalıdır (SHALL). Gizli yorum yeniden açılınca seçim geri gelmemelidir (MUST NOT). Sahibinin yorumu düzenlemesi seçimi korumalıdır (MUST).

#### Scenario: AC-featured-comment-009 Seçili yorum silinir
- **GIVEN** yazarın makalesinde iki yorum vardır ve ilki seçilidir
- **WHEN** ilk yorumun sahibi yorumu siler
- **THEN** HTTP status 204 döner
- **AND** yorum listesinde `picked` alanı `true` olan yorum bulunmaz

#### Scenario: AC-featured-comment-010 Seçili yorum gizlenip yeniden açılır
- **GIVEN** yazarın makalesinde seçili bir yorum vardır
- **WHEN** yazar yorumu gizler ve sonra yeniden açar
- **THEN** gizleme cevabında `comment.picked` alanı `false` olur
- **AND** açma cevabında `comment.picked` alanı `false` olur

#### Scenario: AC-featured-comment-011 Seçili yorum düzenlenir
- **GIVEN** yazarın makalesinde seçili bir yorum vardır
- **WHEN** yorum sahibi metni değiştirir
- **THEN** HTTP status 200 döner
- **AND** `comment.picked` alanı `true` olur

### Requirement: Öne çıkarma bildirimi
Sistem, başkasının yorumu seçilince yorum sahibine `type` değeri `pick` olan bildirim oluşturmalıdır (SHALL). Yazarın kendi yorumunda ve yorum sahibi yazarı engellediyse oluşmamalıdır (MUST NOT). Seçim kaldırılınca ya da değişince eski bildirim silinmeli, zaten seçili yorumu seçmek yeni bildirim üretmemelidir (MUST).

#### Scenario: AC-featured-comment-012 Yorum sahibine haber gider
- **GIVEN** yeni `veli` kullanıcısı yazarın makalesine yorum yazmıştır
- **WHEN** yazar yorumu iki kez `POST .../pick` ile seçer
- **THEN** `veli` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `1` olur
- **AND** `notifications[0].type` alanı `pick` olur
- **AND** `notifications[0].actor.username` alanı yazarın username'i olur
- **AND** `notifications[0].article.slug` alanı makalenin slug'ı olur

#### Scenario: AC-featured-comment-013 Seçim değişince ve kalkınca bildirim
- **GIVEN** yeni `veli` ve `ayse` kullanıcıları makaleye birer yorum yazmış, yazar `veli` yorumunu seçmiştir
- **WHEN** yazar `ayse` yorumunu seçer ve sonra bu seçimi kaldırır
- **THEN** seçim değişince `veli` kullanıcısının `notificationsCount` değeri `0`, `ayse` kullanıcısınınki `1` olur
- **AND** seçim kaldırılınca `ayse` kullanıcısının `notificationsCount` değeri `0` olur

#### Scenario: AC-featured-comment-014 Bildirim gitmeyen seçimler
- **GIVEN** yeni yazarın makalesinde kendi yorumu ve kendisini engellemiş olan `veli` kullanıcısının yorumu vardır
- **WHEN** yazar önce kendi yorumunu, sonra `veli` yorumunu seçer
- **THEN** iki istek de HTTP status 200 döner
- **AND** yazarın `GET /api/notifications` cevabında `type` değeri `pick` olan öğe bulunmaz
- **AND** `veli` kullanıcısının cevabında `type` değeri `pick` olan öğe bulunmaz

### Requirement: Makale sayfasında yazarın seçimi
Web uygulaması, seçili yorumu herkese yorumların en üstünde, cevaplarıyla birlikte ve kartında `Yazarın seçimi` yazısıyla göstermelidir (SHALL). Başka kartta bu yazı bulunmamalıdır (MUST NOT).

#### Scenario: AC-featured-comment-015 Ziyaretçi seçimi en üstte görür
- **GIVEN** bir makaleye sırayla `ilk`, `ikinci` ve `üçüncü` yorumları ve `ilk` yorumuna `cevap` yazılmış, `ikinci` beğenilmiş, `ilk` yazarca seçilmiştir
- **WHEN** oturumsuz ziyaretçi makale sayfasını açar
- **THEN** yorum kartlarının metinleri sırasıyla `ilk`, `cevap`, `ikinci`, `üçüncü` olur
- **AND** `Yazarın seçimi` yazısı yalnızca `ilk` kartında görünür

### Requirement: Makale sayfasından öne çıkarma
Web uygulaması yalnızca makale yazarına, gizli olmayan ve seçili olmayan üst düzey yorumlarda `Öne çıkar`, seçili yorumda `Seçimi kaldır` düğmesini göstermelidir (SHALL). Düğmeler sayfa yenilenmeden sırayı ve yazıyı güncellemelidir (MUST). Reddedilen istekte hata `.error-messages` listesinde Türkçe gösterilmelidir (MUST).

#### Scenario: AC-featured-comment-016 Yazar seçer ve seçimi değiştirir
- **GIVEN** `eski` ve `yeni` yorumları olan makalenin yazarı sayfadadır
- **WHEN** `eski` kartında `Öne çıkar` düğmesine, sonra `yeni` kartında `Öne çıkar` düğmesine basar
- **THEN** ilk basıştan sonra sayfa yenilenmeden kartların sırası `eski`, `yeni` olur ve `Yazarın seçimi` `eski` kartında görünür
- **AND** ikinci basıştan sonra sıra `yeni`, `eski` olur ve `Yazarın seçimi` yalnızca `yeni` kartında görünür

#### Scenario: AC-featured-comment-017 Yazar seçimi kaldırır
- **GIVEN** `eski` ve `yeni` yorumlu, beğenisiz makalede `eski` seçilidir ve yazar sayfadadır
- **WHEN** `Seçimi kaldır` düğmesine basar
- **THEN** sayfa yenilenmeden kartların sırası `yeni`, `eski` olur
- **AND** sayfada `Yazarın seçimi` yazısı bulunmaz

#### Scenario: AC-featured-comment-018 Düğmelerin görünmediği durumlar
- **GIVEN** yazarın makalesinde bir yorum, ona bir cevap ve gizli bir yorum vardır
- **WHEN** yazar, yorum sahibi ve oturumsuz ziyaretçi sayfayı ayrı ayrı açar
- **THEN** yazarın cevap ve gizli yorum kartlarında `Öne çıkar` düğmesi bulunmaz
- **AND** yorum sahibinin ve ziyaretçinin sayfasında `Öne çıkar` ve `Seçimi kaldır` düğmeleri bulunmaz

#### Scenario: AC-featured-comment-019 Silinmiş yorumu seçme
- **GIVEN** yazar sayfadayken yorum sahibi yorumunu silmiştir
- **WHEN** yazar o kartta `Öne çıkar` düğmesine basar
- **THEN** `.error-messages` listesinde `Yorum bulunamadı` görünür

### Requirement: Bildirimler sayfasında öne çıkarma bildirimi
Web uygulaması, `pick` bildirimini `<username>, <başlık> makalesinde yorumunuzu öne çıkardı` metniyle ve makale sayfasına giden linkle göstermelidir (SHALL).

#### Scenario: AC-featured-comment-020 Bildirim makaleye götürür
- **GIVEN** kullanıcının yorumu makale yazarınca seçilmiştir
- **WHEN** kullanıcı bildirimler sayfasını açıp bu bildirime tıklar
- **THEN** bildirimde `<yazar>, <başlık> makalesinde yorumunuzu öne çıkardı` metni görünür
- **AND** `/article/<slug>` sayfası açılır
