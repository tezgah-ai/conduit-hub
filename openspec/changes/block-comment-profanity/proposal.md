# Yorumlarda küfrü engelleme

## Neden

Yorumlarda küfür görmek istemiyoruz. Bugün boş olmayan her metin yorum olarak kaydediliyor.

## Ne değişiyor

Sabit bir listedeki Türkçe ya da İngilizce küfürlerden birini içeren yorum kaydedilmez. Hem yorum ekleme hem düzenleme `422` ve `{"errors": {"body": ["contains profanity"]}}` döndürür. Web uygulaması bu hatayı mevcut hata listesinde `body contains profanity` olarak gösterir.

## Kullanıcı

Yorum yazan kullanıcı küfürlü metni gönderemez; hatayı görür, metni düzeltip yeniden gönderir. Yorumları okuyanlar yeni küfürlü yorum görmez.

## Kapsam dışı

- Bu işten önce yazılmış yorumlar silinmez, gizlenmez, maskelenmez.
- Makale başlığı, açıklaması, metni, etiketler, `bio` ve `username` denetlenmez.
- Kaçamak yazımlar yakalanmaz (`s.h.i.t`, `f*ck`, `sh1t`, harf tekrarı).
- Listede olmayan çekimli ya da ekli biçimler yakalanmaz.
- Listenin arayüzden yönetilmesi ve makine öğrenmesiyle ya da dış servisle denetim yoktur.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-api`. `conduit-web` API hatalarını zaten gösterdiği için kodu değişmez.

### Mevcut durum

- Yorum `body` alanında yalnızca boş ve string olmayan değer reddedilir; küfürlü metin `201` ile kaydedilir: `conduit-api:src/conduit/services/validation.py:208`
- Yorum ekleme bu doğrulamayı kullanır: `conduit-api:src/conduit/services/comments.py:28`
- Yorum düzenleme aynı doğrulamayı sahiplik kontrolünden sonra kullanır; küfürlü metin `200` ile kaydedilir: `conduit-api:src/conduit/services/comments.py:63`
- Web yorum ekleme reddedilince hataları gösterir ve alandaki metni korur: `conduit-web:src/Comments.tsx:101`
- API hataları `<alan> <mesaj>` biçiminde okunur: `conduit-web:src/api.ts:62`

### Değişecekler ve eklenecekler

- Küfürlü metinle yorum ekleme bugünkü `201` yerine `422` döner.
- Küfürlü metinle yorum düzenleme bugünkü `200` yerine `422` döner.
- API'ye sabit bir küfür listesi ve kelime eşleştirmesi eklenir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- Yorum ekleme: bugün küfür içeren `body` `201` ile kaydediliyor → bu işten sonra `422` döner ve yorum oluşmaz.
- Yorum düzenleme: bugün küfür içeren `body` `200` ile kaydediliyor (eski küfürlü yorumu aynı metinle kaydetmek dahil) → bu işten sonra `422` döner ve yorum değişmez.
