# Bildirimlere bakınca sayının gitmesi

## Neden

Kullanıcı bildirimlerine baktığı hâlde navbar'daki okunmamış sayısının bazen kaldığını bildiriyor. Kod okumasında bunu açıklayan iki durum görülüyor: okunmuş yapma cevabı gelmeden sayfadan ayrılmak ve sayfayı `/notifications/` gibi biraz farklı bir adresle açmak.

## Ne değişiyor

- Bildirimler sayfasından hızlıca ayrılınsa da, okunmuş yapma tamamlanınca navbar'daki sayı güncellenir.
- Bildirimler sayfası hangi adres yazımıyla açılırsa açılsın (sondaki `/`, büyük harf) bildirimler okunmuş yapılır.
- Okunmuş yapma başarısız olursa görünen sayı bugünkü gibi kalır.

## Kullanıcı

Bildirimlerini web uygulamasından okuyan, giriş yapmış kullanıcı.

## Kapsam dışı

- Başarısız olan okunmuş yapma isteğini yeniden denemek ya da hata mesajı göstermek.
- Açık olan öteki sekmelerdeki sayıyı anında güncellemek.
- Sayfa açıkken gelen yeni bildirimleri anında göstermek.
- Bildirimleri tek tek okunmuş yapmak.
- API'de değişiklik.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

- `conduit-web`: tek etkilenen repo.

### Mevcut durum

- Bildirimler sayfasında sayı sorgulanmıyor, bildirimler okunmuş yapılıyor ve cevap başarılıysa sayı sıfırlanıyor. `conduit-web:src/useUnreadCount.ts:20`
- Cevap gelmeden başka sayfaya geçilirse başarılı cevap yok sayılıyor. `conduit-web:src/useUnreadCount.ts:22`
- Yeni sayfada sayı ayrıca sorgulanıyor; bu sorgu okunmuş yapma tamamlanmadan cevaplanırsa eski sayı bir sonraki sayfa değişimine kadar kalıyor. `conduit-web:src/useUnreadCount.ts:24`
- `/notifications/` ya da `/Notifications` adresinde liste açılıyor ama adres tam eşleşmediği için bildirimler okunmuş yapılmıyor. `conduit-web:src/useUnreadCount.ts:20`
- Sayfanın route'u `/notifications` olarak tanımlı ve bu yazımları da açıyor. `conduit-web:src/App.tsx:98`
- Okunmuş yapma başarısız olursa önceki sayı kalıyor. `conduit-web:src/useUnreadCount.ts:22`
- API `POST /api/notifications/read` ile kullanıcının bütün okunmamış bildirimlerini okunmuş yapıyor. `conduit-api:src/conduit/repositories/notifications.py:67`
- Kullanıcının yaşadığı durum bu iki nedenden biridir. `[tahmin]`

### Değişecekler ve eklenecekler

- Okunmuş yapma, kullanıcı sayfadan ayrılmış olsa da tamamlanınca navbar'daki sayıya yansıyacak.
- `/notifications/` ve `/Notifications` adreslerinde bugün okunmamış kalan bildirimler artık okunmuş yapılacak.
- `notifications` capability'sine dört acceptance example eklenecek.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `Bildirimler sayfasında okunmuş yapma`: bugün `/notifications/` ya da `/Notifications` adresinde bildirimler okunmamış kalıyor ve sayfadan hızlı ayrılınca eski sayı görünmeye devam edebiliyor → bu işten sonra bu adreslerde de okunmuş yapılıyor ve sayı okunmuş yapma tamamlanınca güncelleniyor.
