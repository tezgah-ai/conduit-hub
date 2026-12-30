# Hassas yazıya içerik uyarısı

## Neden

Yazar bazen ağır konularda yazıyor ve okuyanın yazıyı hazırlıksız açmasını istemiyor. Bugün yazıya uyarı eklenemiyor.

## Ne değişiyor

- Yazar, editörde yazısına en çok 200 karakterlik bir içerik uyarısı ekleyebilir, değiştirebilir ve kaldırabilir.
- Uyarılı yazının kartında ve `Sıradaki yazı` alanında uyarı görünür.
- Yazıyı açan önce uyarı ekranını görür; `Yine de oku` deyince yazı açılır. Aynı tarayıcıda aynı yazı için bir daha sorulmaz.
- Yazarın kendisine sorulmaz.
- Taslak paylaşım linkinde de aynı uyarı ekranı çıkar.
- RSS ve JSON Feed öğesinin açıklaması uyarıyla başlar.
- Uyarı, veri dışa aktarmaya girer.
- Uyarılı yazı `Yine de oku` denmeden okuma geçmişine yazılmaz; `Okuma Geçmişi` sayfasında uyarısı belli olur.

## Kullanıcı

Ağır konularda yazan yazar ve yazıyı okuyan ziyaretçi ya da üye.

## Kapsam dışı

- Uyarılı yazıların listelerde gizlenmesi, süzülmesi ya da okuyucunun uyarıları topluca kapatması.
- Kartta açıklamanın ve kapağın gizlenmesi ya da bulanıklaştırılması.
- Bildirimler, Notlarım, saklanan cümleler, istatistikler, seri içindekiler ve silinen yazılar listelerinde uyarı etiketi.
- Sabit uyarı kategorileri.
- "Bir daha sorma" bilgisinin hesapta saklanması ve cihazlar arasında taşınması.
- API'de erişim kısıtı: gövde API cevabında bugünkü gibi döner.
- Uyarının eski sürümlere kaydedilmesi.
- Editör önizlemesinde uyarı ekranı.
- Uyarı eklenmeden önce okuma geçmişine yazılmış kayıtların silinmesi.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

- `conduit-api`: uyarı alanı, doğrulama, cevaplar (okuma geçmişi dahil), feed'ler ve dışa aktarma. Önce merge edilir.
- `conduit-web`: editör alanı, kart ve geçmiş etiketi, uyarı ekranı.

### Mevcut durum

- Makalede uyarı alanı yok: `conduit-api:src/conduit/models/article.py:39`.
- Liste ve tek makale cevabı aynı özet fonksiyonundan üretilir: `conduit-api:src/conduit/api/articles.py:32`.
- Paylaşılan taslak cevabı alanlarını ayrıca sayar: `conduit-api:src/conduit/api/share_links.py:66`.
- RSS öğesinin açıklaması yazının HTML escape edilmiş açıklamasıdır: `conduit-api:src/conduit/api/rss.py:96`.
- JSON Feed `content_text` yazının açıklamasıdır: `conduit-api:src/conduit/api/rss.py:110`.
- Sürüm yalnızca başlık, açıklama, gövde ve etiket değişince saklanır: `conduit-api:src/conduit/services/articles.py:26`.
- Bütün makale kartları tek bileşendir: `conduit-web:src/HomePage.tsx:60`.
- Yazı sayfası makaleyi alır almaz gövdeyi gösterir ve okumayı bildirir: `conduit-web:src/ArticlePage.tsx:104`.
- Paylaşılan taslak sayfası gövdeyi doğrudan gösterir: `conduit-web:src/DraftPage.tsx:75`.
- Okuma geçmişi, okuma bildirimi gelince yazılır: AC-reading-history-001.
- Geçmiş cevabındaki `article` yalnızca `slug`, `title` ve `author` taşır: `conduit-api:src/conduit/api/reading_history.py:28`.
- `/history` satırı başlık, yazar adı ve okunma tarihi gösterir: `conduit-web:src/HistoryPage.tsx:142`.

### Değişecekler ve eklenecekler

- Makaleye `contentWarning` alanı eklenir; var olan yazılarda `null` olur.
- Uyarısız yazının sayfası, kartı ve feed öğesi bugünkü gibi kalır.
- Uyarılı yazıda `Yine de oku` denmeden okuma sayılmaz, okuma geçmişine ve okuma ilerlemesine yazılmaz.
- Okuma geçmişi cevabına `article.contentWarning`, `/history` satırına uyarı etiketi eklenir.
- RSS ve JSON Feed gereksinimlerinin cümlesi uyarılı yazıyı kapsayacak biçimde güncellenir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- RSS öğesinin içeriği: bugün `description` her yazıda yalnızca açıklamadır → bu işten sonra uyarılı yazıda uyarıyla başlar; uyarısız yazıda aynı kalır.
- JSON Feed öğesinin içeriği: bugün `content_text` her yazıda yalnızca açıklamadır → bu işten sonra uyarılı yazıda uyarıyla başlar; uyarısız yazıda aynı kalır.
