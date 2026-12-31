# Yazıdaki kod bloğuna Kopyala düğmesi

## Neden

Yazılardaki kodu elle seçen okuyucu satır kaçırabiliyor. Kodun tamamını tek basışla almak istiyor.

## Ne değişiyor

Makale sayfasında her kod bloğunun sağ üst köşesine `Kopyala` düğmesi gelir. Basılınca o bloğun kodunun tamamı panoya yazılır ve düğme kısa süre `Kopyalandı` der. Satır içi kodda düğme çıkmaz.

## Kullanıcı

Makaleyi okuyan herkes (oturumlu ya da oturumsuz) ve kendi taslağına `/article/<slug>` sayfasında bakan yazar.

## Kapsam dışı

- Yorumlar, editör önizlemesi, paylaşım linkiyle açılan taslak sayfası ve eski sürüm sayfası.
- Satır içi kod için kopyalama.
- Kod renklendirme, satır numarası, dil etiketi ya da satır satır kopyalama.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`. API değişmez.

### Mevcut durum

- Makale gövdesi `markdown-it` ile HTML'e çevrilir; kod bloğu için ek bir öğe ya da düğme üretilmez: `conduit-web:src/Markdown.tsx:16`
- Makale sayfası gövdeyi `.article-content` içinde gösterir; yayımlanmış yazı ve yazarın taslağı aynı yolu kullanır: `conduit-web:src/ArticlePage.tsx:437`
- Kod bloğunun uzun satırı `pre` içinde yana kayar: `conduit-web:public/styles.css:2810`, `AC-articles-077`
- Saklanan cümleler gövdenin bütün metin düğümlerinden kurulur; gövdeye eklenen her yazı bu metne karışır: `conduit-web:src/highlightText.ts:44`
- Panoya yazma bugün link kopyalamada `navigator.clipboard.writeText` ile yapılır ve bildirim 2 saniye kalır: `conduit-web:src/CopyLinkButton.tsx:24`
- Yazdırmada kod bloğu satır kırarak gösterilir: `conduit-web:public/styles.css:4207`

### Değişecekler ve eklenecekler

- Makale sayfasındaki kod bloklarına `Kopyala` düğmesi, `Kopyalandı` geri bildirimi ve panoya yazılamadığında elle kopyalama yolu eklenir.
- Düğme ve geri bildirim yazıları saklanan cümlelere karışmaz ve yazdırmada görünmez.
- Düğme koda yer açtığı için kod kutusu biraz yükselir; zemin ve kaydırma davranışı aynı kalır.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
