# En sevilen yazıların altında tek çizgi ve eşit boşluk

## Neden

Profildeki `En Sevilen Yazıları` alanının altında üst üste iki ayırıcı çizgi görünüyor. Ayrıca içerik uyarılı yazının altında öteki yazılara göre daha büyük bir boşluk kalıyor (bulgular #673/1 ve #673/2).

## Ne değişiyor

- Alan ile ilk yazı kartı arasında tek çizgi kalır.
- Uyarılı yazının altındaki boşluk öteki yazılarınkiyle aynı olur; uyarılı yazı listenin sonundayken de.

## Kullanıcı

Bir yazarın profil sayfasını açan herkes.

## Kapsam dışı

- Yazı kartlarındaki ve yazı sayfasındaki içerik uyarısı etiketinin boşlukları.
- Alanın başlığı, sıralaması, metinleri ve göründüğü yerler.
- Yazı kartları arasındaki çizgiler.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`.

### Mevcut durum

- `.top-articles` alanının kendi alt çizgisi var: `conduit-web:public/styles.css:1887`
- Her yazı kartının, ilki dahil, üst çizgisi var; bu yüzden alanın altında iki çizgi oluşuyor: `conduit-web:public/styles.css:1260`
- Uyarı etiketi bir `p` öğesidir: `conduit-web:src/ContentWarning.tsx:11`
- Her `p` 1rem alt boşluk alıyor ve alandaki etiket bunu sıfırlamıyor: `conduit-web:public/styles.css:198`
- Alandaki öğeler arasındaki olağan boşluk 0.5rem'dir: `conduit-web:public/styles.css:1903`
- Alan, profilde yazı listesinin hemen üstünde çizilir: `conduit-web:src/ProfilePage.tsx:195`

### Değişecekler ve eklenecekler

- Bugün alanın altında iki çizgi görünür; bu işten sonra yalnızca ilk yazı kartının üst çizgisi görünür.
- Bugün uyarılı yazının altında 16 px boşluk kalır; bu işten sonra öteki yazılardaki gibi 8 px olur. Uyarılı yazı sondaysa alanın altındaki fazladan boşluk da kalkar.
- `author-top-articles` capability'sine bunu tanımlayan yeni bir gereksinim eklenir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
