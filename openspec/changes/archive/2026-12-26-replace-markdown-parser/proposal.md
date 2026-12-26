# Uzun makale metni sayfayı kilitlemesin

## Neden

Web uygulamasındaki elle yazılmış Markdown çözümleyicisinin süresi metin uzunluğunun karesiyle artıyor. Herkes makale yazabildiği için bir kullanıcı, hazırladığı gövdeyle başkalarının tarayıcısını saniyelerce dondurabilir.

## Ne değişiyor

- Elle yazılmış çözümleyici (`src/Markdown.tsx` içindeki ayrıştırma kodu) kaldırılır, yerine `markdown-it` paketi kullanılır.
- Uzun ve kötü niyetle hazırlanmış gövdelerde de makale sayfası açılır ve tıklamaya cevap verir.
- Başlık, kalın, italik, üstü çizili, link, liste, alıntı ve kod blokları bugünkü gibi görünür; ham HTML ve güvenli olmayan adresler bugünkü gibi etkisiz kalır.

## Kullanıcı

Makale sayfasını açan herkes (oturumsuz ziyaretçi dahil) ve Markdown ile makale yazan kullanıcılar.

## Kapsam dışı

- Makale gövdesine API'de uzunluk sınırı koymak.
- Tablo, çıplak adresi link yapma gibi yeni Markdown özellikleri.
- Yorumların Markdown olarak gösterilmesi.
- Editor'e önizleme eklemek.

## Kısıtlar

Yok

## Başarı kriterleri

- `SC-1`: 400 KB'lık `**a ` ya da `[a](b` tekrarından oluşan gövdeli makalenin sayfası 5 saniye içinde açılır ve tıklamaya cevap verir.

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-web`: Markdown çözümleyicisinin değiştirilmesi.

`conduit-api` ve `conduit-hub` kodu değişmez.

### Mevcut durum

- Makale gövdesi `Markdown` bileşeniyle gösterilir. conduit-web:src/ArticlePage.tsx:139
- Kalın ve link kuralları eşleşme ararken metnin sonuna kadar tarayabilir ve her konumda yeniden denenir. conduit-web:src/Markdown.tsx:48
- İç içe yazım 12 seviyeyle sınırlıdır; daha derin alıntı satırları düz metin olarak görünür. conduit-web:src/Markdown.tsx:115
- Link ve resim adreslerinde yalnızca `http`, `https`, `mailto` ve göreli adresler kabul edilir. conduit-web:src/Markdown.tsx:8
- Güvenli olmayan adresli link yalnızca etiket metni, resim yalnızca alt metni olarak görünür. conduit-web:src/Markdown.tsx:29
- Gövdedeki ham HTML ve `&copy;` gibi HTML entity'leri yazıldığı gibi düz metin olarak görünür. conduit-web:src/Markdown.tsx:89
- `<a@b.com>` biçimindeki e-posta adresi link olmaz; açılı parantez içinde yalnızca `http`, `https` ve `mailto:` adresleri link olur. conduit-web:src/Markdown.tsx:46
- Web'in bağımlılıkları arasında Markdown kütüphanesi yoktur. conduit-web:package.json:13

### Değişecekler ve eklenecekler

- `conduit-web`'e `markdown-it` paketi ve tip tanımları için `@types/markdown-it` eklenir; `markdown-it` uzun ve kötü niyetli girdilere karşı sertleştirilmiş, bakımı süren yaygın bir kütüphanedir. Yukarıdaki üç metinde hızlı kaldığı bu aşamada çalıştırılarak doğrulanmadı. [tahmin]
- Listelenen öğelerin görünümü ve ham HTML ile güvenli olmayan adreslerin davranışı korunur.
- Kenar durumlarda görünüm değişir, çünkü kütüphane CommonMark kurallarını uygular: `&copy;` gibi entity'ler karakter olarak (`©`) görünür, `<a@b.com>` `mailto:` linki olur.
- 12 seviyeden derin alıntılar gerçek alıntı olarak görünür; kütüphanenin iç içe yazım sınırından (yaklaşık 100 seviye) derindeki metin ise gösterilmez. [tahmin]
- Seyrek kullanılan başka yazımlarda da CommonMark ile bugünkü çözümleyici arasında görünüm farkı olabilir. [tahmin]

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
