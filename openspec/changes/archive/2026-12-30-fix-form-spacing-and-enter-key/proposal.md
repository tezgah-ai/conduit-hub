# Yapışık formlara boşluk ve bölünmeyen Enter tuşu

## Neden

Liste oluşturma, liste adı değiştirme ve yazım hatası bildirme formlarında kutular, düğmeler ve altlarındaki metinler birbirine yapışık duruyor. Klavye kısayolları penceresinde `Enter` yazısı iki satıra bölünüyor. Bilinen bulgular: #520/1, #554/1, #558/1.

## Ne değişiyor

- `Yeni liste adı` formunda (Listelerim sayfası ve makale sayfasındaki `Listeye Ekle` paneli) alan, `Oluştur` düğmesi ve altındaki içerik arasına boşluk girer.
- Liste sayfasındaki ad değiştirme formunda `Liste adı` alanı ile `Kaydet` ve `Vazgeç` düğmeleri arasına boşluk girer.
- Yazım hatası formunda alanlar, etiketler ve düğmeler arasına, `Yazım Hatası Bildir` düğmesinin altına boşluk girer.
- Kısayol penceresinde `Enter` tek satırda ve tek çerçeve içinde durur.

## Kullanıcı

Liste açan ya da adını değiştiren üye, yazım hatası bildiren okuyucu ve kısayol penceresini açan her ziyaretçi.

## Kapsam dışı

- `Listeye Ekle` panelinin geniş ekranda görünüm alanından taşması (#520/2).
- Anket, yorum, editör ve öteki formların boşlukları.
- Yazarın gördüğü `Yazım önerileri` kartlarının görünümü.
- Formların metinleri, doğrulama kuralları ve davranışı.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`. Acceptance test'ler hub'dadır; hub'ın kodu değişmez.

### Mevcut durum

- `Yeni liste adı` formunda alan ile `Oluştur` düğmesi arada boşluk veren bir sarmalayıcı olmadan art arda gelir: `conduit-web:src/NewListForm.tsx:22`
- Aynı form Listelerim sayfasında ve `Listeye Ekle` panelinde kullanılır: `conduit-web:src/ListsPage.tsx:46`, `conduit-web:src/AddToList.tsx:136`
- Listelerim sayfasında formun hemen ardından `Henüz listeniz yok.` metni ya da liste gelir: `conduit-web:src/ListsPage.tsx:47`
- Ad değiştirme formunda `Liste adı` alanının hemen ardından düğme satırı gelir: `conduit-web:src/ListPage.tsx:216`
- Yazım hatası formunda alanlar, etiketler ve düğme satırı boşluk sınıfı olmadan art arda gelir: `conduit-web:src/TypoSuggestions.tsx:71`
- `.btn-row` üst boşluğu yalnızca `.card-block` içinde verir: `conduit-web:public/styles.css:503`
- Kısayol penceresinde tuş sütunu `4rem` genişliğindedir: `conduit-web:public/styles.css:2999`
- Sayfa genelindeki `overflow-wrap: anywhere` sözcüğün ortadan bölünmesine izin verir: `conduit-web:public/styles.css:95`

### Değişecekler ve eklenecekler

- `conduit-web`: üç formun boşlukları ve kısayol penceresinin tuş sütunu. API değişmez.
- Yeni senaryolar: `AC-form-fields-006` ile `AC-form-fields-010` arası ve `AC-keyboard-shortcuts-019`.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
