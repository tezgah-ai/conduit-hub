# Makaledeki kod örneklerini okunur yapma

## Neden

Makale gövdesindeki kod küçük ve sayfayla aynı zemindedir; metinle karışıyor ve zor okunuyor.

## Ne değişiyor

- Kod bloğu ve satır içi kod hafif bir zemin üzerinde görünür. Zemin açık, koyu ve kâğıt görünümde kendi tonunu alır.
- Kod yazısı büyür: `Normal` kademede kod bloğu 13 px yerine 15 px, satır içi kod çevresindeki yazının 0,875 katı olur.
- Uzun kod satırı alt satıra sarılmaz, kendi bloğunun içinde yana kayar.

## Kullanıcı

Makale okuyan ziyaretçi ve giriş yapmış kullanıcı; yazısına kod koyan yazar.

## Kapsam dışı

- Sözdizimi renklendirme, satır numarası ve dil etiketi.
- Kodu kopyalama butonu.
- Yorumlarda, profil metninde, makale kartlarında ve editörde kod görünümü.
- Koda ayrı bir yazı tipi dosyası eklemek.
- Yazdırma görünümüne kod zemini eklemek; çıktı beyaz zeminde kalır.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`.

### Mevcut durum

- Kod bloğunun yazısı `Normal` kademede 13 px'tir (`0.8125rem` ve kademe farkı): `conduit-web:public/styles.css:2616`
- Satır içi kod çevresindeki yazının 13/16'sı kadardır: `conduit-web:public/styles.css:2612`
- Kod bloğu ve satır içi kod için zemin kuralı yoktur; blokta yalnızca taşma ve boşluk ayarlanır: `conduit-web:public/styles.css:2282`
- Uzun kod satırı bugün de bloğun içinde kayar: AC-responsive-layout-008
- Yazdırma görünümünde makale sayfasındaki bütün zeminler şeffaftır: `conduit-web:public/styles.css:3103`
- Yazdırma görünümünde uzun kod satırı alt satıra sarılır: AC-article-print-007
- Kod bloğunun boyutu okuma ayarındaki kademeye bağlıdır: `openspec/specs/reading-preferences/spec.md`

### Değişecekler ve eklenecekler

- Makale gövdesindeki koda açık, koyu ve kâğıt görünüm için zemin eklenir.
- Kod bloğu ve satır içi kod yazısı bütün kademelerde büyür; bugünkü boyut değişir.
- Uzun satırın blok içinde kayması senaryoyla sabitlenir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- Makale yazı boyutu: bugün `Normal` kademede kod bloğu 13 px, satır içi kod çevresindeki yazının 13/16'sı → bu işten sonra kod bloğu 15 px, satır içi kod çevresindeki yazının 0,875 katı.
