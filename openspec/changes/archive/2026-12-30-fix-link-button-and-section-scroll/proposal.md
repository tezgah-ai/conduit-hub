# Link düğmesi ve bölüm linki düzeltmesi

## Neden

Editörde metninde köşeli parantez ya da resim olan bir linkin üstünde `Link` düğmesine basınca Markdown bozuluyor. Bölüm linkiyle açılan yazıda kaydırma çubuğuyla başka yere giden okuyan da sayfanın boyu değişince başlığa geri çekiliyor.

## Ne değişiyor

- `Link` düğmesi, metninde köşeli parantez ya da resim olan linki de tek bir link olarak tanır ve metnine döndürür.
- Bölüm adresiyle açılan sayfada okuyan hangi yolla kaydırırsa kaydırsın, sayfa onu başlığa geri götürmez.

## Kullanıcı

Editörde yazı yazan yazar ve bölüm linkiyle gelen okuyan.

## Kapsam dışı

- Link metninde iki ve daha çok düzey iç içe köşeli parantez (`[a [b [c]]](...)`).
- `Kalın` ve `Eğik` düğmelerinin yıldız silmesi (#590/2).
- `Bölüm linki` alanında adresin başının kesik görünmesi (#596/2).

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`.

### Mevcut durum

- Link kalıbı link metninde `]` karakterine izin vermiyor; `[[1] kaynak](https://a.com)` ve `[![a](r.png)](https://b.com)` bir bütün olarak eşleşmiyor: `conduit-web:src/bodyFormat.ts:13`
- İmleç `[[1] kaynak](https://a.com)` içindeyken hiçbir link eşleşmediği için imlecin yerine yeni bir `[link metni](https://)` ekleniyor: `conduit-web:src/bodyFormat.ts:227`
- Resimli linkte imleç resmin içindeyken gövde değişmiyor: `conduit-web:src/bodyFormat.ts:214`
- Resimli linkte imleç dış adresteyken linkin içine yeni bir link ekleniyor: `conduit-web:src/bodyFormat.ts:230`
- Okuyanın kaydırdığı yalnızca `wheel`, `touchstart`, `pointerdown`, `mousedown` ve `keydown` olaylarından anlaşılıyor; `scroll` dinlenmiyor: `conduit-web:src/useSectionTarget.ts:7`
- Sayfanın boyu her değiştiğinde başlık yeniden hizalanıyor: `conduit-web:src/useSectionTarget.ts:40`
- Masaüstü tarayıcıda kaydırma çubuğunu sürüklemek bu olayları göndermiyor [tahmin]

### Değişecekler ve eklenecekler

- `Link` düğmesinin link tanıması genişler. Resimli linkte imleç resmin içindeyken gövde bugün değişmiyor; bu işten sonra dış link kalkar ve resim kalır.
- Bölüm hizalaması, okuyanın kaydırması görülünce de durur.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `Link düğmesi`: bugün metninde köşeli parantez ya da resim olan linkte düğme yeni bir link ekliyor ya da (imleç resimdeyken) hiçbir şey yapmıyor → bu işten sonra link metnine döner.
- `Bölüm adresi başlığa götürür`: bugün kaydırma çubuğuyla uzaklaşan okuyan, sayfanın boyu değişince başlığa geri çekiliyor → bu işten sonra bulunduğu yerde kalır.
