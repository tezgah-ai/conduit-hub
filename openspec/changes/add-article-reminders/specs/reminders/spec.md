## Purpose
Giriş yapmış kullanıcının bir yazı için ileri bir güne hatırlatma kurmasını, hatırlatmalarını yönetmesini ve zamanı gelince bildirim almasını tanımlar.

## ADDED Requirements

### Requirement: Hatırlatma kurma
Sistem, geçerli token'lı `PUT /api/articles/<slug>/reminder` isteğiyle yayımlanmış yazıya `reminder.remindAt` anında bir hatırlatma kurmalıdır (SHALL). Kullanıcının bir yazıda en çok bir hatırlatması olur; yenisi eskisinin yerine geçmelidir (MUST). `GET` aynı adreste hatırlatmayı, yoksa `null` döndürmelidir (MUST).

#### Scenario: AC-reminders-001 Hatırlatma kurulur
- **GIVEN** oturumlu kullanıcı ve yayımlanmış bir yazı vardır, hatırlatma kurulmamıştır
- **WHEN** kullanıcı önce `GET`, sonra yarını gösteren `{"reminder": {"remindAt": <an>}}` gövdesiyle `PUT`, sonra yine `GET` gönderir
- **THEN** ilk `GET` cevabının gövdesi `{"reminder": null}` olur
- **AND** `PUT` 200 döner ve `reminder.remindAt` alanı gönderilen andır
- **AND** `reminder.article` alanı `{"slug": <slug>, "title": <title>}` olur
- **AND** ikinci `GET` cevabının `reminder.remindAt` alanı gönderilen andır

#### Scenario: AC-reminders-002 Yenisi eskisinin yerine geçer
- **GIVEN** kullanıcının bir yazıda yarına hatırlatması vardır
- **WHEN** aynı yazıya bir hafta sonrası için `PUT` gönderir ve `GET /api/user/reminders` çağırır
- **THEN** `remindersCount` alanı `1` olur
- **AND** `reminders[0].remindAt` alanı ikinci andır

### Requirement: Geçersiz hatırlatma isteği
Sistem, `remindAt` değeri eksik, saat dilimli ISO 8601 tarih-saat olmayan, geçmişte ya da 366 günden ileride olan isteğe 422 döndürmeli ve mevcut hatırlatmayı değiştirmemelidir (MUST). Olmayan, taslak ya da silinmiş yazı 404, token'sız istek 401 almalıdır (MUST).

#### Scenario: AC-reminders-003 Geçersiz an
- **GIVEN** kullanıcının bir yazıda yarına hatırlatması vardır
- **WHEN** `remindAt` olarak geçmiş bir an, 400 gün sonrası, `"yarın"` metni, saat dilimsiz bir an ve `5` sayısı ayrı ayrı gönderilir
- **THEN** her istek 422 ve `{"errors": {"remindAt": ["is invalid"]}}` döner
- **AND** `GET` cevabındaki `remindAt` alanı ilk kurulan andır

#### Scenario: AC-reminders-004 Alan eksik
- **GIVEN** oturumlu kullanıcı ve yayımlanmış bir yazı vardır
- **WHEN** `{"reminder": {}}` gövdesiyle `PUT` gönderilir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"remindAt": ["can't be blank"]}}` olur

#### Scenario: AC-reminders-005 Yazı hatırlatmaya uygun değil
- **GIVEN** kullanıcının kendi taslağı ve silinmiş yazısı vardır
- **WHEN** bu ikisine ve olmayan bir `slug` değerine geçerli gövdeyle `PUT` gönderir
- **THEN** üç istek de 404 döner

#### Scenario: AC-reminders-006 Oturumsuz istek
- **GIVEN** yayımlanmış bir yazı vardır
- **WHEN** token olmadan yazının `reminder` adresine `GET`, `PUT`, `DELETE` ve `GET /api/user/reminders` gönderilir
- **THEN** dört istek de 401 döner

### Requirement: Hatırlatmaları listeleme ve silme
Sistem, `GET /api/user/reminders` isteğine yalnızca token sahibinin bekleyen hatırlatmalarını en yakın zamandan uzağa `reminders`, toplamı `remindersCount` alanında döndürmeli; `limit` (varsayılan 20) ve `offset` uygulamalıdır (SHALL). Yazının `reminder` adresine `DELETE`, hatırlatma olsun olmasın 204 dönmelidir (MUST).

#### Scenario: AC-reminders-007 Sıra, sahiplik ve sayfalama
- **GIVEN** `ali` önce `A` yazısına bir hafta sonrası, sonra `B` yazısına yarın için hatırlatma kurmuş, `ayse` da `A` yazısına kurmuştur
- **WHEN** `ali` `GET /api/user/reminders` ve `GET /api/user/reminders?limit=1&offset=1` çağırır
- **THEN** ilk cevapta yazı başlıkları sırasıyla `B`, `A` olur ve `remindersCount` alanı `2` olur
- **AND** ikinci cevapta yalnızca `A` bulunur ve `remindersCount` alanı `2` olur

#### Scenario: AC-reminders-008 Silme
- **GIVEN** `ali` ve `ayse` aynı yazıya hatırlatma kurmuştur
- **WHEN** `ali` yazının `reminder` adresine iki kez `DELETE` gönderir
- **THEN** iki istek de 204 döner
- **AND** `ali` kullanıcısının `remindersCount` değeri `0` olur
- **AND** `ayse` kullanıcısının `remindersCount` değeri `1` olur

### Requirement: Zamanı gelen hatırlatmanın bildirimi
Sistem, `remindAt` geçince başka bir istek gerekmeden kullanıcıya `type` değeri `reminder`, `actor` değeri kendisi, `article` değeri yazı, `createdAt` değeri `remindAt` olan tek bir okunmamış bildirim göstermeli ve hatırlatmayı bekleyenlerden çıkarmalıdır (SHALL). Silinen hatırlatma bildirilmemelidir (MUST NOT).

#### Scenario: AC-reminders-009 Zamanı gelen hatırlatma bildirilir
- **GIVEN** kullanıcı birkaç saniye sonrasına hatırlatma kurmuştur
- **WHEN** zamanından önce, sonra da zamanı geçince iki kez `GET /api/notifications` çağırır
- **THEN** ilk cevapta `notificationsCount` alanı `0` olur
- **AND** sonraki iki cevapta `notificationsCount` alanı `1` olur
- **AND** bildirimin `type` alanı `reminder`, `createdAt` alanı seçilen an, `read` alanı `false` olur
- **AND** bildirimin `actor.username` alanı kullanıcının kendisi, `article.slug` alanı yazınındır
- **AND** `GET /api/user/reminders` cevabında `remindersCount` alanı `0` olur

#### Scenario: AC-reminders-010 Silinen ya da ertelenen hatırlatma bildirilmez
- **GIVEN** kullanıcı iki yazıya birkaç saniye sonrasına hatırlatma kurmuştur
- **WHEN** birincisini siler, ikincisini yarına yeniden kurar ve ilk zaman geçince `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `0` olur

### Requirement: Silinen yazının hatırlatması
Sistem, silinmiş yazının hatırlatmasını listelememeli ve bildirmemelidir (MUST NOT). Yazı, hatırlatma zamanından önce geri getirilirse hatırlatma geçerli kalmalı (SHALL); zamanı yazı silinmişken geçen hatırlatma geri getirmeden sonra da bildirilmemelidir (MUST NOT).

#### Scenario: AC-reminders-011 Zamanı silinmişken geçer
- **GIVEN** kullanıcı bir yazıya birkaç saniye sonrasına hatırlatma kurmuş, yazar yazıyı silmiştir
- **WHEN** zaman geçince kullanıcı `GET /api/notifications` çağırır, yazar yazıyı geri getirir ve kullanıcı yeniden çağırır
- **THEN** iki cevapta da `notificationsCount` alanı `0` olur
- **AND** `GET /api/user/reminders` cevabında `remindersCount` alanı `0` olur

#### Scenario: AC-reminders-012 Zamanından önce geri getirilir
- **GIVEN** kullanıcının bir yazıda yarına hatırlatması vardır ve yazar yazıyı silmiştir
- **WHEN** kullanıcı `GET /api/user/reminders` çağırır, yazar yazıyı geri getirir ve kullanıcı yeniden çağırır
- **THEN** ilk cevapta `remindersCount` alanı `0` olur
- **AND** ikinci cevapta `remindersCount` alanı `1` olur

### Requirement: Yazı sayfasında Hatırlat
Web uygulaması, oturumlu kullanıcıya yayımlanmış yazının `İşlemler` çubuğunda `Hatırlat` düğmesi göstermeli, oturumsuz ziyaretçide ve taslakta göstermemelidir (SHALL). Açılan panel `Yarın`, `Haftaya`, `input[name="remindDate"]` ve `Kur` sunmalı; seçilen günün yerel saatle 09:00'una hatırlatma kurmalıdır (MUST).

#### Scenario: AC-reminders-013 Yarın ve haftaya
- **GIVEN** oturumlu kullanıcı yayımlanmış bir yazının sayfasındadır
- **WHEN** `Hatırlat` panelinde `Yarın` butonuna basar, API'den hatırlatmayı okur, sonra paneldeki `Haftaya` butonuna basar
- **THEN** ilk okunan `remindAt` yarının yerel 09:00'udur
- **AND** ikinci basıştan sonra `remindAt` bugünden yedi gün sonrasının yerel 09:00'udur
- **AND** panelde `Hatırlatma kuruldu` metni görünür

#### Scenario: AC-reminders-014 Seçilen gün
- **GIVEN** oturumlu kullanıcı `Hatırlat` panelini açmıştır
- **WHEN** `remindDate` alanına on gün sonrasını yazıp `Kur` butonuna basar ve sayfayı yenileyip paneli yeniden açar
- **THEN** API'deki `remindAt` seçilen günün yerel 09:00'udur
- **AND** yenilemeden sonra `remindDate` alanının değeri seçilen gündür
- **AND** panelde `Hatırlatmayı sil` butonu görünür

#### Scenario: AC-reminders-015 Gün seçilmeden ya da geçersiz gün
- **GIVEN** oturumlu kullanıcı `Hatırlat` panelini açmıştır
- **WHEN** `remindDate` boşken ve sonra bugünün tarihi yazılıyken `Kur` butonuna basar
- **THEN** API'de hatırlatma oluşmaz
- **AND** panelde `Yarın ya da sonrası için bir gün seçin` metni görünür

#### Scenario: AC-reminders-016 Panelden silme
- **GIVEN** kullanıcının yazıda hatırlatması vardır ve paneli açmıştır
- **WHEN** `Hatırlatmayı sil` butonuna basar
- **THEN** `Hatırlatmayı sil` butonu kaybolur
- **AND** API'deki hatırlatma `null` olur

#### Scenario: AC-reminders-017 İstek başarısız
- **GIVEN** `PUT` hatırlatma isteği 500 döner
- **WHEN** kullanıcı panelde `Yarın` butonuna basar
- **THEN** `İstek tamamlanamadı` metni görünür
- **AND** `Hatırlatma kuruldu` metni görünmez

#### Scenario: AC-reminders-018 Ziyaretçi ve telefon ekranı
- **GIVEN** yayımlanmış bir yazı vardır ve görünüm 360x740 px'tir
- **WHEN** ziyaretçi ve oturumlu kullanıcı sayfayı ayrı ayrı açar, kullanıcı `Hatırlat` düğmesine basar
- **THEN** ziyaretçide `Hatırlat` düğmesi bulunmaz
- **AND** kullanıcıda `Yarın`, `Haftaya`, `remindDate` alanı ve `Kur` görünüm alanının içindedir

### Requirement: Hatırlatmalarım sayfası
Web uygulaması, `Okuma Listesi` sayfasında `/reminders` adresine giden `Hatırlatmalarım` linkini göstermelidir (SHALL). Sayfa hatırlatmaları `.reminder-item` öğelerinde yazı linki, gün ve `Sil` butonuyla, sayfa başına 20 göstermeli; yoksa `.empty-feed-message` görünmeli, oturumsuz ziyaretçi `/login` sayfasına yönlendirilmelidir (MUST).

#### Scenario: AC-reminders-019 Listeleme ve silme
- **GIVEN** kullanıcının iki yazıda hatırlatması vardır
- **WHEN** `Okuma Listesi` sayfasında `Hatırlatmalarım` linkine tıklar ve ilk öğede `Sil` butonuna basar
- **THEN** adres `/reminders` olur
- **AND** sayfada yalnızca uzak tarihli yazının `.reminder-item` öğesi kalır
- **AND** `remindersCount` değeri `1` olur

#### Scenario: AC-reminders-020 Boş sayfa ve oturumsuz ziyaretçi
- **GIVEN** hatırlatması olmayan bir kullanıcı ve oturumsuz bir ziyaretçi vardır
- **WHEN** ikisi `/reminders` adresini açar
- **THEN** kullanıcıda `.empty-feed-message` görünür
- **AND** ziyaretçinin adresi `/login` olur

### Requirement: Hatırlatma bildiriminin görünümü
Web uygulaması, `reminder` bildirimini `/notifications` sayfasında `Hatırlatma: <title>` metinli, `/article/<slug>` adresine giden bir `.notification-item` öğesi olarak göstermelidir (SHALL).

#### Scenario: AC-reminders-021 Bildirim yazıya götürür
- **GIVEN** kullanıcının zamanı gelmiş bir hatırlatması vardır
- **WHEN** `/notifications` adresini açıp `.notification-item` içindeki linke tıklar
- **THEN** tıklanan linkin metni `Hatırlatma: <title>` olur
- **AND** adres `/article/<slug>` olur
