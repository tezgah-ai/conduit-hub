# Takipçilere duyuru

## Neden

Yazar, yazı yayımlamadan takipçilerine "bu hafta yazı yok" gibi kısa bir haber veremiyor.

## Ne değişiyor

- Kullanıcı kendi profilinden en çok 280 karakterlik bir duyuru yayımlar; 24 saatte en fazla bir tane.
- O andaki takipçilerine `announcement` türünde bildirim gider; bu tür ayarlardan kapatılabilir.
- Son duyuru profilde herkese görünür; yazarı silebilir.
- Yazarın engellediği kullanıcı, oturum açıkken duyuruyu ve bildirimlerini görmez.
- Duyurular veri dışa aktarmasına girer ve hesapla birlikte silinir.

## Kullanıcı

Takipçilerine kısa haber vermek isteyen yazar ve onu takip eden okur.

## Kapsam dışı

- Geçmiş duyuruların listesi; profilde yalnızca sonuncusu görünür.
- Duyuruyu düzenleme, yorumlama, beğenme ya da şikâyet etme.
- Duyuruda Markdown, link, görsel ya da `@` etiketi bildirimi.
- Küfür filtresi.
- E-posta bildirimi, RSS ve ana sayfa akışında duyuru.
- Seri takipçilerine duyuru.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: duyuru kaydı, endpoint'ler, bildirim türü, tercih ve dışa aktarma.
2. `conduit-web`: profil, bildirimler sayfası ve ayarlar (API'ye bağlı).

### Mevcut durum

- Bildirim tercihi altı türdür: `conduit-api:src/conduit/models/user.py:7`.
- `PUT /api/user` içindeki bilinmeyen tercih anahtarı (bugün `announcement` dahil) yok sayılır: `conduit-api:src/conduit/services/validation.py:272`.
- Dışa aktarma cevabında `highlights` dahil kullanıcı verileri vardır, duyuru alanı yoktur: `conduit-api:src/conduit/api/exports.py:146`.
- Bildirim cevabında `type`, `actor`, `article`, `createdAt`, `read` alanları vardır; ek alan yalnızca öneri cevaplarındadır: `conduit-api:src/conduit/api/notifications.py:18`.
- Bildirim listesi ve sayılar yalnızca silinmiş makaleninkileri gizler; engele göre süzmez: `conduit-api:src/conduit/repositories/notifications.py:86`.
- Profil adresleri username'i `:path` ile alır; bu yüzden yeni okuma adresi `/api/profiles` altında değildir: `conduit-api:src/conduit/api/profiles.py:35`.
- Hesap silinirken kullanıcının aldığı ve ürettiği bildirimler silinir: `conduit-api:src/conduit/repositories/users.py:112`.
- Makalesiz bildirimin linki web'de profile gider: `conduit-web:src/NotificationsPage.tsx:11`.
- Ayarlardaki bildirim kutuları altı türdür: `conduit-web:src/NotificationSettings.tsx:7`.
- Profil sayfasında duyuruya ait bir alan yoktur: `conduit-web:src/ProfilePage.tsx:83`.

### Değişecekler ve eklenecekler

- Yeni: `POST /api/announcements`, `DELETE /api/announcements/:id`, `GET /api/announcements/latest?author=`.
- Yeni: `announcement` bildirim türü ve bildirimde `announcement.body` alanı.
- Değişen: bildirim tercihleri altı türden yediye çıkar (User cevapları, ayarlar, dışa aktarma).
- Yeni: dışa aktarmada `announcements` alanı; `highlights` dahil mevcut alanlar değişmez.
- Değişen: `PUT /api/user` içindeki `announcement` tercih anahtarı artık yok sayılmaz; boolean değilse 422 döner.
- Yeni: profilde duyuru bölümü ve bildirimler sayfasında duyuru öğesi.

### Etkilenen mevcut acceptance example'ler

- AC-notification-preferences-001
- AC-notification-preferences-002
- AC-notification-preferences-003
- AC-notification-preferences-011
- AC-data-export-021

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `AC-notification-preferences-001`: bugün User cevabında altı tercih alanı var → bu işten sonra `announcement` ile yedi.
- `AC-notification-preferences-002`: bugün bir tür kapatılınca öteki beş alan `true` kalır → bu işten sonra altı alan.
- `AC-notification-preferences-003`: bugün reddedilen istekten sonra altı tür `true` kalır → bu işten sonra yedi tür.
- `AC-notification-preferences-011`: bugün ayarlarda altı onay kutusu var → bu işten sonra `Takip ettiklerimden duyuru` ile yedi.
- `AC-data-export-021`: bugün dışa aktarmada altı tercih alanı var → bu işten sonra yedi.
