# Profil fotoğrafı yoksa baş harf

## Neden

Fotoğrafı olmayan kullanıcılar boş bir resimle görünüyor. Kullanıcının baş harfi görünürse kimin kim olduğu daha kolay ayırt edilir ve sayfalar daha iyi görünür.

## Ne değişiyor

Profil fotoğrafı olmayan kullanıcının avatarında, varsayılan resim yerine username'inin büyük harfe çevrilmiş ilk karakteri görünür. Bu, sitede avatar gösterilen her yerde geçerlidir: makale kartı, makale sayfası, yorumlar, yorum formu, profil sayfası ve navbar. Fotoğrafı olanlarda bir şey değişmez.

## Kullanıcı

Siteyi gezen ziyaretçiler ve fotoğraf eklememiş kayıtlı kullanıcılar.

## Kapsam dışı

- Fotoğraf yükleme özelliği.
- Adresi girilmiş ama açılmayan (bozuk link) fotoğraf için baş harf gösterme.
- Kullanıcıya göre farklı arka plan rengi ya da iki harfli (ad ve soyad) avatar.
- API cevaplarını değiştirme: fotoğrafı olmayan kullanıcının `image` değeri `null` kalır.
- `docs/product/SELECTORS.md` belgesindeki "Default Avatar" bölümünün güncellenmesi.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`. API değişmez.

### Mevcut durum

- Makale kartı, fotoğraf yoksa `/default-avatar.svg` gösterir: `conduit-web:src/HomePage.tsx:46`
- Makale sayfasındaki yazar avatarı aynı resmi gösterir: `conduit-web:src/ArticlePage.tsx:118`
- Yorum formu ve yorumlar aynı resmi gösterir: `conduit-web:src/Comments.tsx:27`
- Navbar aynı resmi gösterir: `conduit-web:src/Navbar.tsx:62`
- Profil sayfası aynı resmi gösterir: `conduit-web:src/ProfilePage.tsx:67`
- Varsayılan resim, harf taşımayan gri zeminli bir yüz çizimidir: `conduit-web:public/default-avatar.svg:2`
- API yazarın `image` değerini olduğu gibi döner: `conduit-api:src/conduit/api/formats.py:15`
- Ürün belgesi, fotoğraf yoksa `src` değerinin `default-avatar.svg` içermesini ister: `conduit-hub:docs/product/SELECTORS.md:203`

### Değişecekler ve eklenecekler

- Fotoğrafı olmayan kullanıcının avatar `src` değeri `default-avatar.svg` yerine, baş harfi taşıyan bir SVG data URL olur. Bu mevcut davranışı değiştirir.
- Avatarlar `img` öğesi olarak kalır; mevcut selector'lar, boyutlar ve yuvarlak görünüm değişmez.
- Gri zemin korunur, yüz çiziminin yerine beyaz harf gelir.

### Etkilenen mevcut acceptance example'ler

- AC-article-list-019
- AC-comments-019
- AC-profiles-020
- AC-settings-019

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `AC-article-list-019`: bugün fotoğrafsız yazarın makale kartında varsayılan resim görünür → bu işten sonra yazarın baş harfi görünür.
- `AC-comments-019`: bugün fotoğrafsız yorum sahibinde varsayılan resim görünür → bu işten sonra baş harfi görünür.
- `AC-profiles-020`: bugün fotoğrafsız yazarın profilinde varsayılan resim görünür → bu işten sonra baş harfi görünür.
- `AC-settings-019`: bugün fotoğrafını silen kullanıcının navbar'ında varsayılan resim görünür → bu işten sonra baş harfi görünür.
