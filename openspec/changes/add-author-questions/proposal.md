# Yazara soru sorma

## Neden

Okur bazen yazara bir şey sormak istiyor, ama yorum bunun yeri değil.

## Ne değişiyor

- Başkasının profilinde `Soru sor` ile kısa bir soru gönderilir. Soru cevaplanana kadar yalnızca yazara görünür.
- Yazar cevaplarsa soru ve cevap profilinde herkese görünür, soran bildirim alır. Yazar yeni soruyu da bildirimle öğrenir.
- Yazar soruyu cevaplamadan ya da cevapladıktan sonra silebilir.
- Yazar ayarlardan soru almayı kapatabilir.
- Engel varken soru sorulamaz.

## Kullanıcı

Soru sormak isteyen oturumlu okur ve soruyu alan yazar. Cevapları ziyaretçiler de okur.

## Kapsam dışı

- Cevabı ya da soruyu sonradan düzenlemek.
- Soranın gönderdiği soruyu geri çekmesi.
- İsimsiz soru.
- Soru ve cevap bildirimleri için ayrı açma/kapama tercihi.
- Soru ya da cevap şikâyeti, küfür filtresi, günlük soru sınırı.
- Cevaba yorum, beğeni ya da takip sorusu.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Önce `conduit-api` (tablo, adresler, bildirimler), sonra `conduit-web`.

### Mevcut durum

- Profil cevabına ek alanlar `conduit-api:src/conduit/api/profiles.py:24` satırında eklenir; soru ile ilgili bir alan yoktur.
- Bildirim türleri `conduit-api:src/conduit/models/notification.py:58` satırında sayılır; soru ve cevap türü yoktur.
- Engelleme iki yöndeki takipleri kaldırır (`conduit-api:src/conduit/services/blocks.py:8`, AC-blocking-009).
- Hesap silme ilişkili kayıtları `conduit-api:src/conduit/repositories/users.py:96` satırındaki fonksiyonda temizler.
- Profil sayfasında sekmelerin altında duyuru bölümü durur (`conduit-web:src/ProfilePage.tsx:198`).
- Ayarlardaki `Profil` formunda bir onay kutusu vardır (`conduit-web:src/SettingsPage.tsx:197`).
- Makalesi olmayan bildirim bugün `actor` profiline gider (`conduit-web:src/NotificationsPage.tsx:14`).
- Telefonda üç profil sekmesi tek satırda durmalıdır (AC-member-pages-019); bu yüzden dördüncü sekme eklenmez.

### Değişecekler ve eklenecekler

- `conduit-api`: soru tablosu ve migration, `/api/questions` adresleri, `acceptsQuestions` alanı, `question` ve `answer` bildirim türleri, dışa aktarma ve hesap silme.
- `conduit-web`: profilde soru formu, bekleyen sorular ve cevaplar; ayarlarda onay kutusu; bildirim metinleri.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
