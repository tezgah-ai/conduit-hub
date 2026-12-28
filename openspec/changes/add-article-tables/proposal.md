# Makalede tablo gösterimi ve liste yazı boyutu

## Neden

Yazıya konan tablo sayfada `| Alan | Uzunluk |` ve `---` işaretli düz metin olarak çıkıyor. Maddeli listelerin yazısı da paragraflardan küçük olduğu için okurken göz yoruyor.

## Ne değişiyor

- Markdown tablo yazımı makale sayfasında başlık satırlı bir tablo olarak görünür.
- Tabloda yalnızca satırların arasında ince yatay çizgi olur; hücre çerçevesi yoktur. Başlık satırı kalındır ve altındaki çizgi daha belirgindir.
- Geniş tablo sayfayı yana kaydırmaz, kendi alanı içinde yana kayar.
- Liste yazısı paragrafla aynı boyda olur.
- Okuma ayarından seçilen yazı boyutu liste, tablo ve alıntıya da uygulanır.

## Kullanıcı

Makale okuyan ziyaretçi ve giriş yapmış kullanıcı; tablo ya da liste kullanan yazar.

## Kapsam dışı

- Editöre tablo ekleme düğmesi ya da önizleme.
- Yorumlarda, profil metninde ve makale kartlarında tablo.
- Başlık, kod bloğu ve yorum yazılarının boyutu.
- Tabloyu sıralama, süzme ya da ayrı pencerede açma.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`. `conduit-api` değişmez; acceptance test'ler `conduit-hub`'dadır.

### Mevcut durum

- Tablo ayrıştırma bilerek kapalıdır; tablo yazımı düz metin kalır: `conduit-web:src/Markdown.tsx:14`, AC-articles-049
- Gövde paragrafı 900 px ve üstünde 20 px artı kademe farkıdır: `conduit-web:public/styles.css:1362`
- Liste maddesi her genişlikte 16 px artı kademe farkıdır; `Büyük` seçiliyken 18 px olur: `conduit-web:public/styles.css:2548`, AC-reading-preferences-003
- Alıntının içindeki paragraf, paragraf kuralını aldığı için kademeyle zaten büyür: `conduit-web:public/styles.css:1360`
- Satır içi kod çevresindeki yazının 13/16'sı kadardır; liste içinde bu yüzden paragraftakinden küçüktür: `conduit-web:public/styles.css:2585`
- `Düz` yazı tipi yalnızca paragraf ve liste maddesine uygulanır: `conduit-web:public/styles.css:2596`
- Makale gövdesinde sözcükler her yerden bölünebilir; tabloya da uygulanırsa sütunlar harf harf daralır: `conduit-web:public/styles.css:2242`
- Yazdırmada yatay kaydırma yoktur, uzun satırlar sarılır: `conduit-web:public/styles.css:3075`, AC-article-print-007

### Değişecekler ve eklenecekler

- Tablo yazımı artık tablo olarak gösterilir. Bugün düz metin görünen eski makaleler de tablo olarak görünür; bu davranış değişir.
- Liste maddesi `Normal`de 16 px yerine 900 px ve üstünde 20 px, altında 18 px olur; öteki kademeler de buna göre büyür. Bu davranış değişir.
- Liste içindeki satır içi kod, paragraf içindeki satır içi kodla aynı boya gelir.
- Tablo için satır arası yatay çizgiler, kalın başlık satırı, yana kaydırma alanı, `Düz` yazı tipi ve yazdırma görünümü eklenir.

### Etkilenen mevcut acceptance example'ler

- AC-articles-049
- AC-reading-preferences-003

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `AC-articles-049`: bugün tablo yazımı düz metin olarak görünür → bu işten sonra tablo olarak görünür.
- `AC-reading-preferences-003`: bugün `Büyük` seçiliyken liste maddesi 18 px'tir → bu işten sonra paragrafla aynı, 22 px'tir.
