# Editöre biçimlendirme düğmeleri

## Neden

Yazar, kalın ya da başlık yapmak için Markdown işaretlerini yazması gerektiğini bilmiyor. Editörde bunu gösteren ya da onun yerine yapan bir araç yok.

## Ne değişiyor

Editörde gövde alanının üstüne `Kalın`, `Eğik`, `Başlık`, `Liste` ve `Link` düğmeleri gelir. Seçili metne düğmeyle Markdown işareti eklenir, aynı düğmeye bir daha basınca işaret kalkar. Gövde yine Markdown metni olarak yazılır ve saklanır.

## Kullanıcı

Yeni makale yazan ya da makalesini düzenleyen, Markdown bilmeyen yazar.

## Kapsam dışı

- Yazarken biçimli görünüm (WYSIWYG); gövde alanında işaretler görünmeye devam eder, sonucu `Önizle` gösterir.
- Yorum ve başka yazı alanlarına düğme eklemek.
- Klavye kısayolları (`Ctrl+B` gibi).
- Numaralı liste, alıntı, kod, resim ve tablo düğmeleri; başlık düzeyi seçimi.
- İmlecin bulunduğu biçime göre düğmeyi basılı göstermek.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

- `conduit-web`: tek repo. API değişmez.

### Mevcut durum

- Gövde düz bir `textarea[name="body"]` alanıdır; üstünde araç yoktur, yalnızca `Makalenizi yazın (Markdown)` yer tutucusu vardır: `conduit-web:src/EditorPage.tsx:272`
- Kaydedilmemiş kopya seçim beklerken gövde alanı devre dışıdır: `conduit-web:src/EditorPage.tsx:280`
- Tarayıcıdaki kopya ve önizleme formun durumundaki `body` değerinden beslenir: `conduit-web:src/EditorPage.tsx:121`, `conduit-web:src/EditorPage.tsx:375`
- Gövde `markdown-it` ile çizilir, ham HTML kapalıdır: `conduit-web:src/Markdown.tsx:14`
- Editör sayfasındaki her `.btn` en az 44 px yüksek ve hap biçimindedir: `AC-button-style-003`

### Değişecekler ve eklenecekler

- Gövde alanının üstüne beş düğmeli bir biçimlendirme çubuğu eklenir.
- Düğmeler gövde metnine Markdown işareti ekler ve kaldırır; form durumu, saklanan kopya ve önizleme bu metni görür.
- Var olan alanlar, yayım butonları ve kaydedilen veri biçimi değişmez.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
