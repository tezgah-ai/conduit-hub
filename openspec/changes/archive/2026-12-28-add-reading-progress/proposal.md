# Kaldığım yerden devam etme ve okuma ilerlemesi

## Neden

Telefonda yarım bırakılan yazıya bilgisayarda kaldığı yerden devam edilemiyor. Okuma listesinde de bir yazının ne kadarının okunduğu görünmüyor.

## Ne değişiyor

- Oturumlu kullanıcının her makalede ulaştığı en ileri yer, hesabına yüzde olarak kaydedilir.
- Makale yeniden açıldığında (aynı ya da başka cihazda) sayfa kendiliğinden kaymaz; üstte sitenin ortak buton biçiminde `Kaldığın yerden devam et` butonu çıkar, basılınca o yere gider.
- Kullanıcı baştan okumaya başlarsa buton kaybolur.
- 1100 px'ten dar ekranda ilerleme ve butonun gittiği yer, ekranın alt kenarına göre değil sabit `İşlemler` çubuğunun üst kenarına göre hesaplanır.
- Okuma listesindeki kartlarda, yazar satırından sonra `%40 okundu` ya da `Okundu` görünür.
- Bu kayıt veri dışa aktarmaya girer; makale ya da hesap silinince silinir.

## Kullanıcı

Giriş yapmış okuyucu.

## Kapsam dışı

- Oturumsuz ziyaretçi için ilerleme saklamak.
- Ana sayfa, etiket ve profil listelerindeki kartlarda ilerleme göstermek.
- İlerlemeyi sıfırlamak ya da elle "okundu" işaretlemek.
- Açık duran iki cihaz arasında anlık eşitleme.
- Yorumlarda kalınan yeri hatırlamak.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: ilerlemeyi saklar, Article cevaplarında ve dışa aktarmada döndürür.
2. `conduit-web`: ilerlemeyi ölçüp bildirir, devam butonunu ve okuma listesindeki ilerlemeyi gösterir.

### Mevcut durum

- Article cevabında ilerleme alanı yok; kullanıcıya özel alanlar `favorited` ve `readLater`: `conduit-api:src/conduit/api/articles.py:16`
- Okuma yalnızca "okudu" olarak sayılır, ne kadarının okunduğu tutulmaz: `conduit-api:src/conduit/api/articles.py:164`
- Makale sayfası açılınca kaydırma konumu geri getirilmez: `conduit-web:src/ArticlePage.tsx:99`
- Makale gövdesi `.article-content` içindedir; etiketler ve yorumlar ondan sonra gelir: `conduit-web:src/ArticlePage.tsx:310`
- 1100 px altında `İşlemler` çubuğu ekranın alt kenarına sabittir ve alt kısmı örter: `conduit-web:public/styles.css:2383`, AC-article-layout-004
- Okuma listesi ana sayfayla aynı kartı kullanır, kartta ilerleme yok: `conduit-web:src/ReadingListPage.tsx:17`, `conduit-web:src/HomePage.tsx:39`
- Dışa aktarma kullanıcının okuduğu ve kaydettiği makaleleri içerir: `conduit-api:src/conduit/services/exports.py:34`
- Her işlem butonu (`.btn`) hap biçiminde, en az 44 px ve 700 kalınlıktadır: `openspec/specs/button-style/spec.md`
- Okuma listesi satırında yazar ve tarih, başlık ve açıklamadan sonra durur: `openspec/specs/member-pages/spec.md`, `conduit-web:src/HomePage.tsx:93`

### Değişecekler ve eklenecekler

- Yeni endpoint: `PUT /api/articles/:slug/progress`.
- Article döndüren bütün cevaplara `readingProgress` alanı eklenir.
- Dışa aktarma cevabına `readingProgress` listesi eklenir.
- Yeni tablo ve migration.
- Makale sayfasında ilerleme bildirme ve `Kaldığın yerden devam et` butonu; okuma listesi kartlarında ilerleme metni.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
