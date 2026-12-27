## Purpose
Yazarın sildiği makaleyi 30 gün içinde `/settings` sayfasındaki `Silinen yazılar` bölümünden bağlı kayıtlarıyla birlikte geri getirmesini, bu sürede makalenin başka hiçbir yerde görünmemesini tanımlar.

## ADDED Requirements

### Requirement: Silinen yazıların listesi
Sistem, silinen makaleyi (taslaklar dahil) 30 gün saklamalı ve `GET /api/user/deleted-articles` isteğine 200 ile isteği yapanın silinen bütün makalelerini, son silinen önce, döndürmelidir (SHALL). Cevap `{"articles": [{slug, title, draft, deletedAt, purgeAt}], "articlesCount": n}` biçiminde olmalı, `purgeAt` `deletedAt`'ten 30 gün sonrası olmalıdır (MUST).

#### Scenario: AC-article-trash-001 Silinen makale listede görünür
- **GIVEN** yeni bir yazarın yayımlanmış bir makalesi vardır
- **WHEN** yazar makaleyi `DELETE /api/articles/:slug` ile siler ve `GET /api/user/deleted-articles` çağırır
- **THEN** HTTP status 200 döner
- **AND** `articlesCount` alanı `1` olur
- **AND** `articles[0]` öğesinin `slug`, `title` ve `draft` alanları makalenin değerleridir
- **AND** `articles[0].purgeAt` değeri `articles[0].deletedAt` değerinden 30 gün sonrasıdır

#### Scenario: AC-article-trash-002 Sıra ve sahiplik
- **GIVEN** yeni bir yazar sırayla `A` ve `B` makalelerini silmiş, başka bir kullanıcı da kendi `C` makalesini silmiştir
- **WHEN** yazar `GET /api/user/deleted-articles` çağırır
- **THEN** `articles` alanı sırasıyla `B` ve `A` makalelerinden oluşur
- **AND** `articlesCount` alanı `2` olur

### Requirement: Silinen yazı görünmez
Sistem, silinen makaleyi yazarı dahil herkese, `/api/articles/:slug` ve alt adreslerinde güncel ya da eski `slug` ile gelen isteklerde yokmuş gibi 404 `{"errors": {"article": ["not found"]}}` ile yanıtlamalıdır (SHALL). Silinen makale listelerde, aramada, etiket sayılarında, bildirimlerde ve dışa aktarmada görünmemeli ve sayılmamalıdır (MUST NOT).

#### Scenario: AC-article-trash-003 Linki bilen de açamaz
- **GIVEN** başlığı bir kez değiştirilmiş, yorumlu bir makale silinmiştir
- **WHEN** yazar, başka bir kullanıcı ve oturumsuz istemci makaleyi ve yorumlarını eski ve güncel `slug` ile ister
- **THEN** her cevapta HTTP status 404 döner
- **AND** her gövde `{"errors": {"article": ["not found"]}}` olur

#### Scenario: AC-article-trash-004 Silinen makalede işlem yapılamaz
- **GIVEN** bir makale silinmiştir
- **WHEN** yazar `PUT` ve `DELETE /api/articles/:slug`, başka bir kullanıcı favori, yorum ve okuma listesine ekleme isteklerini gönderir
- **THEN** her cevapta HTTP status 404 döner

#### Scenario: AC-article-trash-005 Listelerde ve etiketlerde yoktur
- **GIVEN** bir kullanıcının takip ettiği, favorilediği ve okuma listesine eklediği, benzersiz etiketli ve benzersiz başlıklı makale silinmiştir
- **WHEN** bu kullanıcı genel listeyi (etiket, yazar, `favorited` ve `q` süzgeçleriyle), kişisel akışını, okuma listesini ve `GET /api/tags` adresini ister
- **THEN** hiçbir makale listesinde bu makale bulunmaz
- **AND** süzgeçli listelerin `articlesCount` alanı `0` olur
- **AND** `GET /api/tags` cevabında benzersiz etiket bulunmaz

#### Scenario: AC-article-trash-006 Silinen taslak
- **GIVEN** yazar bir taslağını silmiştir
- **WHEN** yazar `GET /api/articles/drafts` ve `GET /api/user/deleted-articles` çağırır
- **THEN** taslak listesinde bu makale bulunmaz
- **AND** silinen yazılar listesinde `draft` alanı `true` olarak bulunur

#### Scenario: AC-article-trash-007 Bildirimler gizlenir
- **GIVEN** bir takipçinin yazarın makalesinden bir bildirimi, yazarın da aynı makaledeki yorum ve favoriden bildirimleri vardır
- **WHEN** yazar makaleyi siler ve iki kullanıcı `GET /api/notifications` çağırır
- **THEN** iki cevapta da bu makaleye ait bildirim bulunmaz
- **AND** `notificationsCount` ve `unreadCount` alanları bu bildirimleri saymaz

#### Scenario: AC-article-trash-008 Dışa aktarmada yoktur
- **GIVEN** bir okuyucunun yorumlayıp favorilediği, okuduğu ve okuma listesine eklediği makale silinmiştir
- **WHEN** yazar ve okuyucu `GET /api/user/export` çağırır
- **THEN** iki cevapta da HTTP status 200 döner
- **AND** iki cevap metninde de makalenin `slug` ve `title` değerleri geçmez
- **AND** okuyucunun `comments` alanında bu makaledeki yorumu bulunmaz

### Requirement: Silinen yazının geri getirilmesi
Sistem, yazarın `POST /api/user/deleted-articles/:slug/restore` isteğiyle silinen makaleyi geri getirmeli ve 200 ile makale cevabını döndürmelidir (SHALL). Başlık, açıklama, gövde, etiketler, `slug`, eski adresler, zamanlar, taslak durumu, yorumlar, favoriler ve okuyucu sayısı silinmeden önceki gibi olmalıdır (MUST).

#### Scenario: AC-article-trash-009 İçerik ve etkileşimler geri gelir
- **GIVEN** başlığı bir kez değiştirilmiş; etiketli, yorumlu, favorili ve okunmuş bir makale silinmiştir
- **WHEN** yazar `POST /api/user/deleted-articles/<slug>/restore` çağırır
- **THEN** HTTP status 200 döner
- **AND** `article` alanında `slug`, `title`, `description`, `body`, `tagList`, `createdAt`, `updatedAt` ve `favoritesCount` silinmeden önceki değerlerdir
- **AND** `GET /api/articles/:slug/comments` aynı yorumları döner
- **AND** eski `slug` ile `GET /api/articles/:slug` makaleyi döner
- **AND** yazarın `GET /api/articles/:slug/reads` cevabı önceki `readCount` değeridir
- **AND** `GET /api/user/deleted-articles` cevabında makale bulunmaz

#### Scenario: AC-article-trash-010 Listelere ve kayıtlara geri döner
- **GIVEN** yazarın sabitlediği, bir kullanıcının favorileyip okuma listesine eklediği etiketli makale silinmiştir
- **WHEN** yazar makaleyi geri getirir
- **THEN** `GET /api/articles?author=<username>&pinnedFirst=true` cevabında makale ilk sırada ve `pinned` alanı `true` olur
- **AND** kullanıcının `GET /api/user/read-later` cevabında makale bulunur
- **AND** `GET /api/articles?favorited=<username>` cevabında makale bulunur
- **AND** `GET /api/tags` cevabında etiketin sayısı silinmeden önceki değerdir

#### Scenario: AC-article-trash-011 Bildirimler okunma durumuyla döner
- **GIVEN** yazarın silinen makalesindeki yorumdan okunmamış bir bildirimi vardır ve yazar silmeden sonra bütün bildirimlerini okunmuş yapmıştır
- **WHEN** yazar makaleyi geri getirir ve `GET /api/notifications` çağırır
- **THEN** yorum bildirimi listede bulunur
- **AND** bu bildirimin `read` alanı `false` olur

#### Scenario: AC-article-trash-012 Bu arada başka makale sabitlenmiştir
- **GIVEN** yazar sabit `A` makalesini silmiş, sonra `B` makalesini sabitlemiştir
- **WHEN** yazar `A` makalesini geri getirir
- **THEN** `A` makalesinin `pinned` alanı `false` olur
- **AND** `B` makalesinin `pinned` alanı `true` olur

#### Scenario: AC-article-trash-013 Taslak taslak olarak döner
- **GIVEN** takipçisi olan yazar bir taslağını silmiştir
- **WHEN** yazar taslağı geri getirir
- **THEN** `article.draft` alanı `true` olur
- **AND** oturumsuz `GET /api/articles/:slug` 404 döner
- **AND** takipçinin `GET /api/notifications` cevabında bu makaleye ait bildirim bulunmaz

### Requirement: Silinen yazının yayın zamanlaması
Sistem, silinen zamanlanmış taslağı yayımlamamalı ve takipçilere bildirmemelidir (MUST NOT). Geri getirilirken yayın zamanı geçmişse makale zamanlaması silinmiş taslak olarak dönmeli, gelecekteyse zamanlama korunmalıdır (SHALL).

#### Scenario: AC-article-trash-014 Yayın zamanı silinmişken geçer
- **GIVEN** takipçisi olan yazar birkaç saniye sonrasına zamanlanmış bir taslağı silmiş ve yayın zamanı geçmiştir
- **WHEN** yazar taslağı geri getirir
- **THEN** `article.draft` alanı `true` olur
- **AND** `article.publishAt` alanı `null` olur
- **AND** takipçinin `GET /api/notifications` cevabında bu makaleye ait bildirim bulunmaz

#### Scenario: AC-article-trash-015 İleri tarihli zamanlama korunur
- **GIVEN** yazar ileri bir tarihe zamanlanmış bir taslağı silmiştir
- **WHEN** yazar taslağı geri getirir
- **THEN** `article.publishAt` alanı silinmeden önceki değerdir

### Requirement: Geri getirme ve liste kontrolleri
Sistem, silinen yazılar adreslerinde token yoksa ya da geçersizse 401 döndürmelidir (SHALL). Geri getirilmek istenen `slug` isteği yapanın silinen yazılarında yoksa (başkasının, silinmemiş, daha önce geri getirilmiş ya da süresi dolmuş) 404 `{"errors": {"article": ["not found"]}}` dönmeli ve hiçbir makale değişmemelidir (MUST).

#### Scenario: AC-article-trash-016 Başkasının silinen makalesi
- **GIVEN** yazar bir makalesini silmiştir
- **WHEN** başka bir kullanıcı bu makale için geri getirme isteği gönderir
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"article": ["not found"]}}` olur
- **AND** yazarın silinen yazılar listesinde makale durur

#### Scenario: AC-article-trash-017 Oturumsuz istek
- **GIVEN** yazar bir makalesini silmiştir
- **WHEN** istemci listeleme ve geri getirme isteklerini `Authorization` header'ı olmadan gönderir
- **THEN** iki cevapta da HTTP status 401 döner
- **AND** iki gövde de `{"errors": {"token": ["is missing"]}}` olur

#### Scenario: AC-article-trash-018 Silinmiş olmayan makaleyi geri getirme
- **GIVEN** yazar sildiği makaleyi bir kez geri getirmiştir
- **WHEN** aynı geri getirme isteğini yeniden gönderir
- **THEN** HTTP status 404 döner
- **AND** `GET /api/articles/:slug` 200 döner

### Requirement: Hesap silme silinen yazıları da siler
Sistem, hesabı silinen kullanıcının silinmiş makalelerini de beklemeden kalıcı olarak silmelidir (SHALL).

#### Scenario: AC-article-trash-019 Silinen yazısı olan hesap silinir
- **GIVEN** başkasının yorum yaptığı makalesini silmiş bir yazar vardır
- **WHEN** yazar hesabını siler
- **THEN** HTTP status 204 döner
- **AND** başka bir kullanıcının aynı başlıkla oluşturduğu makale silinen makalenin `slug` değerini alır

### Requirement: Ayarlar sayfasında silinen yazılar
Web uygulaması, `/settings` sayfasının `Silinen yazılar` bölümünde her silinen makale için başlığını, kalıcı silinme tarihini ve `Geri Getir` butonunu taşıyan bir `.deleted-article` öğesi, hiç yoksa `Silinen yazı yok` metnini göstermelidir (SHALL). Butona basılınca makale geri gelmeli ve sayfa yenilenmeden listeden çıkmalıdır (MUST). API hataları `.error-messages` listesinde Türkçe görünmelidir (MUST).

#### Scenario: AC-article-trash-020 Ayarlardan geri getirme
- **GIVEN** yazar bir makalesini silmiş ve `/settings` sayfasını açmıştır
- **WHEN** makalenin `.deleted-article` öğesindeki `Geri Getir` butonuna basar
- **THEN** bu makalenin öğesi listeden çıkar
- **AND** adres `/settings` olarak kalır
- **AND** `GET /api/articles/:slug` 200 döner

#### Scenario: AC-article-trash-021 Silinen yazı yok
- **GIVEN** hiç makale silmemiş yeni bir kullanıcı vardır
- **WHEN** `/settings` adresini açar
- **THEN** sayfada `Silinen yazı yok` metni görünür
- **AND** sayfada `.deleted-article` öğesi bulunmaz

#### Scenario: AC-article-trash-022 Bu arada geri getirilmiş
- **GIVEN** yazarın `/settings` sayfasında listelenen makale sayfa açıldıktan sonra API ile geri getirilmiştir
- **WHEN** yazar `Geri Getir` butonuna basar
- **THEN** `.error-messages` listesinde `Makale bulunamadı` görünür
