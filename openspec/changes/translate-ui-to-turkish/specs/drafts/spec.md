## MODIFIED Requirements

### Requirement: Editor'de taslak kaydetme
Web uygulaması, yeni makalede ve taslak düzenlerken editor'de `Makaleyi Yayımla` butonunun yanında `Taslak Kaydet` butonunu göstermeli, yayımlanmış makaleyi düzenlerken göstermemelidir (SHALL). `Taslak Kaydet` makaleyi taslak olarak kaydetmeli, `Makaleyi Yayımla` yayımlamalı ve ikisi de başarılı kayıttan sonra `/article/<slug>` sayfasını açmalıdır (MUST).

#### Scenario: AC-drafts-035 Yeni makaleyi taslak kaydetme
- **GIVEN** kullanıcı `/editor` sayfasında başlık, açıklama ve gövdeyi doldurmuştur
- **WHEN** `Taslak Kaydet` butonuna basar
- **THEN** adres `/article/<slug>` olur
- **AND** sayfada `Taslak` işareti görünür
- **AND** token'sız `GET /api/articles/<slug>` 404 döner

#### Scenario: AC-drafts-036 Taslağı düzenleyip yeniden kaydetme
- **GIVEN** yazar taslağının `/editor/<slug>` sayfasındadır
- **WHEN** gövdeyi değiştirip `Taslak Kaydet` butonuna basar
- **THEN** adres `/article/<slug>` olur
- **AND** `.article-content` yeni gövdeyi gösterir
- **AND** yazarın `GET /api/articles/<slug>` cevabında `article.draft` alanı `true` olur

#### Scenario: AC-drafts-037 Editor'den taslağı yayımlama
- **GIVEN** yazar taslağının `/editor/<slug>` sayfasındadır
- **WHEN** `Makaleyi Yayımla` butonuna basar
- **THEN** adres `/article/<slug>` olur
- **AND** token'sız `GET /api/articles/<slug>` cevabında `article.draft` alanı `false` olur

#### Scenario: AC-drafts-038 Yayımlanmış makalede Save Draft yoktur
- **GIVEN** yazarın yayımlanmış bir makalesi vardır
- **WHEN** yazar `/editor/<slug>` adresini açar
- **THEN** `Makaleyi Yayımla` butonu görünür
- **AND** sayfada `Taslak Kaydet` butonu bulunmaz

#### Scenario: AC-drafts-039 Boş formu taslak kaydetme
- **GIVEN** kullanıcı `/editor` sayfasındadır
- **WHEN** hiçbir alanı doldurmadan `Taslak Kaydet` butonuna basar
- **THEN** `.error-messages` listesinde `Başlık boş bırakılamaz` görünür
- **AND** adres `/editor` olarak kalır

### Requirement: Taslağın makale sayfası
Web uygulaması, taslağın makale sayfasını yalnızca yazarına göstermeli ve sayfada `Taslak` yazmalıdır (SHALL). Taslak sayfasında yorum formu, yorum listesi ve favori düğmesi gösterilmemelidir (MUST NOT).

#### Scenario: AC-drafts-040 Yazar taslağın sayfasını görür
- **GIVEN** yazarın bir taslağı vardır
- **WHEN** yazar `/article/<slug>` adresini açar
- **THEN** `.article-page` içinde metni `Taslak` olan bir öğe görünür
- **AND** sayfada `textarea[placeholder="Yorum yazın..."]` alanı bulunmaz
- **AND** sayfada `Favorilere Ekle` metinli düğme bulunmaz
- **AND** sayfada `.error-messages` öğesi bulunmaz
- **AND** sayfada `İstek tamamlanamadı` metni bulunmaz

#### Scenario: AC-drafts-041 Başkası taslağın sayfasını açar
- **GIVEN** yazarın bir taslağı vardır
- **WHEN** oturumsuz ziyaretçi ya da başka bir kullanıcı `/article/<slug>` adresini açar
- **THEN** sayfada `Makale bulunamadı` metni görünür

#### Scenario: AC-drafts-042 Yayımlanmış makalede Draft yazmaz
- **GIVEN** yazarın yayımlanmış bir makalesi vardır
- **WHEN** yazar `/article/<slug>` adresini açar
- **THEN** `.article-page` içinde metni `Taslak` olan bir öğe bulunmaz

### Requirement: Profilde Drafts sekmesi
Web uygulaması, kullanıcıya kendi profilinde `/profile/:username/drafts` adresine giden `Taslaklar` sekmesini göstermeli, orada taslakları son güncellenen önce, favori düğmesiz `.article-preview` kartlarıyla, sayfa başına 20 listelemelidir (SHALL). Başkasının profilinde sekme gösterilmemeli, adresi açan başka kullanıcı ya da ziyaretçi `/profile/:username` sayfasına yönlendirilmelidir (MUST). Taslak yoksa `.empty-feed-message` gösterilmelidir (MUST).

#### Scenario: AC-drafts-043 Drafts sekmesi taslakları gösterir
- **GIVEN** yazar sırayla `A` ve `B` taslaklarını oluşturmuştur, yayımlanmış bir makalesi de vardır ve kendi profil sayfasındadır
- **WHEN** `Taslaklar` linkine tıklar
- **THEN** adres `/profile/<username>/drafts` olur
- **AND** `Taslaklar` linki `active` class'ını taşır
- **AND** `.article-preview` kartlarındaki başlıklar sırasıyla `B`, `A` olur
- **AND** `.article-preview` kartlarında `button` öğesi bulunmaz

#### Scenario: AC-drafts-044 Başkası Drafts sekmesini görmez
- **GIVEN** bir yazarın taslağı vardır
- **WHEN** oturumsuz ziyaretçi ya da başka bir kullanıcı `/profile/<yazar>` adresini açar
- **THEN** sayfada `Taslaklar` linki bulunmaz

#### Scenario: AC-drafts-045 Başkası drafts adresini açar
- **GIVEN** bir yazarın taslağı vardır
- **WHEN** oturumsuz ziyaretçi ya da başka bir kullanıcı `/profile/<yazar>/drafts` adresini açar
- **THEN** adres `/profile/<yazar>` olur
- **AND** sayfada taslağın başlığı görünmez

#### Scenario: AC-drafts-046 Sayfa yenilemede Drafts sayfası korunur
- **GIVEN** kullanıcı kendi `/profile/<username>/drafts` sayfasındadır
- **WHEN** sayfayı yeniler
- **THEN** adres `/profile/<username>/drafts` olarak kalır
- **AND** `Taslaklar` linki `active` class'ını taşır

#### Scenario: AC-drafts-047 Boş Drafts sayfası
- **GIVEN** kullanıcının hiç taslağı yoktur
- **WHEN** kendi `/profile/<username>/drafts` adresini açar
- **THEN** `.empty-feed-message` görünür

#### Scenario: AC-drafts-048 Drafts sayfasında ikinci sayfa
- **GIVEN** kullanıcının 21 taslağı vardır ve kendi `/profile/<username>/drafts` sayfasındadır
- **WHEN** `.pagination` içinde `2` düğmesine tıklar
- **THEN** adres `/profile/<username>/drafts?page=2` olur
- **AND** sayfada yalnızca en eski güncellenen taslağın kartı görünür
