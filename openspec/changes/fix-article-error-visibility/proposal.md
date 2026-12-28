# Makale sayfasında favori hatası ve yükleme hatası görünsün

## Neden

Uzun bir makalenin aşağısında favori ya da okuma listesi butonu hata verince mesaj metnin en başına yazılıyor ve okuyucu görmüyor. Makale gösterilemediğinde yazdırılan sayfanın boş çıkmaması da isteniyor.

## Ne değişiyor

- `İşlemler` çubuğundaki favori ya da okuma listesi butonu hata verince hata listesi görünüm alanına getirilir.
- Makale yüklenemediğinde ekrandaki `İstek tamamlanamadı` mesajı kâğıda da basılır.
- Olmayan makalenin çıktısında ekrandaki `Sayfa bulunamadı` mesajının görünmesi spec'e yazılır. Koda göre bu bugün de böyledir.

## Kullanıcı

Makale okuyan, favorileyen, okuma listesine ekleyen ve yazdıran kişi.

## Kapsam dışı

- Makale sayfasındaki `Takip et` butonunun, seri takibinin ve taslak paylaşım linkinin hatalarını görünüm alanına getirmek.
- Ana sayfa, etiket ve profil listelerindeki favori butonunun hata gösterimi.
- Olmayan makalenin ekrandaki `Sayfa bulunamadı` metnini değiştirmek.
- Paylaşılan taslak, sürüm geçmişi ve editor sayfalarının çıktısı.
- Hata mesajlarının metni ve API.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

- `conduit-web`

### Mevcut durum

Aşağıdakiler kod okunarak çıkarıldı, çalıştırılmadı.

- Favori ve okuma listesi butonlarının hatası yalnızca listeye yazılır, sayfa kaydırılmaz: `conduit-web:src/ArticlePage.tsx:297`, `conduit-web:src/ArticlePage.tsx:304`
- Hata listesi makale metninin üstündedir: `conduit-web:src/ArticlePage.tsx:334`
- Yazar menüsü işlemleri başarısız olunca liste bugün görünüm alanına getirilir: `conduit-web:src/ArticlePage.tsx:172`
- Olmayan `slug` için `Makale bulunamadı` değil, `Sayfa bulunamadı` ekranı açılır: `conduit-web:src/ArticlePage.tsx:136`, `conduit-web:src/NotFound.tsx:7`, AC-not-found-005
- Yazdırma kuralları yalnızca `.article-page` bulunan sayfaya uygulanır; bulunamadı ekranı bu sınıfı taşımadığı için mesajı basılır: `conduit-web:public/styles.css:3292`
- `Makale bulunamadı` metnini makale için editor sayfası gösterir: `conduit-web:src/EditorPage.tsx:59`
- Yükleme hatasında mesaj `.article-page > .container` içindedir: `conduit-web:src/ArticlePage.tsx:137`
- Yazdırmada `.article-page` öğesinin bant ve yerleşim dışındaki çocukları gizlendiği için bu mesaj basılmaz ve sayfa boş çıkar: `conduit-web:public/styles.css:3294`

### Değişecekler ve eklenecekler

- Favori ve okuma listesi hataları, menü işlemlerindeki gibi listeyi görünüm alanına getirir. Başarılı işlem sayfayı kaydırmaz.
- Yazdırma kuralı yükleme hatası mesajını gizlemeyecek. Bugün boş çıkan sayfada `İstek tamamlanamadı` görünecek.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `Çıktıda yalnızca yazı vardır`: bugün makale yüklenemediğinde çıktı boş → bu işten sonra ekrandaki hata mesajı basılır.

## Kapsanan bulgular

- `#310/6`: favori ve okuma listesi butonunun hatası aşağıdayken görünmüyor.
- `#331/4`: yükleme hatasında sayfa boş basılıyor. Bulgudaki `Makale bulunamadı` durumu, ayrı bulunamadı ekranı geldiği için artık boş basılmıyor.
