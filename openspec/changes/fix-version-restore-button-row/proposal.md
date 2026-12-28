# Düzeltme: sürüm görünümünde dönüş butonu ayrı satırda

## Neden

`Eski Sürümler` sayfasında açılan sürümün etiketleri ile `Bu Sürüme Dön` butonu aynı satıra düşüyor. Buton bir etiket daha gibi görünüyor.

## Ne değişiyor

Açılan sürümde `Bu Sürüme Dön` butonu etiketlerin altında, aralarında boşluk olan ayrı bir satırda durur.

## Kullanıcı

Makalesinin eski bir sürümünü açıp okuyan yazar.

## Kapsam dışı

- Makale sayfası, editör ve ana sayfa gibi öteki yerlerdeki etiket listeleri.
- Butonun metni, rengi, boyutu ve davranışı.
- Sürüm sayfasının başka görsel düzenlemeleri.
- `#437/1` dışındaki reviewer bulguları.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

- `conduit-web`

### Mevcut durum

- Sürüm görünümünde etiket listesinin hemen ardından buton gelir: `conduit-web:src/VersionsPage.tsx:130`
- Buton `btn btn-primary` class'larını taşır ve kendi satırını zorlayan bir sarmalayıcısı yoktur: `conduit-web:src/VersionsPage.tsx:137`
- Bütün `ul.tag-list` öğeleri `display: inline-block` olduğu için buton aynı satıra akar: `conduit-web:public/styles.css:1125`
- Sürüm görünümünün etiket listesine özel bir stil yoktur; yalnızca buton için en az yükseklik ve yazı tipi tanımlıdır: `conduit-web:public/styles.css:3568`

### Değişecekler ve eklenecekler

- Sürüm görünümündeki etiket listesi kendi satırını kaplar ve altında boşluk bırakır; kural yalnızca `.version-content` içinde geçerlidir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok

## Kapsanan bulgular

- `#437/1`: açılan sürümde etiketler ile `Bu Sürüme Dön` butonunun aynı satıra düşmesi.

## Agent'ın kararları

- En alttaki etiket ile buton arasında en az 8 px dikey boşluk bırakılır (`AC-article-versions-023`); gerekçe: bulgu boşluk istiyor ama ölçü vermiyor, 8 px iki öğeyi gözle ayırmaya yeter.
- Düzeltme hem geniş ekranda hem telefonda geçerlidir (`AC-article-versions-023`); gerekçe: aynı yerleşim iki genişlikte de kullanılıyor.
