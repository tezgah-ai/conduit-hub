# Profil, okuma listesi ve bildirimler sayfalarını tasarıma göre yeniden düzenle

## Neden

Yeni tasarıma geçilirken profil, okuma listesi ve bildirimler sayfaları eski görünümde kalıyor. Profilde `Takip et` ile `Engelle` butonları birbirine yapışık duruyor.

## Ne değişiyor

- Profil başlığı, username'den hesaplanan renk ve kanal desenli bir band olur. Geniş ekranda desen sağda, telefonda üsttedir.
- Profil butonları hap biçimli, 44 px yüksekliğinde ve aralarında boşlukla durur.
- Profil sekmeleri alt çizgi yerine hap biçimli olur.
- Profil ve okuma listesi satırlarında başlık ve açıklama üste, yazar ve tarih alta geçer; liste en çok 800 px'tir.
- Bildirim satırında avatar, kalın username ve okunmamış noktası görünür; satırın tamamı tıklanır.

## Kullanıcı

Profil gezen ziyaretçi; okuma listesine ve bildirimlerine bakan giriş yapmış kullanıcı.

## Kapsam dışı

- Makale kartlarındaki kapaklar.
- Site genelindeki yazı tipleri, renk paleti, menü ve telefondaki alt çubuk.
- Ana sayfa, etiket, makale, editör ve ayarlar sayfaları.
- Kartlara `Sonra Oku` butonu, okuma süresi ya da okuma ilerlemesi eklemek.
- Buton, sekme ve bildirim cümlelerinin metinleri.
- `Engelle` butonunu bir menüye taşımak.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`. API değişmez.

### Mevcut durum

- `Takip et` ile `Engelle` arasında yalnızca bir boşluk karakteri vardır: `conduit-web:src/ProfilePage.tsx:96`
- İki buton da `.action-btn` ile sağa float edilir ve aralarında kenar boşluğu yoktur; yapışıklığın sebebi budur: `conduit-web:public/styles.css:1523`
- Profil başlığı ortalanmış, düz zeminli bir bölümdür; desen yoktur: `conduit-web:public/styles.css:1497`
- Profil sekmeleri alt çizgilidir: `conduit-web:public/styles.css:886`
- Kartta yazar ve tarih başlığın üstündedir: `conduit-web:src/HomePage.tsx:45`
- Okuma listesi ana sayfayla aynı kartı kullanır: `conduit-web:src/ReadingListPage.tsx:17`
- Bildirim öğesi yalnızca cümleden oluşan bir linktir; avatar ve okunmadı işareti yoktur: `conduit-web:src/NotificationsPage.tsx:23`
- API her bildirimde `actor.image` ve `read` alanlarını döndürür: `conduit-api:src/conduit/api/notifications.py:20`
- Sayfa açılınca bildirimler okunmuş yapılır: `conduit-web:src/useUnreadCount.ts:28`

### Değişecekler ve eklenecekler

- Profil bandı, buton ve sekme biçimleri, satır düzeni ve bildirim satırı eklenir (`member-pages`).
- Bildirimler sayfası, okunmuş yapma isteğini liste cevabından sonra gönderir; böylece okunmamış olanlar işaretlenebilir. Okunmuş yapma sonucu değişmez.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
