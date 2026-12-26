# Zamanlanmış yayın

## Neden

Yazar makaleyi okurların çevrimiçi olduğu saatte yayımlamak ister, ama o saatte bilgisayar başında olmayabilir.

## Ne değişiyor

Yazar makaleye gelecekte bir yayın zamanı (`publishAt`) verebilir. Makale o zamana kadar taslaktır; zamanı gelince başka bir istek ya da işlem gerekmeden yayımlanır. Yazar zamanı değiştirebilir, iptal edebilir ya da makaleyi hemen yayımlayabilir.

## Kullanıcı

Makalesini ileri bir saatte yayımlamak isteyen yazar.

## Kapsam dışı

- Yayın anında yazara ya da takipçilere bildirim göndermek.
- Yayımlanmış makaleyi taslağa çevirmek ya da yayından kaldırmayı zamanlamak.
- Yayımlanmış makaledeki güncellemeleri zamanlamak.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: alan, doğrulama ve görünürlük.
2. `conduit-web`: editor, `Drafts` sekmesi ve makale sayfası.

### Mevcut durum

- `publishAt` alanı okunmaz: bugün bu alanı taşıyan geçerli bir `POST` makaleyi hemen yayımlar (201), `PUT` ise alanı yok sayar (200); değer geçersiz olsa da böyledir. `conduit-api:src/conduit/services/validation.py:129`
- Article cevaplarında `publishAt` alanı yoktur. `conduit-api:src/conduit/api/articles.py:19`
- Taslak, yazarı dışındakilere 404 döner. `conduit-api:src/conduit/services/articles.py:68`
- Listeler, akış ve etiketler saklanan `draft` değerine göre süzülür. `conduit-api:src/conduit/repositories/articles.py:20`
- Listeler `createdAt` değerine göre yeniden eskiye sıralanır. `conduit-api:src/conduit/repositories/articles.py:56`
- `createdAt` yalnızca yazar `draft: false` gönderdiğinde yayım anı olur. `conduit-api:src/conduit/services/articles.py:125`
- Editor'de yayın zamanı alanı yoktur; `Publish Article` ve `Save Draft` düğmeleri vardır. `conduit-web:src/EditorPage.tsx:191`
- Makale sayfası taslakta yalnızca `Draft` işaretini gösterir. `conduit-web:src/ArticlePage.tsx:74`
- Makale kartı tarih olarak `createdAt` değerini gösterir. `conduit-web:src/HomePage.tsx:46`

### Değişecekler ve eklenecekler

- Makaleye yayın zamanı saklanır (yeni migration).
- `POST` ve `PUT` `publishAt` alanını kabul eder ve doğrular. Bugün başarılı olan bazı istekler 422 alır; `draft` gönderilmeden gelecekteki bir `publishAt` taşıyan `POST` artık yayımlamak yerine taslak oluşturur.
- Bütün Article cevapları `publishAt` alanını taşır.
- Zamanı gelen makale her okumada ve işlemde yayımlanmış sayılır.
- Editor'e `publishAt` alanı ve `Schedule Article` düğmesi; `Drafts` kartlarına ve makale sayfasına yayın zamanı eklenir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `Taslak oluşturma ve draft alanı`: bugün `draft` gönderilmeyen `POST`, `publishAt` taşısa da makaleyi yayımlar ve geçersiz `publishAt` yok sayılır → bu işten sonra gelecekteki `publishAt` taslak oluşturur, geçersiz `publishAt` 422 alır.
- `Makale güncelleme`: bugün `PUT` isteğindeki `publishAt` yok sayılır ve 200 döner → bu işten sonra taslağı zamanlar ya da zamanlamayı iptal eder; geçersiz değer, `draft: false` ile birlikte ya da yayımlanmış makaleye gönderilen zaman 422 alır.
