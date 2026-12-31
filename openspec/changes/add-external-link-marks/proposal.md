# Dışarı giden linkleri belli et

## Neden

Okuyucu yazıdaki bir linke basınca bazen başka bir siteye gidiyor ve okuduğu yazıyı kaybediyor. Linke basmadan önce bunu anlayamıyor.

## Ne değişiyor

Yazı metnindeki ve `Kaynaklar` listesindeki, başka siteye giden linklerin yanında küçük bir işaret görünür ve bu linkler yeni sekmede açılır. Ekran okuyucu da linkin yeni sekmede açılacağını söyler. Sitenin kendi linkleri aynı kalır.

## Kullanıcı

Yazı okuyan herkes (ziyaretçi ve üye), ekran okuyucu kullananlar dahil. Yazar aynı görünümü önizlemede, paylaşılan taslakta ve eski sürümlerde görür.

## Kapsam dışı

- Yorumlardaki linkler.
- Profildeki linkler, menü, footer ve yazı metni ile kaynak listesi dışındaki diğer linkler.
- RSS, JSON feed, indirilen Markdown dosyası.
- Dış siteye gitmeden önce onay sorma ya da uyarı sayfası.
- Güvenilen dış siteler listesi.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`.

### Mevcut durum

- Yazı sayfasında gövdedeki bütün linkler aynı sekmede açılır; `Markdown` bileşenine `newTab` verilmez: `conduit-web:src/ArticlePage.tsx:439`
- `newTab` verilince dış ya da iç ayrımı olmadan bütün linkler yeni sekmede açılır: `conduit-web:src/Markdown.tsx:170`
- Kaynak linkleri yazı sayfasında aynı sekmede açılır: `conduit-web:src/SourceList.tsx:22`
- Paylaşılan taslakta gövde ve kaynak linkleri aynı sekmede açılır: `conduit-web:src/DraftPage.tsx:92`
- Eski sürüm görünümünde gövde linkleri aynı sekmede açılır: `conduit-web:src/VersionsPage.tsx:129`
- Editör önizlemesinde gövde ve kaynak linklerinin hepsi yeni sekmede açılır: `conduit-web:src/EditorPreview.tsx:43`, `AC-editor-028`
- Hiçbir linkte yeni sekme işareti ya da ekran okuyucu bilgisi yoktur: `conduit-web:src/Markdown.tsx:170`
- Yorum linkleri ayrı bir bileşenle çizilir: `conduit-web:src/CommentText.tsx:41`

### Değişecekler ve eklenecekler

- Değişir: yazı sayfasında, paylaşılan taslakta ve eski sürüm görünümünde başka siteye giden gövde linki bugün aynı sekmede açılırken yeni sekmede açılır.
- Değişir: yazı sayfasında ve paylaşılan taslakta başka siteye giden kaynak linki bugün aynı sekmede açılırken yeni sekmede açılır.
- Eklenir: bu linklerin yanında işaret ve ekran okuyucu için `yeni sekmede açılır` bilgisi; editör önizlemesinde de görünür.
- Aynı kalır: sitenin kendi linkleri ve `mailto:` linkleri; önizlemede bütün linklerin yeni sekmede açılması.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
