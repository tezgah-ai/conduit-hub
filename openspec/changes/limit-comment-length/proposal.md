# Çok uzun yorumlar reddedilsin

## Neden

Yorumlarda uzunluk sınırı yok. Çok uzun bir metin hem sayfayı hem sunucuyu yoruyor.

## Ne değişiyor

Yorum, cevap ve yorum düzenleme için metin en çok 5000 karakter olur. Daha uzun metin kaydedilmez. Kullanıcı nedenini Türkçe görür ve yazdığı metin alanda kalır. Daha önce yazılmış uzun yorumlar olduğu gibi durur.

## Kullanıcı

Makaleye yorum ya da cevap yazan, kendi yorumunu düzenleyen oturumlu kullanıcı.

## Kapsam dışı

- Eski uzun yorumları kısaltmak, silmek, gizlemek ya da katlayarak göstermek.
- Yazarken karakter sayacı ya da sınır uyarısı.
- Makale, biyografi gibi başka metin alanlarına sınır koymak.
- İstek gövdesinin byte boyutuna genel bir sınır koymak.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: sınır ve hata cevabı.
2. `conduit-web`: hata listesinin görünüm alanına getirilmesi.

### Mevcut durum

- Yorum metninde uzunluk sınırı yok; boş olmayan, küfürsüz her uzunlukta string kabul ediliyor, 5001 karakterlik yorum bugün 201 alıyor: `conduit-api:src/conduit/services/validation.py:290`
- `MAX_LENGTHS` yalnızca `username` ve `email` alanlarını sınırlıyor: `conduit-api:src/conduit/services/validation.py:16`
- Yorum ekleme, cevap ve düzenleme aynı doğrulamayı kullanıyor: `conduit-api:src/conduit/services/comments.py:39`, `conduit-api:src/conduit/services/comments.py:58`, `conduit-api:src/conduit/services/comments.py:148`
- Düzenlemede metin aynıysa bugün 200 dönüyor ve yorum değişmiyor: `conduit-api:src/conduit/services/comments.py:153`, AC-comments-028
- Web uygulaması `is too long (maximum is N characters)` mesajını zaten Türkçeye çeviriyor: `conduit-web:src/api.ts:176`
- Reddedilen yorumda, cevapta ve düzenlemede yazılan metin bugün alanda kalıyor: `conduit-web:src/Comments.tsx:217`, `conduit-web:src/Comments.tsx:282`, `conduit-web:src/Comments.tsx:247`
- Yorum hataları yorum bölümünün en üstündeki listede gösteriliyor; alttaki bir formdan bakınca ekran dışında kalabiliyor: `conduit-web:src/Comments.tsx:408`

### Değişecekler ve eklenecekler

- 5000 karakterden uzun yorum, cevap ve düzenleme bugün kaydediliyor; bu işten sonra 422 ile reddedilecek.
- Uzunluk kontrolü küfür kontrolünden önce yapılacak.
- Web uygulaması uzunluk hatasında hata listesini görünüm alanına getirecek.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `Yorum ekleme`: bugün her uzunlukta metin kaydediliyor (yorum ve cevapta 201, düzenlemede 200) → bu işten sonra 5000 karakterden uzun metin 422 alır ve kaydedilmez; eski uzun bir yorum, metni değiştirilmeden kaydedilse de reddedilir.

## Kapsanan bulgular

- `#394/5`: yorum `body` alanında uzunluk sınırı yok ve küfür kontrolü uzun metni ayrıştırıyor.
- `#238/1`: yorum uzunluğu sınırsız olduğu için etiket işlemenin belleği metinle büyüyor (yorum uzunluğu sınırı kısmı).
