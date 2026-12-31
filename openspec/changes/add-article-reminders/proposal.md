# Bu yazıyı bana hatırlat

## Neden

Kullanıcı bir yazıyı o an okuyamadığında, seçtiği günde kendisine hatırlatılmasını istiyor. Bugünkü `Sonra Oku` yazıyı yalnızca bir listeye koyuyor; haber vermiyor.

## Ne değişiyor

- Yayımlanmış yazının `İşlemler` çubuğuna `Hatırlat` düğmesi gelir: `Yarın`, `Haftaya` ya da seçilen bir gün.
- Zamanı gelince kullanıcıya `Hatırlatma: <başlık>` bildirimi düşer.
- `/reminders` sayfası bekleyen hatırlatmaları listeler ve sildirir.
- Bir yazıya tek hatırlatma olur; yenisi eskisinin yerine geçer.
- Silinen yazının hatırlatması bildirilmez.
- Bekleyen hatırlatmalar veri dışa aktarmasına girer.

## Kullanıcı

Giriş yapmış okuyucu.

## Kapsam dışı

- E-posta ya da tarayıcı (push) bildirimi.
- Saat seçimi ve tekrarlayan hatırlatma.
- Hatırlatmaya not ekleme.
- `/reminders` sayfasında tarih değiştirme (yazı sayfasından yenisi kurulur).
- Oturumsuz ziyaretçiye `Hatırlat` düğmesi.
- Bildirim ayarlarına hatırlatma için aç/kapa seçeneği.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: hatırlatma kaydı, endpoint'ler, bildirim teslimi, dışa aktarma.
2. `conduit-web`: düğme ve panel, `/reminders` sayfası, bildirim metni.

### Mevcut durum

- Arka plan işi yoktur; zamanı gelen yazılar okuma istekleri sırasında yayımlanır: `conduit-api:src/conduit/repositories/articles.py:39`.
- Bildirim listesi ve okunmuş yapma bu adımı önce çağırır: `conduit-api:src/conduit/services/notifications.py:186`.
- Veri dışa aktarma da aynı adımı çağırır: `conduit-api:src/conduit/services/exports.py:85`.
- Silinen yazının bildirimleri saklanır ama gösterilmez: `conduit-api:src/conduit/repositories/notifications.py:177`.
- Hesap silme ilişkili kayıtları tek tek siler: `conduit-api:src/conduit/repositories/users.py:109`.
- Makale sayfasının işlemleri `İşlemler` çubuğundadır: `conduit-web:src/ArticlePage.tsx:348`.
- Kişisel sayfaların linkleri Okuma Listesi sayfasındadır: `conduit-web:src/ReadingListPage.tsx:22`.
- Bildirim cümlesi ve linki türe göre seçilir: `conduit-web:src/NotificationsPage.tsx:10`.

### Değişecekler ve eklenecekler

- Yeni adresler: `GET`, `PUT`, `DELETE /api/articles/<slug>/reminder` ve `GET /api/user/reminders`.
- Yeni bildirim türü `reminder`.
- `GET /api/user/export` cevabına `reminders` alanı eklenir.
- Yeni tablo (migration), yeni web sayfası `/reminders`, yeni düğme ve panel.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
