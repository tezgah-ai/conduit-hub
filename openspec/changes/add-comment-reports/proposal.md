# Yorum şikâyeti

## Neden

Hakaret eden bir yorumu gören kullanıcının yapabileceği bir şey yok. Makale yazarı da hangi yorumun rahatsız ettiğini ancak kendisi okursa fark eder.

## Ne değişiyor

- Giriş yapmış kullanıcı başkasının yorumunu `Hakaret`, `Taciz`, `Spam` ya da `Diğer` nedeniyle şikâyet eder; aynı yorumu ikinci kez şikâyet edemez.
- Makale yazarı kendi makalesindeki yorum kartlarında şikâyet nedenlerini ve sayılarını görür; yorumu siler ya da şikâyeti kapatır.
- Şikâyet edenin kim olduğu hiçbir cevapta ve ekranda görünmez.
- Kullanıcının gönderdiği şikâyetler veri dışa aktarmasına eklenir.

## Kullanıcı

Yorum okuyan giriş yapmış kullanıcı ve makale yazarı.

## Kapsam dışı

- Makale ya da profil şikâyeti.
- Şikâyet için bildirim ve bütün makalelerin şikâyetlerini toplayan ayrı bir sayfa.
- Site yöneticisi ya da moderatör rolü; belli sayıda şikâyette otomatik gizleme.
- Serbest metinli açıklama, şikâyeti geri alma, kapatılan şikâyetleri görme.
- Şikâyetin sonucunu şikâyet edene bildirme.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: şikâyet kaydı, endpoint'ler, `reported` alanı, dışa aktarma.
2. `conduit-web`: yorum kartında şikâyet formu ve yazarın şikâyet görünümü.

### Mevcut durum

- Yorum için ekleme, cevap, düzenleme, gizleme, beğeni ve silme endpoint'leri var; şikâyet endpoint'i yok (`conduit-api:src/conduit/api/comments.py:43`).
- Comment cevabında isteği yapana özel alan `liked`; `reported` alanı yok (`conduit-api:src/conduit/api/comments.py:18`).
- Makale yazarı yorumu gizleyebiliyor (`AC-comment-moderation-001`) ve silebiliyor (`AC-comments-044`).
- Gizli yorumu yalnızca makale yazarı ve sahibi görür; başkasına 404 döner (`conduit-api:src/conduit/services/comments.py:95`).
- Yorum kartında `Cevapla`, `Gizle`, `Düzenle`, beğeni ve silme düğmeleri var (`conduit-web:src/Comments.tsx:329`).
- Yorum beğenisi kaydı kullanıcı ya da yorum silinince veritabanı tarafından silinir; şikâyet kaydı için aynı yol kullanılabilir (`conduit-api:src/conduit/models/comment_like.py:12`).
- Dışa aktarma cevabı beğenilen yorumları içeriyor, şikâyet alanı yok (`conduit-api:src/conduit/api/exports.py:88`).

### Değişecekler ve eklenecekler

- Yeni endpoint'ler: `POST` ve `DELETE /api/articles/:slug/comments/:id/reports`, `GET /api/articles/:slug/comment-reports`.
- Yeni tablo ve migration: yorum şikâyetleri.
- Comment cevabına `reported` alanı, dışa aktarmaya `commentReports` alanı eklenir.
- Yorum kartına şikâyet düğmesi, nedenler ve yazar için şikâyet satırı eklenir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
