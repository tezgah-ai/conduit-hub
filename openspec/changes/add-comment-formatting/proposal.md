# Yorumda link, kalın ve eğik yazı

## Neden

Yoruma konan adres düz yazı olarak görünüyor ve tıklanmıyor. Yorum yazan kişi vurgu için kalın ve eğik yazı da kullanamıyor.

## Ne değişiyor

- Yorumdaki `http://` ve `https://` adresleri tıklanır olur; `[metin](adres)` yazımı da link olur.
- `**kalın**`, `__kalın__`, `*eğik*` ve `_eğik_` yazımları biçimli görünür.
- Cevap yorumları da aynı biçimde görünür.
- Başlık, resim ve öteki Markdown yazımları biçime çevrilmez.
- Küfür filtresi, araya `*`, `_` ya da link yazımı koyularak bölünmüş küfrü de reddeder (`sh**it**`).

## Kullanıcı

Yorum yazan üye ve yorumları okuyan herkes.

## Kapsam dışı

- Başlık, resim, liste, alıntı, kod, tablo ve üstü çizili yazı.
- Biçim düğmeleri, yazarken önizleme ve yazım yardımı metni.
- `http://` ya da `https://` olmadan yazılan adresleri (`www.example.com`) ve e-posta adreslerini kendiliğinden linke çevirmek.
- Yorumda satır sonlarını korumak (bugün de korunmuyor).
- `@username` etiketini profile giden link yapmak.
- Küfürü `*`, `_` ve link yazımı dışındaki yollarla gizleyen yazımları (`s.h.i.t`, `f*ck`, `sh1t`) tanımak.
- Daha önce kaydedilmiş yorumları küfür için yeniden taramak, gizlemek ya da silmek.
- Saklanan yorum metninde ve API cevap biçiminde değişiklik.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: küfür filtresi. Web biçimlemeyi göstermeden önce filtre hazır olmalı.
2. `conduit-web`: yorum gösterimi.

### Mevcut durum

- Yorum metni `<p className="card-text">{comment.body}</p>` ile düz metin basılıyor; adres tıklanmıyor, `**kalın**` işaretleriyle birlikte görünüyor: `conduit-web:src/Comments.tsx:240`
- Üst düzey yorum ve cevap aynı kart fonksiyonuyla çiziliyor: `conduit-web:src/Comments.tsx:227`
- Makale gövdesi `markdown-it` ile çiziliyor; ham HTML kapalı, güvensiz adresler ayıklanıyor, çıplak adres link olmuyor: `conduit-web:src/Markdown.tsx:14`
- `markdown-it` paketi web'de kurulu: `conduit-web:package.json:16`
- API yorum metnini gönderildiği gibi saklıyor: `conduit-api:src/conduit/services/comments.py:39`
- Küfür filtresi metni harf ve rakam dışındaki karakterlerden böldüğü için `sh**it**` bugün kabul ediliyor (201): `conduit-api:src/conduit/services/profanity.py:19`
- `f*ck` ve `s.h.i.t` bugün kabul ediliyor: `conduit-api:tests/test_comment_profanity.py:130`
- API'de Markdown ayrıştıran bir paket yok: `conduit-api:pyproject.toml:10`
- Yorum metninin düz metin gösterilmesi bugünkü gereksinimdir: `openspec/specs/comments/spec.md:145`

### Değişecekler ve eklenecekler

- Yorum metni yalnızca link, kalın ve eğik yazımı tanıyan bir gösterimden geçer.
- Daha önce yazılmış yorumlardaki bu yazımlar da biçimli görünmeye başlar; saklanan metin değişmez.
- Bugün `**x**` olarak görünen yorum kalın `x` olarak görünecek; bugün düz yazı olan adres link olacak.
- `\*` gibi ters eğik çizgiyle yazılan işaret, ters eğik çizgi olmadan görünecek.
- Bugün kabul edilen `sh**it**`, `sh__it__` ve `sh[it](adres)` gibi yorumlar ekleme ve düzenlemede 422 alacak.
- Bugün reddedilen her metin reddedilmeye devam eder.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `Makale sayfasında yorumları gösterme`: bugün yorum metninin tamamı düz metin → bu işten sonra link, kalın ve eğik yazım biçimli, kalanı düz metin.
- `Küfürün tanınması`: bugün yalnızca yazılan metindeki kelimelere bakılır → bu işten sonra `*`, `_` ve link yazımı kaldırılmış haline de bakılır.
