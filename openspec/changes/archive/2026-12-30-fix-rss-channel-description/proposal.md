# RSS'te kullanıcı adı ve etiket düz metin görünsün

## Neden

RSS okuyucuları `description` alanını HTML sayar. Yazar ve etiket RSS adreslerinin kanal açıklaması, kullanıcı adını ya da etiketi HTML escape etmeden taşıyor. Bu yüzden `<img src=x onerror=alert(1)>` gibi bir ad okuyucuda HTML olarak yorumlanabiliyor (bulgu #513/1).

## Ne değişiyor

RSS kanal açıklamasındaki `<`, `>` ve `&` karakterleri HTML escape edilir; okuyucu adı ve etiketi yazıldığı gibi gösterir. Kanal başlığı ve JSON Feed metinleri bugünkü gibi yazıldığı haliyle kalır.

## Kullanıcı

Bir yazarı ya da etiketi RSS okuyucusundan takip eden okuyucu.

## Kapsam dışı

- Kanal ve öğe başlıklarının (`title`) ve `dc:creator` alanının değişmesi: bunlar düz metin alanlarıdır.
- RSS öğe açıklamasının değişmesi: bugün de escape ediliyor.
- Kullanıcı adında ya da etikette hangi karakterlere izin verildiğinin değişmesi.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

- `conduit-api`: tek etkilenen repo.

### Mevcut durum

- Yazar kanalının açıklaması kullanıcı adıyla olduğu gibi kuruluyor: `conduit-api:src/conduit/api/rss.py:68`
- Etiket kanalının açıklaması etiketle olduğu gibi kuruluyor: `conduit-api:src/conduit/api/rss.py:75`
- Kanal açıklaması XML'e HTML escape edilmeden yazılıyor; `GET /api/rss/tags/<b>x</b>` için XML ayrıştırılınca açıklama `<b>x</b> etiketli son yazılar` oluyor: `conduit-api:src/conduit/api/rss.py:84`
- Öğe açıklaması ise HTML escape ediliyor: `conduit-api:src/conduit/api/rss.py:95`
- JSON Feed `description` alanı aynı kaynak metni kullanıyor ve düz metin olarak veriyor: `conduit-api:src/conduit/api/rss.py:123`
- JSON Feed `description` değerinin RSS kanal `description` değerine eşit olduğunu AC-json-feed-001 ve AC-json-feed-002 yazıyor.

### Değişecekler ve eklenecekler

- RSS kanal `description` değeri `<`, `>`, `&` için HTML escape edilir. Bu karakterleri taşıyan bir ad ya da etiket için bugünkü cevap değişir.
- JSON Feed `description` değeri değişmez. Bu karakterleri taşıyan adlarda artık RSS değerine birebir değil, entity'leri çözülmüş haline eşittir.
- Yeni senaryolar: AC-rss-014, AC-rss-015, AC-rss-016, AC-json-feed-014.

### Etkilenen mevcut acceptance example'ler

- AC-json-feed-001
- AC-json-feed-002

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `AC-json-feed-001`: bugün JSON `description` yazarın RSS `channel` `description` değerine birebir eşit → bu işten sonra o değerin HTML entity'leri çözülmüş haline eşit.
- `AC-json-feed-002`: bugün JSON `description` etiketin RSS `channel` `description` değerine birebir eşit → bu işten sonra o değerin HTML entity'leri çözülmüş haline eşit.
