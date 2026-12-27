# Makale sayfasını tasarıma göre yeniden düzenle

## Neden

Makale okurken satırlar çok uzun, sayfanın üstündeki butonlar da birbirine giriyor. Arada bir kullanılan işlemler (silme, sabitleme) her zaman göz önünde duruyor.

## Ne değişiyor

- Okuma kolonu en çok 660 px olur; makale metni geniş ekranda 20 px, telefonda 18 px, satır aralığı 1,62'dir.
- Üst bantta başlık, açıklama, yazar, tarih, okuma süresi ve `Takip et` ya da `Makaleyi Düzenle` kalır.
- Favori, okuma listesi, link kopyalama ve yazar menüsü ayrı bir işlem çubuğuna taşınır: geniş ekranda metnin sağında, dar ekranda altta sabit.
- `Makaleyi Sabitle`, `Yorumları Kapat` ve `Makaleyi Sil` yazara `Diğer işlemler` menüsünde gösterilir.
- Silmeden önce onay istenir.
- Gövdedeki `##` başlıklarından `İçindekiler` listesi çıkar.

## Kullanıcı

Makaleyi okuyan ziyaretçi ve kullanıcı; kendi makalesini yöneten yazar.

## Kapsam dışı

- Kapak deseni ve renkli başlık bandı.
- Yazı tipleri ve renk paleti.
- Okuma ayarları (yazı boyutu, yazı tipi, kâğıt zemin).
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

- Takip, favori, okuma listesi, düzenleme, sabitleme, yorum kapatma, silme ve link kopyalama butonlarının hepsi üst banttaki `.article-meta` içinde yan yana durur: `conduit-web:src/ArticlePage.tsx:148`
- `Makaleyi Sil` butonuna basınca makale onay sorulmadan silinir: `conduit-web:src/ArticlePage.tsx:238`
- Üst bantta makalenin açıklaması gösterilmez: `conduit-web:src/ArticlePage.tsx:145`
- Okuma kolonu 720 px'e kadar genişler: `conduit-web:public/styles.css:53`
- Gövde paragrafı her genişlikte 1.2rem, satır yüksekliği 1.8rem'dir: `conduit-web:public/styles.css:1348`
- `Linki Kopyala` butonunun `.article-meta` içinde olması gerekir: `openspec/specs/article-link-copy/spec.md`
- Silme butonuna doğrudan basılır ve makale silinir: AC-articles-042

### Değişecekler ve eklenecekler

- Sayfa yerleşimi, işlem çubuğu, yazar menüsü, silme onayı ve `İçindekiler` eklenir (`article-layout`).
- Silme, sabitleme ve yorum kapatma bir adım daha ister: önce menü açılır.
- Silme ayrıca onay ister.
- `Linki Kopyala` butonu `.article-meta` dışına, işlem çubuğuna taşınır.
- Favori, okuma listesi ve link kopyalama butonları simgeli olur; adları değişmez.

### Etkilenen mevcut acceptance example'ler

- AC-articles-042
- AC-article-pinning-014
- AC-article-pinning-015
- AC-article-pinning-017
- AC-comments-058
- AC-comments-059
- AC-localization-013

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
- `Makale linkini kopyalama`: bugün buton `.article-meta` içindedir → bu işten sonra işlem çubuğundadır.
