# Haftalık okuma hedefine ulaşınca bildirim

## Neden

Okuyucu haftalık okuma hedefine ulaştığını, hedefin gösterildiği yere bakmadan öğrenmek istiyor.

## Ne değişiyor

- Bir okuma bu haftaki sayıyı hedefe ulaştırınca okuyucuya `goal` türünde bir bildirim oluşur.
- Bu bildirim bir haftada en çok bir kez oluşur; hedefi değiştirmek ya da kaldırıp yeniden koymak ikinci bildirim getirmez.
- Ayarlardaki `Bildirimler` bölümüne bu türü kapatan dokuzuncu onay kutusu eklenir.

## Kullanıcı

Haftalık okuma hedefi koymuş, giriş yapmış okuyucu.

## Kapsam dışı

- Haftalık hedefin kendisi: koyma, değiştirme, kaldırma, sayma ve gösterme (#643).
- E-posta ya da tarayıcı push bildirimi.
- Hedefe yaklaşma, hedefi kaçırma ya da arka arkaya hafta serisi bildirimi.
- Bu işten önce ulaşılmış hedefler için geriye dönük bildirim.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: bildirimin oluşması, tercih ve dışa aktarma.
2. `conduit-web`: bildirim metni ve ayar kutusu.

Bu işin beklediği haftalık okuma hedefi (#643) tamamlandı ve üründedir.

### Mevcut durum

- Açılıp kapatılabilen sekiz bildirim türü vardır, her birinin kullanıcı üzerinde bir sütunu bulunur: `conduit-api:src/conduit/models/user.py:26`
- Her bildirimin bir `actor` kullanıcısı olmak zorundadır, `article_id` boş olabilir: `conduit-api:src/conduit/models/notification.py:50`
- Giriş yapmış ve yazar olmayan kullanıcının okuması, geçmişi açıksa okuma geçmişine yazılır: `conduit-api:src/conduit/services/reads.py:19`
- Haftalık özet haftayı Türkiye saatiyle Pazartesi başlatır: `conduit-api:src/conduit/services/reading_summary.py:20`
- Web bildirim satırı `actor` adını ve türe göre bir cümleyi gösterir: `conduit-web:src/NotificationsPage.tsx:15`
- Ayar kutuları sabit bir tür ve etiket listesinden çizilir: `conduit-web:src/NotificationSettings.tsx:7`
- Hedef kullanıcıda saklanır; haftanın sayısı okuma özetinin içinde bulunulan haftaya ait yazı sayısıdır: `conduit-api:src/conduit/services/reading_goal.py:21`
- Aynı yazıyı yeniden okumak yeni kayıt açmaz, okunma zamanını günceller: `conduit-api:src/conduit/repositories/reading_history.py:18`
- Hedefe ulaşıldığı yalnızca `/reading-summary` sayfasında `Hedefe ulaştınız.` metniyle görünür: `openspec/specs/reading-goal/spec.md`
- Bugün hedefe ulaştıran bir `POST /api/articles/<slug>/reads` isteği bildirim oluşturmaz: `conduit-api:src/conduit/services/reads.py:19`

### Değişecekler ve eklenecekler

- Yeni bildirim türü `goal`: `actor` okuyucunun kendisi, `article` `null`.
- Hedefe ulaştıran okuma isteğinden sonra `GET /api/notifications` cevabı değişir: bugün yeni öğe yoktur, bu işten sonra bir `goal` öğesi vardır ve okunmamış sayısı bir artar.
- `notificationPreferences` nesnesine ve veri dışa aktarmasına `goal` alanı eklenir; `GET /api/user` ve `GET /api/user/export` cevapları bu yüzden değişir.
- Hangi haftada bildirim gönderildiği, bildirimden ve hedeften ayrı saklanır.
- `/notifications` sayfasında yeni metin, `/settings` sayfasında yeni onay kutusu.

### Etkilenen mevcut acceptance example'ler

- AC-notification-preferences-001
- AC-notification-preferences-002
- AC-notification-preferences-003
- AC-notification-preferences-011
- AC-data-export-021

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `AC-notification-preferences-001`: bugün yeni hesapta sekiz tür `true` döner → bu işten sonra `goal` ile dokuz tür `true` döner.
- `AC-notification-preferences-002`: bugün bir tür kapatılınca öteki yedi alan `true` kalır → bu işten sonra öteki sekiz alan `true` kalır.
- `AC-notification-preferences-003`: bugün geçersiz istekten sonra sekiz tür `true` kalır → bu işten sonra dokuz tür `true` kalır.
- `AC-notification-preferences-011`: bugün ayarlarda sekiz onay kutusu görünür → bu işten sonra `notify-goal` ile dokuz kutu görünür.
- `AC-data-export-021`: bugün dışa aktarma sekiz tercih alanı verir → bu işten sonra `goal` ile dokuz alan verir.
