# Yorumda kişi etiketleme

## Neden

Bir yorumda birine seslenildiğinde o kişinin bundan haberi olmuyor. Makalenin yazarı değilse hiçbir bildirim almıyor.

## Ne değişiyor

Yeni bir yorumda `@<username>` yazılınca o kullanıcıya bildirim gider. Bildirim, bildirimler sayfasında görünür, okunmamış sayısına eklenir ve makaleye götürür. Bildirim metni Türkçedir: `<username>, <title> makalesindeki bir yorumda sizden bahsetti`.

## Kullanıcı

Yorum yazan oturumlu kullanıcı ve yorumda etiketlenen kullanıcı.

## Kapsam dışı

- Yorum düzenlenirken eklenen etiket için bildirim.
- Yazarken kullanıcı adı önerisi (autocomplete).
- Yorum metninde `@<username>` ifadesinin profil linkine dönüşmesi.
- Makale metninde, açıklamada ya da bio'da etiketleme.
- Boşluk içeren kullanıcı adlarını etiketleme.
- Bu işten önce yazılmış yorumlar için bildirim.
- E-posta bildirimi.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: etiketleri bulur ve `mention` türünde bildirim oluşturur.
2. `conduit-web`: yeni bildirim türünü gösterir.

### Mevcut durum

- Yorum bildirimi yalnızca makalenin yazarına gider; yorum metni okunmaz. Bugün `@ali` içeren bir yorum 201 döner ve `ali` makalenin yazarı değilse bildirim almaz: `conduit-api:src/conduit/services/notifications.py:25`
- Bildirim türleri `follow`, `favorite` ve `comment`'tir; `type` kolonu düz metindir, veritabanında tür kısıtı yoktur: `conduit-api:migrations/versions/0009_create_notifications.py:22`
- Yorum silinince ona bağlı bildirimleri veritabanı siler: `conduit-api:migrations/versions/0009_create_notifications.py:33`
- Kullanıcı adı için karakter kısıtı yoktur, yalnızca kenar boşluğu atılır ve uzunluk sınırlanır: `conduit-api:src/conduit/services/validation.py:15`
- Kullanıcı adını harf büyüklüğüne bakmadan arayan bir sorgu vardır: `conduit-api:src/conduit/repositories/users.py:20`
- Web uygulaması bildirim metnini yalnızca üç tür için üretir: `conduit-web:src/NotificationsPage.tsx:13`
- Yorum düzenlemek bildirim oluşturmaz: AC-comments-031

### Değişecekler ve eklenecekler

- Yeni yorum kaydedilirken metindeki etiketler bulunur ve etiketlenen her kullanıcıya `mention` bildirimi yazılır. Bugün bildirim almayan etiketli kullanıcı artık alır.
- Makalenin yazarı etiketlense de bugünkü gibi tek bir `comment` bildirimi alır.
- Yorum ekleme isteğinin cevabı değişmez.
- Bildirimler sayfası `mention` türü için metin gösterir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
