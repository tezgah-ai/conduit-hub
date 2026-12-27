# Düzeltme: çok etiketli yorumda sonraki etiketin düşmesi

## Neden

Onaylı davranışa göre bir yorumda metindeki sırayla en çok 10 farklı kullanıcı bildirim alır. Kodda ayrıca, onaylanmamış bir aday ad sınırı var. Çok sayıda eşleşmeyen etiket içeren bir yorumda bu sınır dolunca sonraki geçerli etiket, 10 kişi dolmamış olsa da bildirim almıyor (`#185/1`).

## Ne değişiyor

Aday ad sınırı kaldırılır. Etiketler, 10 alıcı bulunana ya da metin bitene kadar işlenir. Önünde kaç eşleşmeyen etiket olursa olsun geçerli etiket bildirim alır.

## Kullanıcı

Uzun ve çok etiketli bir yorum yazan oturumlu kullanıcı ve o yorumda etiketlenen kullanıcı.

## Kapsam dışı

- Yorum metnine uzunluk sınırı koymak.
- Sorgu yükü için yeni bir sınır koymak.
- 10 kişi sınırını, etiket ayrıştırma ve eşleştirme kurallarını değiştirmek.
- Bu düzeltmeden önce yazılmış yorumlar için sonradan bildirim oluşturmak.
- `#185/1` dışındaki bulgular.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: aday ad sınırını kaldırır.

### Mevcut durum

- Aday ad sınırı 10.000'dir: `conduit-api:src/conduit/services/mentions.py:14`
- Toplam aday bu sayıya ulaşınca metnin kalanı işlenmez. Bugün böyle bir yorum 201 döner ve sınırdan sonra etiketlenen kullanıcı bildirim almaz: `conduit-api:src/conduit/services/mentions.py:69`
- Adaylar zaten yaklaşık 1.000 adlık gruplar hâlinde üretilir: `conduit-api:src/conduit/services/mentions.py:71`
- Her grup için kullanıcılar ve yazanı engelleyenler ayrı sorgularla aranır, 10 alıcı bulununca durulur: `conduit-api:src/conduit/services/notifications.py:60`
- Yorum metninin uzunluk sınırı yoktur; sınır yalnızca `username` ve `email` alanlarına uygulanır: `conduit-api:src/conduit/services/validation.py:15`
- Onaylı gereksinim metindeki sırayla en çok 10 kullanıcı ister, aday ad sınırından söz etmez: `openspec/specs/notifications/spec.md:319`

### Değişecekler ve eklenecekler

- Bugün aday ad sınırından sonra kaldığı için bildirim almayan etiketli kullanıcı artık `mention` bildirimi alır.
- Yorum ekleme isteğinin cevabı değişmez.
- Çok uzun ve çok etiketli bir yorumda sorgu sayısı artık metnin uzunluğuyla artar.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- Etiket bildiriminin sınırları: bugün çok sayıda eşleşmeyen etiketten sonra gelen geçerli etiket bildirim üretmeyebilir → bu işten sonra 10 kişi sınırı dolmadıkça üretir.
