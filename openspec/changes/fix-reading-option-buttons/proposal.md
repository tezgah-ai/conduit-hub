# Okuma ayarları seçenek butonları eski sade biçimine döner

## Neden

Ortak buton biçimi seçenek grubu butonlarına uygulanmayacaktı. `Okuma ayarları` panelindeki seçenek butonları yine de ortak biçimin yüksekliğini, kalın yazısını ve dolgusunu aldı (`#304/1`).

## Ne değişiyor

`Yazı boyutu`, `Yazı tipi` ve `Zemin` butonları 44 px en az yükseklik, 700 kalınlık ve yeni dolgu yerine önceki değerleri alır: en az yükseklik yok, normal kalınlık, 0.25rem 0.5rem dolgu. Köşeleri bugünkü gibi hafif yuvarlak kalır.

## Kullanıcı

Makale sayfasında `Okuma ayarları` panelini açan ziyaretçi ve giriş yapmış kullanıcı.

## Kapsam dışı

- `Okuma ayarları` (`Aa`) düğmesinin ve `İşlemler` çubuğundaki öteki butonların biçimi.
- Sayfalardaki öteki butonların hap biçimi.
- Seçenek butonlarının köşe yarıçapı, renkleri ve seçili butonun görünümü.
- Panelin yeri, boyutu ve seçeneklerin davranışı.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-web`: stil dosyası.

### Mevcut durum

- Seçenek butonları `btn btn-sm btn-outline-secondary` class'larını taşır: `conduit-web:src/ReadingSettings.tsx:55`
- Bu yüzden 700 kalınlık ve en az 44 px yükseklik alırlar: `conduit-web:public/styles.css:461`, `conduit-web:public/styles.css:463`
- Dolguları `.btn-sm` kuralından gelen 0.25rem 0.75rem'dir: `conduit-web:public/styles.css:763`
- Köşeleri 99px değil 9px'tir; bulgudaki köşe sorunu bugün yoktur: `conduit-web:public/styles.css:2678`
- Ortak buton kuralı seçenek grubu butonlarını kapsamaz: `openspec/specs/button-style/spec.md`
- Tasarım taslağı seçenek butonlarını en az 44 px yüksekliğinde çizer: `conduit-hub:docs/design/kanal.html:155`

### Değişecekler ve eklenecekler

- Seçenek butonlarının yüksekliği 44 px'ten yaklaşık 28 px'e iner, yazıları normal kalınlığa döner, yatay dolguları azalır.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `Okuma ayarları seçenek butonları sade biçimdedir`: bugün paneldeki seçenek butonları en az 44 px yüksek ve 700 kalınlıkta → bu işten sonra içeriği kadar yüksek (yaklaşık 28 px) ve normal kalınlıkta.
