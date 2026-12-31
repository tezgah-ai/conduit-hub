# draft-links Specification

## Purpose

Yazarın taslağını yayımlamadan önce, iptal edilebilir bir linkle giriş yapmamış kişilere de okutmasını tanımlar.

## Requirements

### Requirement: Paylaşım linki oluşturma
Sistem, yazarın kendi taslağı için `POST /api/articles/:slug/share-link` isteğine 200 ile tahmin edilemez bir token taşıyan `{"shareLink": {"token": ...}}` döndürmelidir (SHALL). Link varsa aynı token dönmelidir (MUST). `GET` aynı adreste linki, link yoksa `{"shareLink": null}` döndürmelidir (MUST).

#### Scenario: AC-draft-links-001 Link oluşturma
- **GIVEN** yazarın bir taslağı vardır
- **WHEN** yazar `POST /api/articles/<slug>/share-link` çağırır
- **THEN** HTTP status 200 döner
- **AND** `shareLink.token` alanı en az 22 karakterlik, yalnızca harf, rakam, `-` ve `_` içeren bir metindir

#### Scenario: AC-draft-links-002 İkinci istek aynı linki döndürür
- **GIVEN** yazar taslağı için link oluşturmuştur
- **WHEN** yazar `POST /api/articles/<slug>/share-link` isteğini yeniden gönderir ve ardından `GET` ile aynı adresi okur
- **THEN** iki cevapta da `shareLink.token` ilk token ile aynıdır

#### Scenario: AC-draft-links-003 Linki olmayan taslak
- **GIVEN** yazarın link oluşturulmamış bir taslağı vardır
- **WHEN** yazar `GET /api/articles/<slug>/share-link` çağırır
- **THEN** HTTP status 200 döner
- **AND** gövde `{"shareLink": null}` olur

### Requirement: Paylaşım linkini yalnızca yazar yönetir
Sistem, `share-link` adresindeki isteklerde token yoksa ya da geçersizse 401, başkasının taslağında 404, başkasının yayımlanmış makalesinde 403 döndürmelidir (SHALL). Yazarın yayımlanmış makalesinde `POST` 422 almalıdır (MUST).

#### Scenario: AC-draft-links-010 Oturumsuz yönetim isteği
- **GIVEN** yazarın bir taslağı vardır
- **WHEN** istemci `GET`, `POST` ya da `DELETE /api/articles/<slug>/share-link` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is missing"]}}` olur

#### Scenario: AC-draft-links-011 Başkasının taslağında link yönetimi
- **GIVEN** yazarın linki olan bir taslağı vardır ve başka bir kullanıcı giriş yapmıştır
- **WHEN** öteki kullanıcı `GET`, `POST` ve `DELETE /api/articles/<slug>/share-link` çağırır
- **THEN** üç cevapta da HTTP status 404 döner
- **AND** üç cevapta da gövde `{"errors": {"article": ["not found"]}}` olur
- **AND** `GET /api/draft-links/<token>` 200 döner

#### Scenario: AC-draft-links-012 Başkasının yayımlanmış makalesi
- **GIVEN** yazarın yayımlanmış bir makalesi vardır ve başka bir kullanıcı giriş yapmıştır
- **WHEN** öteki kullanıcı `POST /api/articles/<slug>/share-link` çağırır
- **THEN** HTTP status 403 döner
- **AND** gövde `{"errors": {"article": ["forbidden"]}}` olur

#### Scenario: AC-draft-links-013 Yayımlanmış makaleye link istenmez
- **GIVEN** yazarın yayımlanmış bir makalesi vardır
- **WHEN** yazar `POST /api/articles/<slug>/share-link` çağırır
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"draft": ["is invalid"]}}` olur

### Requirement: Linkle taslak okuma
Sistem, geçerli bir token ile `GET /api/draft-links/:token` isteğine, `Authorization` header'ına bakmadan 200 ve `article` alanında makalenin güncel `slug`, `title`, `description`, `body`, `tagList`, `draft`, `createdAt`, `updatedAt` ve `author` (`username`, `image`) değerlerini döndürmelidir (SHALL). Cevap `X-Robots-Tag: noindex` header'ı taşımalıdır (MUST).

#### Scenario: AC-draft-links-004 Oturumsuz okuma
- **GIVEN** yazarın linki olan bir taslağı vardır
- **WHEN** istemci `GET /api/draft-links/<token>` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 200 döner
- **AND** `article.title` ve `article.body` taslağın değerleridir
- **AND** `article.author.username` yazarın adıdır
- **AND** `article.draft` alanı `true` olur
- **AND** `X-Robots-Tag` header'ı `noindex` içerir

#### Scenario: AC-draft-links-005 Oturum okumayı etkilemez
- **GIVEN** yazarın linki olan bir taslağı vardır
- **WHEN** istemci `GET /api/draft-links/<token>` isteğini geçersiz bir token header'ı ile ve başka bir kullanıcının token'ı ile gönderir
- **THEN** iki cevapta da HTTP status 200 döner

#### Scenario: AC-draft-links-006 Link güncel hâli gösterir
- **GIVEN** yazar linki olan taslağının başlığını ve gövdesini değiştirmiştir
- **WHEN** istemci aynı token ile `GET /api/draft-links/<token>` çağırır
- **THEN** `article.title` yeni başlıktır
- **AND** `article.body` yeni gövdedir

### Requirement: Paylaşım linkini iptal etme
Sistem, yazarın `DELETE /api/articles/:slug/share-link` isteğine, link olsa da olmasa da 204 döndürmelidir (SHALL). İptal edilen ya da tanınmayan token 404 almalı ve iptalden sonra oluşturulan link yeni bir token taşımalıdır (MUST).

#### Scenario: AC-draft-links-007 Linki iptal etme
- **GIVEN** yazarın linki olan bir taslağı vardır
- **WHEN** yazar `DELETE /api/articles/<slug>/share-link` isteğini iki kez gönderir
- **THEN** iki cevapta da HTTP status 204 döner
- **AND** `GET /api/draft-links/<token>` 404 ve `{"errors": {"shareLink": ["not found"]}}` döner

#### Scenario: AC-draft-links-008 İptalden sonra yeni link
- **GIVEN** yazar taslağının linkini iptal etmiştir
- **WHEN** yazar `POST /api/articles/<slug>/share-link` çağırır
- **THEN** `shareLink.token` eski token'dan farklıdır
- **AND** eski token ile `GET /api/draft-links/<token>` 404 döner

#### Scenario: AC-draft-links-009 Tanınmayan token
- **GIVEN** API çalışıyor
- **WHEN** istemci var olmayan bir token ile ve 1000 karakterlik bir token ile `GET /api/draft-links/<token>` çağırır
- **THEN** iki cevapta da HTTP status 404 döner
- **AND** iki cevapta da gövde `{"errors": {"shareLink": ["not found"]}}` olur

### Requirement: Yayımlanan ve listelenen yazıda link
Sistem, makale yayımlandıktan sonra (zamanlanmış yayım dahil) aynı token'a `draft: false` ve güncel `slug` ile cevap vermelidir (SHALL). Link oluşturmak taslağı hiçbir makale listesine ya da etiket listesine eklememelidir (MUST NOT).

#### Scenario: AC-draft-links-014 Yayımlanan yazının linki
- **GIVEN** yazar linki olan taslağını yeni bir başlıkla yayımlamıştır
- **WHEN** istemci `GET /api/draft-links/<token>` çağırır
- **THEN** `article.draft` alanı `false` olur
- **AND** `article.slug` makalenin güncel `slug`'ıdır

#### Scenario: AC-draft-links-015 Zamanı gelen yazının linki
- **GIVEN** yazar birkaç saniye sonrasına zamanlanmış taslağı için link oluşturmuş ve yayın zamanı geçmiştir
- **WHEN** istemci `GET /api/draft-links/<token>` çağırır
- **THEN** `article.draft` alanı `false` olur

#### Scenario: AC-draft-links-018 Linkli taslak listelerde görünmez
- **GIVEN** yeni bir yazarın yeni bir etiket taşıyan tek yazısı, linki olan bir taslaktır
- **WHEN** istemci `GET /api/articles?author=<username>` ve `GET /api/tags` çağırır
- **THEN** `articlesCount` alanı `0` olur
- **AND** `tags` dizisi o etiketi içermez

### Requirement: Silinen yazıda link
Sistem, silinmiş makalenin token'ına 404 döndürmeli, makale geri getirilince aynı token'ı yeniden çalıştırmalıdır (SHALL). Yazarın hesabı silinince token 404 almalıdır (MUST).

#### Scenario: AC-draft-links-016 Silinen taslağın linki
- **GIVEN** yazar linki olan taslağını silmiştir
- **WHEN** istemci `GET /api/draft-links/<token>` çağırır
- **THEN** HTTP status 404 döner

#### Scenario: AC-draft-links-017 Geri getirilen taslağın linki
- **GIVEN** yazar linki olan taslağını silmiş ve geri getirmiştir
- **WHEN** istemci `GET /api/draft-links/<token>` çağırır
- **THEN** HTTP status 200 döner

#### Scenario: AC-draft-links-019 Hesabı silinen yazarın linki
- **GIVEN** linki olan bir taslağın yazarı hesabını silmiştir
- **WHEN** istemci `GET /api/draft-links/<token>` çağırır
- **THEN** HTTP status 404 döner

### Requirement: Taslak sayfasında paylaşım linki
Web uygulaması, taslağın sayfasında yazara `Paylaşım Linki Oluştur` butonunu; link varsa bunun yerine tam `/draft/<token>` adresini taşıyan `Paylaşım linki` adlı salt okunur alanı, `Paylaşım Linkini Kopyala` ve `Paylaşım Linkini İptal Et` butonlarını göstermelidir (SHALL). Yayımlanmış makalede bunlar gösterilmemeli, link yazdırılmamalıdır (MUST NOT).

#### Scenario: AC-draft-links-020 Yazar sayfadan link oluşturur
- **GIVEN** yazar linki olmayan taslağının sayfasındadır
- **WHEN** `Paylaşım Linki Oluştur` butonuna basar ve sayfayı yeniler
- **THEN** `Paylaşım linki` alanı sitenin adresi ile `/draft/<token>` yolundan oluşan tam adresi gösterir
- **AND** sayfada `Paylaşım Linki Oluştur` butonu bulunmaz

#### Scenario: AC-draft-links-021 Linki kopyalama
- **GIVEN** yazar linki olan taslağının sayfasındadır
- **WHEN** `Paylaşım Linkini Kopyala` butonuna basar
- **THEN** panodaki metin `Paylaşım linki` alanındaki adrestir

#### Scenario: AC-draft-links-022 Sayfadan iptal
- **GIVEN** yazar linki olan taslağının sayfasındadır
- **WHEN** `Paylaşım Linkini İptal Et` butonuna basar
- **THEN** `Paylaşım Linki Oluştur` butonu görünür
- **AND** sayfada `Paylaşım linki` alanı bulunmaz
- **AND** eski `/draft/<token>` adresi `.not-found-page` gösterir

#### Scenario: AC-draft-links-028 Link kâğıtta görünmez
- **GIVEN** yazar linki olan taslağının sayfasındadır
- **WHEN** sayfa yazdırma görünümüne alınır
- **THEN** `Paylaşım linki` alanı görünmez

#### Scenario: AC-draft-links-029 Yayımlanmış makalede paylaşım linki yoktur
- **GIVEN** yazarın yayımlanmış bir makalesi vardır
- **WHEN** yazar makalenin sayfasını açar
- **THEN** sayfada `Paylaşım Linki Oluştur` butonu bulunmaz

### Requirement: Paylaşılan taslak sayfası
Web uygulaması, `/draft/:token` adresinde taslağın başlığını, açıklamasını, yazarını, etiketlerini, biçimlendirilmiş gövdesini ve `Taslak` işaretini yorum ve favori olmadan göstermeli, sayfaya `noindex` robots etiketi koymalıdır (SHALL). Yayımlanmış makalede `/article/<slug>` adresine geçmeli, tanınmayan token'da `Sayfa bulunamadı` göstermelidir (MUST).

#### Scenario: AC-draft-links-023 Ziyaretçi taslağı okur
- **GIVEN** gövdesinde Markdown başlığı olan linkli bir taslak vardır
- **WHEN** oturumsuz ziyaretçi `/draft/<token>` adresini açar
- **THEN** taslağın başlığı ve yazarın adı görünür
- **AND** gövdedeki Markdown başlığı bir başlık öğesi olarak görünür
- **AND** metni `Taslak` olan bir öğe görünür
- **AND** sayfada `textarea[placeholder="Yorum yazın..."]` alanı bulunmaz
- **AND** sayfada `Favorilere Ekle` metinli düğme bulunmaz

#### Scenario: AC-draft-links-024 Arama motorlarına kapalı sayfa
- **GIVEN** linkli bir taslak vardır
- **WHEN** ziyaretçi `/draft/<token>` adresini açar
- **THEN** belgede `meta[name="robots"]` etiketinin `content` değeri `noindex` içerir

#### Scenario: AC-draft-links-025 Yayımlanınca link yazıya gider
- **GIVEN** linkli taslak yayımlanmıştır
- **WHEN** ziyaretçi `/draft/<token>` adresini açar
- **THEN** adres `/article/<slug>` olur
- **AND** belgede `noindex` içeren `meta[name="robots"]` etiketi bulunmaz

#### Scenario: AC-draft-links-026 İptal edilmiş ya da tanınmayan link
- **GIVEN** web uygulaması çalışıyor
- **WHEN** ziyaretçi var olmayan bir token ile `/draft/<token>` adresini açar
- **THEN** `.not-found-page` içinde `Sayfa bulunamadı` metni görünür

#### Scenario: AC-draft-links-027 Telefonda paylaşılan taslak
- **GIVEN** başlığında 100 karakterlik boşluksuz bir metin olan linkli bir taslak vardır
- **WHEN** ziyaretçi `/draft/<token>` adresini 360 piksel genişliğinde açar
- **THEN** sayfa yatay olarak kaymaz

### Requirement: Paylaşılan taslakta yazı kimliği
`GET /api/draft-links/:token` cevabı `article.id` alanında, tek makale cevaplarındaki `article.id` ile aynı tam sayıyı vermelidir (SHALL).

#### Scenario: AC-draft-links-030 Kimlik yayımdan önce ve sonra aynı
- **GIVEN** yazarın linki olan bir taslağı vardır ve oluşturma cevabındaki `article.id` bilinmektedir
- **WHEN** istemci `GET /api/draft-links/<token>` çağırır, yazar taslağı yayımlar ve istemci aynı isteği yeniden gönderir
- **THEN** ilk cevapta `article.id` oluşturma cevabındaki değerdir
- **AND** ikinci cevapta `article.id` aynı değerdir
