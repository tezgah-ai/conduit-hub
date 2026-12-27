# Takip edilen yazarın yeni yazısı için bildirim

## Neden

Kullanıcı, takip ettiği kişi yeni bir yazı yayımlayınca haberdar olmak istiyor. Bugün yazı kişisel akışta görünüyor, ama bildirim oluşmadığı için kullanıcının akışı kendisinin kontrol etmesi gerekiyor.

## Ne değişiyor

Bir makale ilk kez yayımlandığında yazarın o andaki her takipçisine uygulama içi bir bildirim oluşur. Bu, doğrudan yayımlamada, taslağı yayımlamada ve zamanlanmış yayında geçerlidir. Bildirim mevcut `Bildirimler` sayfasında ve navbar'daki okunmamış sayısında görünür ve makaleye götürür.

## Kullanıcı

Başka yazarları takip eden, giriş yapmış kullanıcı.

## Kapsam dışı

- E-posta, push ya da sayfa yenilemeden anlık bildirim.
- Bildirimleri kapatma ayarı ya da yazar bazında sessize alma.
- Bu işten önce yayımlanmış makaleler için sonradan bildirim oluşturmak.
- Yayımlanmış makalenin güncellenmesi için bildirim.
- Aynı yazarın bildirimlerini tek satırda birleştirmek.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: `article` türünde bildirim ve üç yayımlama yolu.
2. `conduit-web`: yeni bildirim türünün metni.

### Mevcut durum

- Bildirim yalnızca takip, favori, yorum, cevap ve etiketlemede oluşuyor. `conduit-api:src/conduit/services/notifications.py:19`
- Makale oluşturma bildirim üretmiyor; takipçinin `GET /api/notifications` cevabı yazar yayımlayınca değişmiyor. `conduit-api:src/conduit/services/articles.py:46`
- Taslak, güncelleme isteğiyle yayımlanıyor. `conduit-api:src/conduit/services/articles.py:202`
- Zamanlanmış yayında arka plan işi yok; yayın zamanı gelen taslak, makale okuyan sorgudan önce yayımlanıyor. Bildirim listesi bu yolu çağırmıyor. `conduit-api:src/conduit/repositories/articles.py:14`
- Takibi bırakma yalnızca `follow` türündeki bildirimi siliyor. `conduit-api:src/conduit/repositories/notifications.py:23`
- Engelleme iki yöndeki takipleri ve takip bildirimlerini kaldırıyor; zamanı gelen taslakları yayımlamıyor. `conduit-api:src/conduit/services/blocks.py:8`
- Veri dışa aktarma, zamanı gelen taslakları önce yayımlıyor. `conduit-api:src/conduit/services/exports.py:37`
- Veri dışa aktarma, bildirimleri türe bakmadan taşıyor. `conduit-api:src/conduit/repositories/exports.py:111`
- Web bildirim türü olarak `follow`, `comment`, `favorite`, `mention` ve `reply` tanıyor. `conduit-web:src/api.ts:677`

### Değişecekler ve eklenecekler

- Yeni bildirim türü: `article`. Takipçinin bildirim listesi ve okunmamış sayısı, takip ettiği yazar yayımladığında bugünkünden farklı olarak artacak.
- Bildirim listesi, okunmuş yapma, takip, takibi bırakma ve engelleme istekleri zamanı gelmiş makaleleri önce yayımlayacak.
- Veri dışa aktarmadaki `notifications` listesi `article` bildirimlerini de, zamanı gelmiş makalelerinkiler dahil, taşıyacak.
- Web bu tür için `<username>, <title> makalesini yayımladı` metnini gösterecek.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
