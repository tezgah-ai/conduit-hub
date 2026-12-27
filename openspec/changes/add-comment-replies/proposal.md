# Yoruma cevap yazma

## Neden

Kullanıcı bir yoruma doğrudan cevap yazmak istiyor. Bugün yorumlar tek bir düz listedir; hangi yorumun hangisine yanıt olduğu görünmez ve yorum sahibi kendisine cevap verildiğinden haberdar olmaz.

## Ne değişiyor

- Oturumlu kullanıcı makale sayfasında bir yorumun `Cevapla` düğmesiyle cevap yazar.
- Cevaplar üst yorumun altında, girintili ve eskiden yeniye görünür. Cevaplar tek seviyedir; cevaba cevap yazılmaz.
- Yorumuna cevap gelen kullanıcı bildirim alır.
- Cevap da bir yorumdur: düzenleme, silme, gizleme, etiketleme, küfür filtresi, yorum kapatma ve engelleme kuralları ona da uygulanır.
- Yorum sahibinin engellediği kullanıcının cevabı ona bildirim göndermez.
- Cevaplar ve cevap formu koyu temada da okunur.

## Kullanıcı

Makale altında tartışan, giriş yapmış kullanıcı. Cevapları herkes okur.

## Kapsam dışı

- Cevaba cevap ve çok seviyeli iç içe yapı.
- Cevapları daraltıp açma, cevap sayısı ve cevapları ayrı sayfalama.
- Cevap yazarken üst yorumdan alıntı ya da kendiliğinden `@<username>` ekleme.
- Silinen yorumun yerinde "silindi" yer tutucusu göstermek.
- Bu işten önce yazılmış yorumları birbirine cevap olarak bağlamak.
- E-posta bildirimi.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: üst yorum bağı, cevap endpoint'i, `parentId` alanı ve cevap bildirimi.
2. `conduit-web`: cevap düğmesi ve formu, iç içe gösterim, bildirim metni; yeni API'ye bağlıdır.

### Mevcut durum

- Yorumun üst yorum bağı yoktur: `conduit-api:src/conduit/models/comment.py:15`
- Yorum eklemenin tek yolu makaleye yorumdur: `conduit-api:src/conduit/api/comments.py:27`
- Yorumlar en yeniden eskiye düz liste olarak döner: `conduit-api:src/conduit/repositories/comments.py:28`
- Web her yorumu aynı düzeyde bir kart olarak gösterir: `conduit-web:src/Comments.tsx:191`
- Yorum, makalenin yazarına `comment` bildirimi üretir; başka bir yorum sahibine bir şey gitmez: `conduit-api:src/conduit/services/notifications.py:29`
- Bildirim türleri `follow`, `favorite`, `comment` ve `mention` ile sınırlıdır: `conduit-web:src/api.ts:651`
- Hesap silinince kullanıcının yorumları toplu olarak silinir: `conduit-api:src/conduit/repositories/users.py:85`
- Makale yazarının engellediği kullanıcının yorumu 403 ile reddedilir: `conduit-api:src/conduit/services/comments.py:31`
- Engel hatasının Türkçe cümlesi web'de vardır: `conduit-web:src/api.ts:141`
- Koyu tema kart ve form alanı zeminlerini ortak kurallarla boyar: `conduit-web:public/styles.css:1578`

### Değişecekler ve eklenecekler

- Yeni endpoint: `POST /api/articles/:slug/comments/:id/replies`.
- Bütün Comment cevaplarına `parentId` alanı eklenir; mevcut alanların değerleri değişmez.
- Yorum tablosuna üst yorum kolonu ve migration eklenir; üst yorum silinince kolon boşalır.
- Yeni bildirim türü `reply` eklenir.
- Web'de cevaplar üst yorumun altında gösterilir; üst düzey yorumların sırası aynı kalır.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- Makale sayfasında yorumları gösterme: bugün bütün yorumlar en yeniden eskiye tek listede görünür → bu işten sonra bu sıra üst düzey yorumlarda geçerlidir, cevaplar üst yorumun altında eskiden yeniye görünür.
