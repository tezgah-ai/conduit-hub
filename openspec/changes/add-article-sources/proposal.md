# Yazıya kaynak ekleme

## Neden

Yazar, yazarken yararlandığı yerleri okuyucuya göstermek istiyor. Bugün bunun için ayrı bir alan yok; adresleri gövdeye elle yazması gerekiyor.

## Ne değişiyor

- Yazar bir yazıya en çok on kaynak ekler; her kaynağın adı ve adresi vardır.
- Kaynaklar yazının altında `Kaynaklar` başlıklı numaralı liste olarak görünür.
- Yazar editörde sırayı değiştirir ve kaynak siler.
- Kaynak yoksa hiçbir şey görünmez.
- Kaynaklar editör kopyasında, önizlemede, paylaşılan taslakta ve veri indirmede de yer alır.

## Kullanıcı

Kaynak ekleyen yazar ve yazıyı okuyan herkes (oturumsuz ziyaretçi dahil).

## Kapsam dışı

- Yazdırma ve PDF çıktısında kaynak listesi.
- Gövde içinde kaynağa numarayla atıf (dipnot).
- Adresten adı otomatik doldurma ya da adresin açılıp açılmadığını denetleme.
- Kaynakların eski sürümlerde saklanması.
- Aramada, RSS akışında ve makale listelerinde kaynaklar.
- Sürükleyip bırakarak sıralama.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: alanın saklanması, doğrulanması ve cevaplarda verilmesi.
2. `conduit-web`: editör, makale sayfası, önizleme ve paylaşılan taslak sayfası.

### Mevcut durum

- Makale oluşturma ve güncelleme yalnızca bilinen alanları okur; `sources` gönderilirse yok sayılır ve istek başarılı olur: `conduit-api:src/conduit/services/validation.py:242`
- Tek makale cevabı özet alanları ve `body` taşır, kaynak alanı yoktur: `conduit-api:src/conduit/api/articles.py:60`
- Eski sürüm yalnızca başlık, açıklama, gövde ve etiketler için oluşur: `conduit-api:src/conduit/services/articles.py:26`
- Paylaşılan taslak cevabı alanlarını tek tek sayar: `conduit-api:src/conduit/api/share_links.py:67`
- Veri indirmede makale alanları tek tek sayılır: `conduit-api:src/conduit/api/exports.py:43`
- Makale sayfasında gövdenin altında adres satırı, anket ve etiketler gelir: `conduit-web:src/ArticlePage.tsx:375`
- Yazdırma görünümü `.article-main` içinde yalnızca gövdeyi ve adresi gösterir: `conduit-web:public/styles.css:3717`
- Editörün tarayıcı kopyası sabit bir alan listesi saklar: `conduit-web:src/editorDrafts.ts:4`
- Alan adı tanınmayan API hatası genel mesaja çevrilir: `conduit-web:src/api.ts:194`

### Değişecekler ve eklenecekler

- Makaleye sıralı `sources` alanı ve migration eklenir; var olan makaleler boş liste alır.
- `POST` ve `PUT` artık `sources` alanını okur: bugün yok sayılan bu alan saklanır, geçersiz değeri 422 alır.
- Tek makale, paylaşılan taslak ve veri indirme cevaplarına `sources` eklenir.
- Editöre kaynak satırları, makale sayfasına, önizlemeye ve paylaşılan taslağa kaynak listesi eklenir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
