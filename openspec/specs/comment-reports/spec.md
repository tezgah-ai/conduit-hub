# comment-reports Specification

## Purpose

Giriş yapmış kullanıcının bir yorumu nedenini seçerek şikâyet etmesini ve makale yazarının kendi makalesindeki şikâyetleri, şikâyet edeni görmeden yönetmesini tanımlar.

## Requirements

### Requirement: Yorumu şikâyet etme
Sistem, geçerli token'lı `POST /api/articles/:slug/comments/:id/reports` isteğindeki `report.reason` ile yorumu şikâyet olarak kaydetmeli ve 201 ile `{"report": {"reason": <reason>}}` döndürmelidir (SHALL). Geçerli nedenler `insult`, `harassment`, `spam` ve `other` değerleridir (MUST). Comment döndüren bütün cevaplarda `reported`, yalnızca isteği yapan yorumu şikâyet etmişse `true` olmalıdır (MUST).

#### Scenario: AC-comment-reports-001 Başkasının yorumunu şikâyet etme
- **GIVEN** bir makalede `ali` kullanıcısının yorumu vardır ve `veli` giriş yapmıştır
- **WHEN** `veli` `POST /api/articles/:slug/comments/:id/reports` isteğini `{"report": {"reason": "insult"}}` gövdesiyle gönderir
- **THEN** HTTP status 201 döner
- **AND** gövde `{"report": {"reason": "insult"}}` olur
- **AND** `veli` kullanıcısının yorum listesinde yorumun `reported` alanı `true` olur
- **AND** `ali` kullanıcısının, makale yazarının ve oturumsuz istemcinin yorum listesinde `reported` alanı `false` olur

#### Scenario: AC-comment-reports-002 Öteki nedenler ve cevap yorumu
- **GIVEN** bir makalede iki yorum ve birinci yoruma başkasının yazdığı bir cevap vardır
- **WHEN** kullanıcı bu üç yorumu sırayla `harassment`, `spam` ve `other` nedenleriyle şikâyet eder
- **THEN** üç istek de HTTP status 201 döner

### Requirement: Aynı yorum ikinci kez şikâyet edilemez
Sistem, kullanıcının daha önce şikâyet ettiği yorum için gönderdiği şikâyete, nedeni farklı olsa da, 422 ve `{"errors": {"report": ["already exists"]}}` döndürmeli ve yeni şikâyet kaydetmemelidir (SHALL). Aynı anda gelen iki istekten yalnızca biri kaydedilmeli, sunucu hatası dönmemelidir (MUST).

#### Scenario: AC-comment-reports-003 İkinci şikâyet reddedilir
- **GIVEN** `veli` bir yorumu `insult` nedeniyle şikâyet etmiştir
- **WHEN** `veli` aynı yorumu `spam` nedeniyle yeniden şikâyet eder
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"report": ["already exists"]}}` olur
- **AND** makale yazarının şikâyet listesinde yorumun `reasons` alanı `{"insult": 1}` olur

#### Scenario: AC-comment-reports-004 Aynı anda iki şikâyet
- **GIVEN** `veli` henüz şikâyet etmediği bir yorum görmektedir
- **WHEN** `veli` bu yorum için aynı şikâyet isteğini aynı anda iki kez gönderir
- **THEN** isteklerden biri HTTP status 201, öteki 422 döner
- **AND** makale yazarının şikâyet listesinde yorumun `reasons` alanı `{"insult": 1}` olur

### Requirement: Şikâyet nedeni doğrulaması
Sistem, `report.reason` eksik, `null` ya da boş string ise 422 ve `{"errors": {"reason": ["can't be blank"]}}`, dört geçerli neden dışındaki her değer için 422 ve `{"errors": {"reason": ["is invalid"]}}` döndürmeli, şikâyet kaydetmemelidir (SHALL).

#### Scenario: AC-comment-reports-005 Eksik ve geçersiz neden
- **GIVEN** başkasının bir yorumu vardır ve kullanıcı giriş yapmıştır
- **WHEN** kullanıcı `{}`, `{"report": {"reason": ""}}`, `{"report": {"reason": "Insult"}}`, `{"report": {"reason": "  "}}` ve `{"report": {"reason": 5}}` gövdeleriyle şikâyet gönderir
- **THEN** beş istek de HTTP status 422 döner
- **AND** ilk iki cevabın gövdesi `{"errors": {"reason": ["can't be blank"]}}` olur
- **AND** son üç cevabın gövdesi `{"errors": {"reason": ["is invalid"]}}` olur
- **AND** makale yazarının şikâyet listesi `{"reports": []}` olur

### Requirement: Kimin neyi şikâyet edebileceği
Sistem, şikâyet isteğinde token yoksa ya da geçersizse 401, makale yoksa, taslaksa ya da silinmişse 404, isteği yapanın o makalede görebildiği bu `id` ile yorum yoksa 404, isteği yapan yorumun sahibi ya da makalenin yazarıysa 403 `{"errors": {"comment": ["forbidden"]}}` döndürmelidir (SHALL). Kontroller bu sırayla, neden doğrulamasından önce yapılmalıdır (MUST).

#### Scenario: AC-comment-reports-006 Oturumsuz şikâyet
- **GIVEN** bir makalede bir yorum vardır
- **WHEN** istemci `Authorization` header'ı olmadan şikâyet gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is missing"]}}` olur

#### Scenario: AC-comment-reports-007 Kendi yorumu ve kendi makalesi
- **GIVEN** bir makalede başka bir kullanıcının yorumu vardır
- **WHEN** yorum sahibi ve makalenin yazarı bu yorumu ayrı ayrı şikâyet eder
- **THEN** iki istek de HTTP status 403 döner
- **AND** iki cevabın gövdesi `{"errors": {"comment": ["forbidden"]}}` olur
- **AND** makale yazarının şikâyet listesi `{"reports": []}` olur

#### Scenario: AC-comment-reports-008 Olmayan yorum ve makale
- **GIVEN** A ve B makaleleri ve A makalesinde bir yorum vardır
- **WHEN** kullanıcı şikâyeti B makalesiyle bu yorumun `id` değerine, A makalesiyle `abc` değerine ve `no-such-article` makalesine gönderir
- **THEN** ilk iki istek HTTP status 404 ve `{"errors": {"comment": ["not found"]}}` döner
- **AND** üçüncü istek HTTP status 404 ve `{"errors": {"article": ["not found"]}}` döner

#### Scenario: AC-comment-reports-009 Görünmeyen gizli yorum
- **GIVEN** makale yazarı bir yorumu gizlemiştir
- **WHEN** ne yazar ne yorum sahibi olan bir kullanıcı bu yorumu şikâyet eder
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"comment": ["not found"]}}` olur

#### Scenario: AC-comment-reports-010 Kapalı makalede ve engelliyken şikâyet
- **GIVEN** yazar makalesindeki bir yorumdan sonra makaleyi yorumlara kapatmış ve `veli` kullanıcısını engellemiştir
- **WHEN** `veli` bu yorumu şikâyet eder
- **THEN** HTTP status 201 döner

### Requirement: Makale yazarının şikâyetleri görmesi
Sistem, makale yazarının `GET /api/articles/:slug/comment-reports` isteğine 200 ile `{"reports": [{"commentId": <id>, "reasons": {<reason>: <sayı>}}]}` döndürmelidir (SHALL). Listede yalnızca açık şikâyeti olan yorumlar `commentId` sırasıyla yer almalıdır (MUST). Cevap, şikâyet edeni tanıtan hiçbir bilgi içermemelidir (MUST NOT).

#### Scenario: AC-comment-reports-011 Yazar şikâyetleri kimliksiz görür
- **GIVEN** yazarın makalesindeki birinci yorumu iki kullanıcı `insult`, bir kullanıcı `spam` nedeniyle şikâyet etmiştir ve ikinci yorum şikâyet edilmemiştir
- **WHEN** yazar `GET /api/articles/:slug/comment-reports` çağırır
- **THEN** HTTP status 200 döner
- **AND** gövde yalnızca birinci yorumun `{"commentId": <id>, "reasons": {"insult": 2, "spam": 1}}` öğesini içeren `reports` dizisidir
- **AND** cevap metninde şikâyet eden üç kullanıcının username'i geçmez

### Requirement: Şikâyeti kapatma
Sistem, makale yazarının `DELETE /api/articles/:slug/comments/:id/reports` isteğiyle o yorumun bütün açık şikâyetlerini kapatmalı ve açık şikâyet olmasa da 204 döndürmelidir (SHALL). Yorum silinmemeli ve gizlenmemelidir (MUST NOT). Kapatılan şikâyeti gönderen aynı yorumu yeniden şikâyet edememelidir (MUST NOT).

#### Scenario: AC-comment-reports-012 Yazar şikâyeti kapatır
- **GIVEN** yazarın makalesinde şikâyet edilmiş bir yorum vardır
- **WHEN** yazar `DELETE /api/articles/:slug/comments/:id/reports` isteğini iki kez gönderir
- **THEN** iki istek de HTTP status 204 döner
- **AND** yazarın şikâyet listesi `{"reports": []}` olur
- **AND** oturumsuz yorum listesinde yorum durur

#### Scenario: AC-comment-reports-013 Kapatmadan sonra yeni şikâyet
- **GIVEN** `veli` kullanıcısının `insult` şikâyetini yazar kapatmıştır
- **WHEN** önce `veli`, sonra `ayse` aynı yorumu `spam` nedeniyle şikâyet eder
- **THEN** `veli` kullanıcısının isteği HTTP status 422 döner
- **AND** `ayse` kullanıcısının isteği HTTP status 201 döner
- **AND** yazarın şikâyet listesinde yorumun `reasons` alanı `{"spam": 1}` olur

### Requirement: Şikâyetleri yalnızca makale yazarı yönetir
Sistem, şikâyet listeleme ve kapatma isteklerinde token yoksa ya da geçersizse 401, makale yoksa, taslaksa ya da silinmişse 404, kapatmada o makalede bu `id` ile yorum yoksa 404, isteği yapan makalenin yazarı değilse 403 `{"errors": {"comment": ["forbidden"]}}` döndürmeli, şikâyetleri değiştirmemelidir (SHALL). Kontroller bu sırayla yapılmalıdır (MUST).

#### Scenario: AC-comment-reports-014 Oturumsuz ve yetkisiz erişim
- **GIVEN** şikâyet edilmiş bir yorum vardır
- **WHEN** oturumsuz istemci, yorum sahibi ve şikâyet eden kullanıcı listeleme ve kapatma isteklerini ayrı ayrı gönderir
- **THEN** oturumsuz iki istek HTTP status 401 döner
- **AND** öteki dört istek HTTP status 403 ve `{"errors": {"comment": ["forbidden"]}}` döner
- **AND** yazarın şikâyet listesinde yorum durur

#### Scenario: AC-comment-reports-015 Olmayan makale ve yorum
- **GIVEN** yazarın bir makalesi vardır
- **WHEN** yazar `no-such-article` makalesinin şikâyet listesini ister ve kendi makalesinde `abc` yorumunun şikâyetlerini kapatır
- **THEN** ilk istek HTTP status 404 ve `{"errors": {"article": ["not found"]}}` döner
- **AND** ikinci istek HTTP status 404 ve `{"errors": {"comment": ["not found"]}}` döner

### Requirement: Şikâyetlerin ömrü
Silinen yorumun ve hesabı silinen kullanıcının gönderdiği şikâyetler şikâyet listesinden kalkmalı, şikâyet edilmiş yorum ve şikâyet eden hesap silinebilmelidir (SHALL). Yorum düzenlendiğinde ya da gizlendiğinde açık şikâyetleri korunmalıdır (MUST).

#### Scenario: AC-comment-reports-016 Şikâyet edilmiş yorumu silme
- **GIVEN** yazarın makalesinde şikâyet edilmiş bir yorum vardır
- **WHEN** yazar `DELETE /api/articles/:slug/comments/:id` çağırır
- **THEN** HTTP status 204 döner
- **AND** yazarın şikâyet listesi `{"reports": []}` olur

#### Scenario: AC-comment-reports-017 Şikâyet edenin hesabı silinir
- **GIVEN** bir yorumu yalnızca `veli` şikâyet etmiştir
- **WHEN** `veli` hesabını siler
- **THEN** hesap silme isteği HTTP status 204 döner
- **AND** yazarın şikâyet listesi `{"reports": []}` olur

#### Scenario: AC-comment-reports-018 Düzenleme ve gizleme şikâyeti korur
- **GIVEN** bir yorum `insult` nedeniyle şikâyet edilmiştir
- **WHEN** sahibi yorumun metnini değiştirir, ardından makale yazarı yorumu gizler
- **THEN** yazarın şikâyet listesinde yorumun `reasons` alanı `{"insult": 1}` olur

### Requirement: Sayfadan şikâyet etme
Web uygulaması, oturumlu kullanıcıya başkasının yorum kartında `Şikâyet Et` düğmesi göstermeli; düğme `Hakaret`, `Taciz`, `Spam`, `Diğer` seçeneklerini, `Gönder` ve `Vazgeç` düğmelerini açmalıdır (SHALL). Şikâyet edilen yorumda düğme yerine `Şikâyet edildi` yazmalıdır (MUST). Makale yazarına, yorum sahibine ve ziyaretçiye düğme gösterilmemelidir (MUST NOT).

#### Scenario: AC-comment-reports-019 Nedeni seçip şikâyet etme
- **GIVEN** oturumlu kullanıcı başkasının yorumunun olduğu makale sayfasındadır
- **WHEN** `Şikâyet Et` düğmesine basar, `Hakaret` seçeneğini seçip `Gönder` düğmesine basar
- **THEN** yorum kartında sayfa yenilenmeden `Şikâyet edildi` yazısı görünür
- **AND** yorum kartında `Şikâyet Et` düğmesi bulunmaz
- **AND** sayfa yenilendikten sonra `Şikâyet edildi` yazısı görünür

#### Scenario: AC-comment-reports-020 Neden seçmeden gönderilemez ve vazgeçilir
- **GIVEN** oturumlu kullanıcı başkasının yorumunda `Şikâyet Et` düğmesine basmıştır ve neden seçmemiştir
- **WHEN** `Vazgeç` düğmesine basmadan önce ve bastıktan sonra karta bakar
- **THEN** basmadan önce `Gönder` düğmesi devre dışıdır
- **AND** bastıktan sonra seçenekler kapanır ve `Şikâyet Et` düğmesi görünür
- **AND** makale yazarının şikâyet listesi `{"reports": []}` olur

#### Scenario: AC-comment-reports-021 Düğme gösterilmeyenler
- **GIVEN** bir makalede bir kullanıcının yorumu vardır
- **WHEN** makalenin yazarı, yorum sahibi ve oturumsuz ziyaretçi makale sayfasını ayrı ayrı açar
- **THEN** üçünün de gördüğü yorum kartında `Şikâyet Et` düğmesi bulunmaz

#### Scenario: AC-comment-reports-022 Başka yerde zaten şikâyet edilmiş yorum
- **GIVEN** kullanıcı makale sayfasını açtıktan sonra aynı yorumu API ile şikâyet etmiştir
- **WHEN** sayfayı yenilemeden aynı yorumu sayfadan şikâyet eder
- **THEN** `.error-messages` listesinde `Bu yorumu zaten şikâyet ettiniz` görünür

### Requirement: Sayfada şikâyetleri yönetme
Web uygulaması, makale yazarına açık şikâyeti olan yorumun kartında nedenleri sayılarıyla `Şikâyet: Hakaret (2), Spam (1)` biçiminde ve `Şikâyeti Kapat` düğmesini göstermelidir (SHALL). Sıra `Hakaret`, `Taciz`, `Spam`, `Diğer` olmalıdır (MUST). Bunlar başkasına gösterilmemeli, şikâyet edenin adı yazılmamalıdır (MUST NOT).

#### Scenario: AC-comment-reports-023 Yazar şikâyetleri sayfada görür
- **GIVEN** yazarın makalesindeki bir yorumu iki kullanıcı `insult`, bir kullanıcı `spam` nedeniyle şikâyet etmiştir
- **WHEN** yazar makale sayfasını açar
- **THEN** yorum kartında `Şikâyet: Hakaret (2), Spam (1)` yazısı ve `Şikâyeti Kapat` düğmesi görünür
- **AND** yorum kartında şikâyet edenlerin username'leri görünmez

#### Scenario: AC-comment-reports-024 Başkası şikâyetleri görmez
- **GIVEN** bir yorum şikâyet edilmiştir
- **WHEN** yorum sahibi ve oturumsuz ziyaretçi makale sayfasını ayrı ayrı açar
- **THEN** sayfada `Şikâyet:` ile başlayan yazı bulunmaz
- **AND** sayfada `Şikâyeti Kapat` düğmesi bulunmaz

#### Scenario: AC-comment-reports-025 Yazar şikâyeti sayfadan kapatır
- **GIVEN** makale yazarı şikâyet edilmiş bir yorumun olduğu makale sayfasındadır
- **WHEN** `Şikâyeti Kapat` düğmesine basar
- **THEN** şikâyet yazısı ve düğme sayfa yenilenmeden kalkar
- **AND** yorum kartı durur

#### Scenario: AC-comment-reports-026 Yazar şikâyet edilen yorumu sayfadan siler
- **GIVEN** makale yazarı şikâyet edilmiş bir yorumun olduğu makale sayfasındadır
- **WHEN** yorum kartındaki `.ion-trash-a` simgesine tıklar
- **THEN** yorum sayfa yenilenmeden listeden kalkar
- **AND** yazarın şikâyet listesi `{"reports": []}` olur

#### Scenario: AC-comment-reports-027 Telefonda taşma olmaz
- **GIVEN** 360 px genişlikteki ekranda oturumlu kullanıcı başkasının yorumunun olduğu makale sayfasındadır
- **WHEN** `Şikâyet Et` düğmesine basar
- **THEN** dört neden seçeneği ile `Gönder` ve `Vazgeç` düğmeleri yorum bölümünün içinde görünür
- **AND** sayfada yatay kaydırma oluşmaz
