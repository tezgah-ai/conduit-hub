# Okuma ayarlarında yalnızca seçili seçenek kalın yazılır

## Neden

Ortak buton biçimi seçenek grubu butonlarına uygulanmayacaktı. `Okuma ayarları` panelindeki seçenek butonları yine de ortak biçimin kalın yazısını ve dolgusunu aldı (`#304/1`). Hepsi kalın olduğu için seçili olan yazıdan ayırt edilemiyor. 44 px yükseklik ise telefonda rahat basıldığı için isteniyor ve kalır.

## Ne değişiyor

`Yazı boyutu`, `Yazı tipi` ve `Zemin` butonlarında yalnızca seçili olan kalın yazılır, ötekiler normal kalınlıktadır. Dolguları önceki değere (0.25rem 0.5rem) döner. Yükseklikleri en az 44 px kalır; dolgu azalınca kısa adlı butonlar daralmasın diye genişlikleri de en az 44 px olur.

## Kullanıcı

Makale sayfasında `Okuma ayarları` panelini açan ziyaretçi ve giriş yapmış kullanıcı.

## Kapsam dışı

- Seçenek butonlarının yüksekliğini küçültmek.
- Seçenek butonlarının köşe yarıçapı ve renkleri.
- `Okuma ayarları` (`Aa`) düğmesinin ve `İşlemler` çubuğundaki öteki butonların biçimi.
- Sayfalardaki öteki butonların biçimi.
- Panelin yeri ve seçeneklerin davranışı.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-web`: stil dosyası.

### Mevcut durum

- Seçenek butonları `btn btn-sm btn-outline-secondary` class'larını ve seçimi gösteren `aria-pressed` değerini taşır: `conduit-web:src/ReadingSettings.tsx:55`
- Seçili olsun olmasın hepsi 700 kalınlıktadır: `conduit-web:public/styles.css:461`
- En az 44 px yüksekliktedirler: `conduit-web:public/styles.css:463`
- Dolguları `.btn-sm` kuralından gelen 0.25rem 0.75rem'dir: `conduit-web:public/styles.css:763`
- Köşeleri 9px'tir; bulgudaki 99px köşe sorunu bugün yoktur: `conduit-web:public/styles.css:2678`
- Seçili buton bugün dolu renkle gösterilir: `conduit-web:public/styles.css:2689`
- Ortak buton kuralı seçenek grubu butonlarını kapsamaz: `openspec/specs/button-style/spec.md`
- Tasarım taslağı seçenek butonlarını en az 44 px yüksekliğinde ve seçili olanı kalın çizer: `conduit-hub:docs/design/kanal.html:155`

### Değişecekler ve eklenecekler

- Seçili olmayan seçenek butonlarının yazısı 700'den normal kalınlığa döner; seçili olan 700 kalır.
- Seçenek butonlarının yatay dolgusu 12 px'ten 8 px'e iner.
- Seçenek butonlarına 44 px en az genişlik eklenir; en az yükseklik değişmez.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `Okuma ayarlarında yalnızca seçili seçenek kalındır`: bugün paneldeki bütün seçenek butonları 700 kalınlıkta ve yatayda 12 px dolguludur → bu işten sonra yalnızca seçili olan 700, ötekiler normal kalınlıktadır ve yatay dolgu 8 px'tir.
