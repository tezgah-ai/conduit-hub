# Yorum moderasyonu

## Neden

Makale yazarı bugün makalesinin altındaki uygunsuz bir yoruma karşı bir şey yapamaz: başkasının yorumunu silemez.

## Ne değişiyor

- Makalenin yazarı bir yorumu `POST /api/articles/:slug/comments/:id/hide` ile gizler, aynı adrese `DELETE` ile yeniden açar. İki istek de 200 ve güncel Comment döner; tekrarlanan istek aynı sonucu verir.
- Comment cevapları `hidden` alanını taşır.
- Gizli yorumu yalnızca makalenin yazarı ve yorumun sahibi görür.
- Makale sayfasında yazar `Hide` / `Unhide` düğmelerini görür; gizli yorum, onu görebilenlere `Hidden` yazısıyla gösterilir.

## Kullanıcı

- Makale yazarı: yorumu gizler ve yeniden açar.
- Yorum sahibi: gizlenen yorumunu görmeye ve silmeye devam eder.
- Öteki kullanıcılar ve ziyaretçiler: gizli yorumu görmez.

## Kapsam dışı

- Makale yazarının başkasının yorumunu silebilmesi.
- Yorum şikâyet etme, admin ya da moderatör rolü.
- Gizleme için bildirim, sebep ya da geçmiş kaydı.
- Yorum düzenleme.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: veri alanı, iki endpoint, `hidden` alanı ve görünürlük kuralı.
2. `conduit-web`: düğmeler ve `Hidden` yazısı; API'ye bağlıdır.

### Mevcut durum

- Comment cevabı `id`, `createdAt`, `updatedAt`, `body`, `author` alanlarını taşır; `hidden` yoktur: `conduit-api:src/conduit/api/comments.py:14`
- `GET /api/articles/:slug/comments` makalenin bütün yorumlarını herkese döner; token yalnızca `author.following` değerini belirler: `conduit-api:src/conduit/api/comments.py:37`
- Yorum sorgusu yalnızca makaleye göre süzer: `conduit-api:src/conduit/repositories/comments.py:11`
- Yorum tablosunda gizlilik bilgisi tutan bir sütun yoktur: `conduit-api:src/conduit/models/comment.py:15`
- Yorumu yalnızca sahibi siler; olmayan yorum 404, başkası 403 alır: `conduit-api:src/conduit/services/comments.py:36`
- Taslak makalenin yorum endpoint'leri yazarı için de 404 döner: `conduit-api:src/conduit/services/articles.py:74`
- Web yorum listesini token göndermeden ister: `conduit-web:src/api.ts:297`
- Yorum bileşenine makalenin yazarı verilmez: `conduit-web:src/ArticlePage.tsx:156`
- Yorum kartında yalnızca sahibinin gördüğü silme simgesi vardır: `conduit-web:src/Comments.tsx:128`

### Değişecekler ve eklenecekler

- Yorumlara gizlilik alanı eklenir (migration); mevcut yorumlar açık kalır.
- `POST` ve `DELETE /api/articles/:slug/comments/:id/hide` eklenir.
- Bütün Comment cevaplarına `hidden` alanı eklenir.
- Yorum listesi değişir: gizli yorumlar yalnızca makalenin yazarına ve yorumun sahibine döner.
- Web yorum listesini oturum token'ı ile ister, düğmeleri ve `Hidden` yazısını gösterir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `Yorumları okuma`: bugün makalenin bütün yorumları herkese döner → bu işten sonra gizli yorumlar yalnızca makalenin yazarına ve yorumun sahibine döner.
- `Makale sayfasında yorumları gösterme`: bugün sayfa bütün yorumları herkese gösterir → bu işten sonra gizli yorumlar yalnızca makalenin yazarına ve yorumun sahibine gösterilir.
