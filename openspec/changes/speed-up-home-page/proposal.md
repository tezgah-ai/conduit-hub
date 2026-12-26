# Ana sayfanın makale listesini ve etiketlerini hızlandırma

## Neden

Site bazen çok yavaş geliyor; yavaşlık en çok ana sayfada görülüyor. Ne zaman olduğu bilinmiyor.

## Ne değişiyor

- Ana sayfanın `Global Feed` makale listesi ve etiket istekleri, 1.000 yayımlanmış makale varken 500 ms'nin altında cevap verir.
- Liste sorgusu hızlandırılır: sıralama için index eklenir ve listede dönmeyen makale gövdesi veritabanından okunmaz.
- Cevapların içeriği, sırası ve ana sayfanın görünümü değişmez.

## Kullanıcı

Ana sayfayı açan ziyaretçiler ve oturum açmış okuyucular.

## Kapsam dışı

- Barındırma tarafı: uzun süre kimse girmeyince ilk açılışın yavaşlığı, sunucu ve veritabanı kaynakları.
- Yoğun saatlerdeki eşzamanlı yük.
- `Your Feed`, etiket sayfası, makale sayfası, profil, giriş ve kaydetme için süre hedefi.
- Web uygulamasının indirme boyutu, görseller ve sayfanın çizilme süresi.
- Önbellek (cache) eklenmesi ve etiket listesinin kısaltılması.

## Kısıtlar

Yok

## Başarı kriterleri

- `SC-home-001`: 1.000 yayımlanmış makale varken ana sayfanın makale listesi ve etiket istekleri 500 ms'nin altında cevap verir.

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: liste sorgusu ve yeni migration.

### Mevcut durum

- Ana sayfa `Global Feed` için sayfa başına 20 makale ister: `conduit-web:src/HomePage.tsx:136`
- Etiketler listeden ayrı bir istekle alınır; iki istek birbirini beklemez: `conduit-web:src/HomePage.tsx:190`
- Her liste isteğinde süzgece uyan makaleler ayrıca sayılır: `conduit-api:src/conduit/repositories/articles.py:67`
- Liste sorgusu makalenin bütün kolonlarını, gövde dahil, okur: `conduit-api:src/conduit/repositories/articles.py:69`
- Liste cevabı gövdeyi döndürmez: `conduit-api:src/conduit/api/articles.py:18`
- Liste `createdAt` ve `id` değerine göre sıralanır: `conduit-api:src/conduit/repositories/articles.py:73`
- Makale tablosunda bu sıralama için index yoktur: `conduit-api:src/conduit/models/article.py:18`
- Etiket isteği bütün yayımlanmış makalelerin etiketlerini her seferinde yeniden sayar: `conduit-api:src/conduit/repositories/articles.py:84`
- Bugünkü cevap süreleri ölçülmedi; hedefin şu an aşılıp aşılmadığı bilinmiyor [tahmin]

### Değişecekler ve eklenecekler

- Makale tablosuna liste sıralamasını karşılayan bir index eklenir (migration).
- Liste sorgusu gövdeyi okumaz.
- Ölçümde hedefi aşan sorgu kalırsa cevabı değiştirmeden iyileştirilir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
