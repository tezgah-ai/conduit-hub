# Makale sayfasını tasarıma göre yeniden düzenle

## Neden

Makale okurken satırlar çok uzun, sayfanın üstündeki butonlar da birbirine giriyor. Arada bir kullanılan işlemler (silme, sabitleme) her zaman göz önünde duruyor.

## Ne değişiyor

- Okuma kolonu en çok 660 px olur; makale metni `Normal` kademede geniş ekranda 20 px, telefonda 18 px, satır aralığı 1,62'dir. Öteki yazı boyutu kademeleri bu değerlerin 2 px altı ve 2 ya da 4 px üstüdür.
- `Okuma ayarları` butonu ve paneli işlem çubuğuna taşınır.
- Üst bantta başlık, açıklama, yazar, tarih, okuma süresi ve `Takip et` ya da `Makaleyi Düzenle` kalır.
- Favori, okuma listesi, link kopyalama ve yazar menüsü ayrı bir işlem çubuğuna taşınır: geniş ekranda metnin sağında, dar ekranda altta sabit.
- `Makaleyi Sabitle`, `Yorumları Kapat` ve `Makaleyi Sil` yazara `Diğer işlemler` menüsünde gösterilir.
- Silmeden önce onay istenir.
- İşlem çubuğunun ve onay penceresinin butonları sitenin ortak buton biçimine uyar: hap biçimi, en az 44 px, aralarında en az 8 px.
- Gövdedeki `##` başlıklarından `İçindekiler` listesi çıkar.

## Kullanıcı

Makaleyi okuyan ziyaretçi ve kullanıcı; kendi makalesini yöneten yazar.

## Kapsam dışı

- Kapak deseni ve renkli başlık bandı.
- Yazı tipleri ve renk paleti.
- Okuma ayarlarına yeni seçenek eklemek, saklama biçimini ya da liste ve başlık boyutlarını değiştirmek.
- Okuma ilerleme çubuğu, kaydırırken menünün gizlenmesi, sayfa sonunda sıradaki makale.
- `İçindekiler`de okunmakta olan bölümün vurgulanması.
- Navbar, yorum kartlarının butonları ve öteki sayfalar.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`. API değişmez.

### Mevcut durum

- Takip, favori, okuma listesi, düzenleme, sabitleme, yorum kapatma, silme ve link kopyalama butonlarının hepsi üst banttaki `.article-meta` içinde yan yana durur: `conduit-web:src/ArticlePage.tsx:149`
- `Makaleyi Sil` butonuna basınca makale onay sorulmadan silinir: `conduit-web:src/ArticlePage.tsx:239`
- Üst bantta makalenin açıklaması gösterilmez: `conduit-web:src/ArticlePage.tsx:145`
- Okuma kolonu 720 px'e kadar genişler: `conduit-web:public/styles.css:56`
- `Normal` kademede gövde paragrafı her genişlikte 19.2 px'tir (1.2rem): `conduit-web:public/styles.css:1353`
- Kademeler paragrafa -2, 0, +2, +4 px ekler: `conduit-web:public/styles.css:1783`
- `Okuma ayarları` butonu üst bandın altında, metnin üstünde durur: `conduit-web:src/ArticlePage.tsx:262`
- `Linki Kopyala` butonunun `.article-meta` içinde olması gerekir: `openspec/specs/article-link-copy/spec.md`
- Silme butonuna doğrudan basılır ve makale silinir: AC-articles-042
- İşlem butonları (`.btn`) hap biçimli, en az 44 px ve aralarında en az 8 px boşlukludur; açılır menü öğeleri ve seçenek grubu butonları bunun dışındadır: `openspec/specs/button-style/spec.md`

### Değişecekler ve eklenecekler

- Sayfa yerleşimi, işlem çubuğu, yazar menüsü, silme onayı ve `İçindekiler` eklenir (`article-layout`).
- Silme, sabitleme ve yorum kapatma bir adım daha ister: önce menü açılır.
- Silme ayrıca onay ister.
- `Linki Kopyala` butonu `.article-meta` dışına, işlem çubuğuna taşınır.
- Favori, okuma listesi ve link kopyalama butonları simgeli olur; adları değişmez.
- `Okuma ayarları` butonu ve paneli işlem çubuğuna taşınır.
- Gövde paragrafının `Normal` boyutu 19.2 px'ten 20 px'e (telefonda 18 px) değişir; öteki kademeler de buna göre kayar.

### Etkilenen mevcut acceptance example'ler

- AC-articles-042
- AC-article-pinning-014
- AC-article-pinning-015
- AC-article-pinning-017
- AC-comments-058
- AC-comments-059
- AC-localization-013
- AC-reading-preferences-003
- AC-reading-preferences-004
- AC-reading-preferences-005
- AC-reading-preferences-011
- AC-reading-preferences-013

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `AC-articles-042`: bugün `Makaleyi Sil` butonu makaleyi hemen siler → bu işten sonra menüden seçilir ve onaylanınca siler.
- `AC-article-pinning-014`: bugün `Makaleyi Sabitle` sayfada görünür → bu işten sonra `Diğer işlemler` menüsündedir.
- `AC-article-pinning-015`: bugün `Sabitlemeyi Kaldır` sayfada görünür → bu işten sonra `Diğer işlemler` menüsündedir.
- `AC-article-pinning-017`: bugün başarısız sabitlemeden sonra düğme sayfada durur → bu işten sonra menüde durur.
- `AC-comments-058`: bugün `Yorumları Kapat` sayfada görünür → bu işten sonra `Diğer işlemler` menüsündedir.
- `AC-comments-059`: bugün `Yorumları Aç` sayfada görünür → bu işten sonra `Diğer işlemler` menüsündedir.
- `AC-localization-013`: bugün silme tek tıkla istek gönderir → bu işten sonra menüden seçilip onaylanınca gönderir.
- `AC-reading-preferences-003`: bugün `Büyük` kademede paragraf 21.2 px'tir → bu işten sonra geniş ekranda 22 px.
- `AC-reading-preferences-004`: bugün `En büyük` kademede 23.2 px'tir → bu işten sonra 24 px.
- `AC-reading-preferences-005`: bugün `Küçük` 17.2 px, `Normal` 19.2 px'tir → bu işten sonra 18 px ve 20 px.
- `AC-reading-preferences-011`: bugün saklı `Büyük` seçimi 21.2 px gösterir → bu işten sonra 22 px.
- `AC-reading-preferences-013`: bugün tanınmayan boyut değeri 19.2 px gösterir → bu işten sonra 20 px.
- `Makale linkini kopyalama`: bugün buton `.article-meta` içindedir → bu işten sonra işlem çubuğundadır.
