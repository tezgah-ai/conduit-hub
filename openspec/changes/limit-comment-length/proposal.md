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
- Onaylı bir example, 110 eşleşmeyen etiketli (yaklaşık 11.000 karakterlik) yorum için 201 ve `ali` kullanıcısına bildirim bekliyor: `openspec/specs/notifications/spec.md:346`, AC-notifications-071
- Etiket adayları yaklaşık 1.000 adlık gruplar hâlinde işleniyor; 97 noktalı 40 etiket (yaklaşık 4.100 karakter) bir grubu aşıyor: `conduit-api:src/conduit/services/mentions.py:12`, `conduit-api:src/conduit/services/mentions.py:66`

### Değişecekler ve eklenecekler

- 5000 karakterden uzun yorum, cevap ve düzenleme bugün kaydediliyor; bu işten sonra 422 ile reddedilecek.
- Uzunluk kontrolü küfür kontrolünden önce yapılacak.
- Web uygulaması uzunluk hatasında hata listesini görünüm alanına getirecek.

### Etkilenen mevcut acceptance example'ler

- AC-notifications-071

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `Yorum ekleme`: bugün her uzunlukta metin kaydediliyor (yorum ve cevapta 201, düzenlemede 200) → bu işten sonra 5000 karakterden uzun metin 422 alır ve kaydedilmez; eski uzun bir yorum, metni değiştirilmeden kaydedilse de reddedilir.
- `AC-notifications-071`: bugün 110 eşleşmeyen etiketli (yaklaşık 11.000 karakterlik) yorumdan 201 ve bildirim bekliyor → bu işten sonra aynı sonucu 40 etiketli (yaklaşık 4.100 karakterlik) yorumdan bekler, çünkü eski metin sınırı aşıyor.
