# Yazının bir bölümünün linkini paylaşma

## Neden

Uzun bir yazının ortasındaki bölümü başkasına göstermek isteyen kişi bugün yalnızca yazının tamamının adresini gönderebiliyor; alan kişi bölümü kendisi arıyor.

## Ne değişiyor

- Yayımlanmış makalede her ara başlığın (`##`) yanında link simgeli bir düğme görünür; basınca o bölümün adresi panoya kopyalanır.
- Adres `/article/<slug>#<bölüm adı>` biçimindedir; bölüm adı başlığın metninden türetilir.
- Bu adresi açan kişi doğrudan o başlığa gider.

## Kullanıcı

Makaleyi okuyan herkes (oturumlu ya da oturumsuz) ve linki alan kişi.

## Kapsam dışı

- `#` ve `###`–`######` başlıkları için link.
- Taslak sayfası, paylaşılan taslak, editör önizlemesi ve sürüm geçmişinde link.
- Paragraf ya da seçilen cümle için link.
- Başlık metni değişince eski bölüm linkinin çalışmaya devam etmesi.
- `İçindekiler` bağlantılarının davranışı ve `Linki Kopyala` butonunun kopyaladığı adres.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`. API değişmez.

### Mevcut durum

- Ara başlıklarda link düğmesi ve `id` yoktur; gövde markdown-it ile HTML'e çevrilir (`conduit-web:src/Markdown.tsx:163`).
- `İçindekiler` yalnızca `h2` başlıklarını listeler ve başlığa sırasıyla gider, adresi değiştirmez (`conduit-web:src/TableOfContents.tsx:33`).
- `İçindekiler` bağlantılarının `href` değeri `#bolum-<sıra>` biçimindedir, ama sayfada bu adı taşıyan öğe yoktur (`conduit-web:src/TableOfContents.tsx:52`).
- `/article/<slug>#kurulum` bugün makaleyi en üstten açar; makale sayfasında adresin `#` parçasını okuyan kod yoktur (`conduit-web:src/ArticlePage.tsx:53`).
- Eski `slug` ile açılan adres güncel adrese yönlenirken `#` parçası düşer (`conduit-web:src/ArticlePage.tsx:157`).
- `Linki Kopyala` sorgu ve `#` parçası olmayan adresi kopyalar (`AC-article-link-copy-003`).
- `h2` başlığının üstünde 24 px kaydırma boşluğu tanımlıdır (`conduit-web:public/styles.css:3127`).

### Değişecekler ve eklenecekler

- Yeni: ara başlıkta bölüm linki düğmesi ve bölüm adresi.
- Değişir: eşleşen `#` parçasıyla açılan makale artık en üstte kalmaz, o başlığa gider.
- Değişir: eski `slug` yönlendirmesi `#` parçasını korur.
- Değişir: "Kaldığı yerden devam butonu" gereksiniminin cümlesi, kendiliğinden kaydırma yasağını kalınan yerle sınırlar.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- Kaldığı yerden devam butonu: bugün gereksinim sayfanın hiç kendiliğinden kaydırılmamasını söylüyor → bu işten sonra yalnızca kalınan yere kendiliğinden kaydırılmaz; bölüm adresi başlığa kaydırır. Senaryolar değişmez.
