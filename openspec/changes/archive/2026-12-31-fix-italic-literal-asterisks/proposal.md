# Kalın ve eğik düğmeleri yazarın yıldızını silmesin

## Neden

Yazar `5 * 3` yazan bir yeri seçip `Eğik` butonuna basınca çarpım işareti siliniyor (bulgu #590/2). Biçim düğmesi yazarın metnini bozmamalı; yalnızca biçim işaretleri değişmeli.

## Ne değişiyor

`Kalın` ve `Eğik` butonları yazarın düz yıldızlarını korur. Düz yıldız şunlardır: iki yanı boşluk olan, `\*` biçiminde yazılan, satır içi kodun içinde kalan ya da eşi olmayan yıldız. Seçilen metindeki eşleşen biçim işaretleri bugünkü gibi eklenir, kaldırılır ya da birleştirilir.

## Kullanıcı

Editörde makale yazan yazar.

## Kapsam dışı

- Yıldızın başına `\` eklemek ya da eğik için `_` işaretine geçmek: boşluksuz düz yıldız (`5*3`) eğik yapılınca gövdede kalır, ama önizleme onu Markdown kuralıyla biçim işareti sayabilir.
- `Başlık`, `Liste` ve `Link` butonlarının davranışı.
- Makale ve yorumlardaki Markdown gösterimi.
- Daha önce silinmiş yıldızları geri getirmek.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`. Acceptance test'ler `conduit-hub`'dadır; hub'da ürün kodu değişmez.

### Mevcut durum

- `Eğik`, seçimin içinde tek sayıda yıldızdan oluşan her diziyi biçim işareti sayıp siler; `5 * 3` seçiliyken gövde `*5  3*` olur ve çarpım işareti kaybolur: `conduit-web:src/bodyFormat.ts:63`
- `Kalın` aynı yolla iki ya da daha çok yıldızlık her diziden iki yıldız siler (`2 ** 3`): `conduit-web:src/bodyFormat.ts:67`
- Seçimin baş ve sonundaki yıldızlar kaçışlı ya da boşlukla ayrılmış olsa da işaret sayılıp ayrılır: `conduit-web:src/bodyFormat.ts:57`
- Seçim içindeki aynı biçim işaretleri kaldırılıp parçanın tamamı sarılır: `conduit-web:src/bodyFormat.ts:61`
- İki buton da bu tek fonksiyonu kullanır: `conduit-web:src/bodyFormat.ts:148`
- Butonların bugünkü gereksinimi düz yıldızlardan söz etmez: `openspec/specs/editor/spec.md:255`

### Değişecekler ve eklenecekler

- `5 * 3` seçiliyken `Eğik` sonucu bugünkü `*5  3*` yerine `*5 * 3*` olur.
- Aynı koruma `\*`, satır içi kod, eşi olmayan yıldız ve `Kalın` için de geçerli olur.
- Seçimin ucunda kalan düz yıldız işaretlerin dışında bırakılır.
- `editor` capability'sinde `Kalın ve eğik düğmeleri` gereksinimine bir cümle ve yeni senaryolar eklenir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- Kalın ve eğik düğmeleri: bugün seçimdeki düz yıldızlar da biçim işareti sayılıp silinebiliyor → bu işten sonra düz yıldızlar gövdede kalır, yalnızca biçim işaretleri değişir.
