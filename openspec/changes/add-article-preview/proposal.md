# Yazıyı yayımlamadan önizleme

## Neden

Yazar, yazısının nasıl duracağını yayımlamadan göremiyor. Editör yalnızca ham Markdown metnini ve editöre özgü bir kapak deseni gösteriyor.

## Ne değişiyor

Yazma sayfasına (`/editor` ve `/editor/:slug`) `Önizle` butonu eklenir. Önizleme; başlığı, açıklamayı, kapağı, Markdown'dan çevrilmiş metni ve etiketleri makale sayfasındaki görünümle gösterir. `Yazmaya dön` butonu formu bırakıldığı gibi geri getirir. Önizlemek hiçbir şeyi kaydetmez.

## Kullanıcı

Yeni yazı yazan ya da kendi makalesini düzenleyen, giriş yapmış yazar.

## Kapsam dışı

- Yazarken yan yana canlı önizleme.
- Önizlemede makale sayfasının işlem butonları, içindekiler listesi, seri bölümü, sıradaki yazı, yorumlar ve resim büyütme.
- Önizleme için ayrı bir adres ya da başkasıyla paylaşma.
- Önizlemeden doğrudan yayımlama, taslak kaydetme ya da zamanlama.
- API değişikliği.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`.

### Mevcut durum

- Editörde önizleme yoktur; gövde yalnızca `textarea` içinde ham metin olarak görünür: `conduit-web:src/EditorPage.tsx:255`
- Editörün kapağı 18x5 karoluk ayrı bir desendir, makale sayfasındaki kapak ile aynı ölçüde değildir: `conduit-web:src/EditorPage.tsx:207`
- Makale sayfası başlığı, açıklamayı, yazar bilgisini ve kapağı `.banner` alanında gösterir: `conduit-web:src/ArticlePage.tsx:224`
- Makale gövdesi `Markdown` bileşeniyle çevrilir; ham HTML yorumlanmaz: `conduit-web:src/Markdown.tsx:14`
- Alttaki butonlar `Makaleyi Yayımla`, `Taslak Kaydet`, `Makaleyi Zamanla` sırasındadır (AC-editor-007, AC-editor-008): `conduit-web:src/EditorPage.tsx:311`
- Formdaki değişiklik tarayıcıda saklanır ve kopya beklerken form kilitlidir (AC-editor-010): `conduit-web:src/EditorPage.tsx:120`
- Kapakları gizleyen kullanıcı editördeki kapak önizlemesini yine görür: AC-cover-visibility-015

### Değişecekler ve eklenecekler

- Alttaki buton çubuğuna dördüncü buton olarak `Önizle` eklenir; geniş ve dar ekran yerleşimi buna göre değişir.
- Editöre, formu gizleyip yazıyı makale görünümünde gösteren bir önizleme eklenir.
- Önizlemede `Yazmaya dön` butonu bulunur.

### Etkilenen mevcut acceptance example'ler

- AC-editor-007
- AC-editor-008

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `AC-editor-007`: bugün geniş ekranda alt çubukta üç buton var → bu işten sonra `Makaleyi Zamanla`nın sağında `Önizle` ile dört buton olacak.
- `AC-editor-008`: bugün dar ekranda `Makaleyi Yayımla` öteki iki butonun üstünde tek satırda → bu işten sonra `Önizle` dahil öteki üç butonun üstünde tek satırda olacak.
