# Kendi verilerini indirme

## Neden

Kullanıcı, sitede kendisiyle ilgili tutulan her şeyin bir kopyasını almak istiyor. Bugün bilgiler ayrı sayfalara dağılmış durumda, bazıları (okuma kayıtları, takipçi listesi) hiçbir yerde topluca görünmüyor ve indirme yolu yok.

## Ne değişiyor

- Ayarlar sayfasına `Verilerimi İndir` butonu gelir; basınca `conduit-verilerim.json` dosyası iner.
- Dosyada hesap bilgileri, taslaklar dahil makaleler, gizlenenler dahil yorumlar, favoriler, takip edilenler, takipçiler, engellenen kullanıcılar, bildirimler, okuma listesi, oturumluyken okunan makaleler ve sabitlenen makale bulunur.
- Cevap olarak yazılmış yorumlarda üst yorumun `id` değeri `parentId` alanında yer alır.
- Başkalarına ait bilgi olarak yalnızca kullanıcı adları ile makale başlığı ve `slug`'ı yer alır.

## Kullanıcı

Kendi verisinin kopyasını isteyen, giriş yapmış kullanıcı.

## Kapsam dışı

- Başkalarının kullanıcının makalelerine yazdığı yorumlar ve başkalarının makale metinleri.
- Kullanıcıyı kimin engellediği; engel karşı tarafa görünmez.
- Şifre özeti, token'lar, şifre yenileme kayıtları ve makalelerin eski `slug`'ları gibi teknik kayıtlar.
- Oturumsuzken yapılan okumalar; bunlar hesaba bağlı değildir.
- Profil resminin kendisi (yalnızca adresi yer alır).
- Tarayıcıda saklanan ayarlar (tema, okuyucu kimliği).
- JSON dışında biçim (CSV, PDF, zip), e-postayla gönderme, arka planda hazırlama.
- Dosyayı siteye geri yükleme.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: `GET /api/user/export` endpoint'i.
2. `conduit-web`: ayarlar sayfasındaki buton; yeni API'ye bağlıdır.

### Mevcut durum

- Kullanıcıya ait endpoint'ler okuma, güncelleme ve silmedir; dışa aktarma yoktur: `conduit-api:src/conduit/api/users.py:42`
- Kullanıcı kaydında `username`, `email`, `password_hash`, `bio` ve `image` tutulur: `conduit-api:src/conduit/models/user.py:11`
- Oturumlu okuyucunun okuduğu makaleler kullanıcı kimliğiyle saklanır: `conduit-api:src/conduit/models/read.py:21`
- Okuma listesi kişiye özeldir ve en son kaydedilen başta, sayfalı listelenir: `conduit-api:src/conduit/repositories/articles.py:111`
- Bildirim listesi sayfalıdır ve her kayıtta tür, eylemi yapan, makale, zaman ve okunma bilgisi vardır: `conduit-api:src/conduit/api/notifications.py:14`
- Yayın zamanı gelen taslaklar arka plan işiyle değil, makale okuyan sorgudan önce yayımlanır: `conduit-api:src/conduit/repositories/articles.py:13`
- Yayımlanmış makale taslağa çevrilemez: AC-drafts-031
- Engellemeler engelleyen ve engellenen kullanıcı kimliğiyle saklanır: `conduit-api:src/conduit/models/block.py:13`
- Engel, engellenen kullanıcıya görünmez: AC-blocking-005
- Yorumlara cevap yazılabilir ve yorum cevaplarında `parentId` alanı döner: `conduit-api:src/conduit/api/comments.py:23`
- Ayarlar sayfasında kaydetme, çıkış ve hesap silme vardır; indirme yoktur: `conduit-web:src/SettingsPage.tsx:141`

### Değişecekler ve eklenecekler

- Yeni endpoint: `GET /api/user/export`; yalnızca token sahibinin verisini döndürür.
- Ayarlar sayfasına `Verilerimi İndir` butonu ve dosya indirme eklenir.
- Mevcut endpoint'lerin cevapları ve veritabanı şeması değişmez.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
