# Kenar çubuğundaki etiketler tek parça dursun

## Neden

Pencere 900 px civarındayken ana sayfanın yanındaki etiketler iki satıra kırılıyor; etiketin adı bir satırda, yazı sayısı öbür satırda kalıyor ve hangi sayının hangi etikete ait olduğu zor okunuyor.

## Ne değişiyor

`Popüler Etiketler` kutusundaki her etiket, adı ve sayısıyla tek satırlık tek bir parça olarak görünür. Satırın kalanına sığmayan etiket bütün olarak alt satıra geçer. Kutunun tamamından uzun olan adın sonu `…` ile kısaltılır; sayı görünür kalır ve kutudan hiçbir şey taşmaz.

## Kullanıcı

Ana sayfadaki popüler etiketlere bakan herkes (oturumlu ya da oturumsuz ziyaretçi).

## Kapsam dışı

- Makale kartlarındaki, makale, taslak ve sürüm sayfalarındaki, editördeki etiketler.
- `Akışım` sekmesindeki takip edilen etiket listesi ve etiket sekmesi.
- Kenar çubuğunun genişliği, yeri, etiketlerin sırası ve sayısı.
- Etiket adına uzunluk sınırı koymak.
- `#329/9` bulgusundaki üst menü sıkışması.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

- `conduit-web`: tek değişen repo. API değişmez.

### Mevcut durum

- Kenar çubuğu her etiketi tek metinli bir link olarak çizer: `<ad> (<sayı>)`, sayı yoksa yalnızca `<ad>` (`conduit-web:src/HomePage.tsx:390`).
- Etiket hapında metnin satır kırmasını engelleyen bir kural yoktur (`conduit-web:public/styles.css:1094`).
- Kenar çubuğu uzun metni herhangi bir yerden kırar; bugün uzun etiket adı hapın içinde birkaç satıra bölünür (`conduit-web:public/styles.css:3136`).
- Kenar çubuğu 900 px ve üstünde 280 px genişliğinde bir sütundur (`conduit-web:public/styles.css:3191`).
- API etiket adına uzunluk sınırı koymaz (`conduit-api:src/conduit/services/validation.py:217`).
- Link metninin `<etiket> (<sayı>)` olması mevcut senaryoda yazılıdır (`AC-article-list-040`).

### Değişecekler ve eklenecekler

- Kenar çubuğu etiketi tek satırda kalır; sığmayan etiket bütün olarak alt satıra geçer.
- Kutudan uzun ad bugün birkaç satıra bölünürken bu işten sonra tek satırda `…` ile kısaltılır (mevcut davranış değişir).
- Kısaltılmış etiketin tam adı, linkin üzerine gelince görünür.
- Linkin metni ve gittiği adres aynı kalır.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- Popüler etiketlerde yazı sayısı: bugün kenar çubuğuna sığmayan etiket hapın içinde birkaç satıra bölünüyor → bu işten sonra tek satırda kalıyor, kutudan uzun adın sonu `…` ile kısaltılıyor.
