# Yazar bir yorumu öne çıkarabilsin

## Neden

Değerli bir yorum öteki yorumların arasında kayboluyor. Yazar, okuyucuların onu ilk sırada görmesini istiyor.

## Ne değişiyor

- Makale yazarı kendi yazısında bir yorumu `Öne çıkar` ile seçer. Yorum en üstte `Yazarın seçimi` yazısıyla görünür.
- Bir yazıda en çok bir seçim olur. Başka yorum seçilince seçim ona geçer. `Seçimi kaldır` ile kalkar.
- Seçili yorum silinince ya da gizlenince seçim de kalkar.
- Yorum sahibine bildirim gider.

## Kullanıcı

Makale yazarı (seçer), yorum sahibi (haber alır) ve yazıyı okuyan herkes (seçimi görür).

## Kapsam dışı

- Cevap yorumlarını öne çıkarmak.
- Birden çok yorumu öne çıkarmak.
- Bu bildirim türü için ayarlarda kapatma kutusu.
- E-posta ya da anlık (push) bildirim.
- Seçimi veri indirmede ayrı bir alan olarak vermek.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: seçimin saklanması, endpoint'ler, `picked` alanı ve bildirim.
2. `conduit-web`: düğmeler, yazı, sıralama ve bildirim metni.

### Mevcut durum

- Yorumda seçim bilgisi yok; modelde yalnızca gizlilik gibi alanlar var: `conduit-api:src/conduit/models/comment.py:30`
- Comment cevabında `picked` alanı yok: `conduit-api:src/conduit/api/comments.py:16`
- Yazarın yorum üzerindeki yetkileri gizlemek ve silmek: `conduit-api:src/conduit/services/comments.py:209`, `conduit-api:src/conduit/services/comments.py:226`
- Bildirim türleri arasında öne çıkarma yok: `conduit-api:src/conduit/models/notification.py:51`
- Sayfa açılırken en çok beğenilen üst düzey yorum başa alınıyor: `conduit-web:src/Comments.tsx:177`, `conduit-web:src/Comments.tsx:467`
- Yazara özel `Gizle` düğmesi yorum kartının altında: `conduit-web:src/Comments.tsx:411`
- Bildirim cümleleri türe göre seçiliyor: `conduit-web:src/NotificationsPage.tsx:20`
- En çok beğenilen yorumun üstte olduğu davranış: AC-comments-063

### Değişecekler ve eklenecekler

- Yeni `POST` ve `DELETE /api/articles/:slug/comments/:id/pick`.
- Comment cevaplarına `picked` alanı eklenir.
- Yeni bildirim türü `pick`.
- Seçim varsa yorum sırası değişir: seçilen en üstte, en çok beğenilen hemen altında. Seçim yoksa sıra bugünkü gibidir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `En çok beğenilen yorumun üstte gösterilmesi`: bugün en çok beğenilen yorum her zaman en üstte → bu işten sonra yazarın seçimi varsa en üstte seçim, hemen altında en çok beğenilen durur.
