# Cevap bildiriminde yorum tercihini tek kez okuma

## Neden

Makale yazarının yorumuna cevap yazılırken yazarın `comment` tercihi iki ayrı sorguyla okunuyor. Yazar tercihini iki okuma arasında değiştirirse tek cevap için hem `comment` hem `reply` bildirimi oluşabiliyor ya da `reply` açıkken hiç bildirim oluşmuyor (`#441/4`).

## Ne değişiyor

- Makale yazarının yorumuna cevapta `comment` tercihi bir kez okunur; `comment` ve `reply` kararları aynı değerden verilir.
- Yazar tercihini cevap yazılırken değiştirse de yazara bu iki türden birden fazla bildirim gitmez ve açık olan bildirim kaybolmaz.

## Kullanıcı

Kendi makalesindeki yorumuna cevap alan makale yazarı.

## Kapsam dışı

- Öteki bildirim türlerinin (`follow`, `favorite`, `mention`, `article`) tercih okuması.
- Tercih değişikliği ile yorum yazmayı kilitle sıraya sokmak.
- Daha önce fazladan ya da eksik oluşmuş bildirimleri düzeltmek.
- Web uygulamasında ve API cevap biçiminde değişiklik.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

- `conduit-api`: tek etkilenen repo.

### Mevcut durum

- Cevap eklenirken önce `reply` alıcısı belirleniyor, sonra yorum bildirimi ayrıca değerlendiriliyor. `conduit-api:src/conduit/services/comments.py:61`
- `reply` alıcısı belirlenirken yorum sahibi makalenin yazarıysa `comment` tercihi sorgulanıyor. `conduit-api:src/conduit/services/notifications.py:59`
- Yorum bildirimi oluşturulurken aynı tercih ikinci kez sorgulanıyor. `conduit-api:src/conduit/services/notifications.py:45`
- Her okuma ayrı bir veritabanı sorgusu. `conduit-api:src/conduit/repositories/users.py:43`
- İki sorgu arasında kaydedilen tercih ikinci sorguda görülür (READ COMMITTED). `[tahmin]`
- Tercih değişmediğinde, `comment` açıkken makale yazarı yalnızca `comment` bildirimi alıyor. AC-comment-replies-014

### Değişecekler ve eklenecekler

- `comment` tercihi cevap başına bir kez okunacak; yarış durumunda oluşan çift ya da eksik bildirim ortadan kalkacak.
- `notification-preferences` capability'sinde bir gereksinime bir cümle ve bir acceptance example eklenecek.
- Tercih değişmediği sürece oluşan bildirimler bugünküyle aynı kalacak.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `Yorumda açık kalan bildirim türü`: bugün yazar `comment` tercihini cevap yazılırken değiştirirse hem `comment` hem `reply` oluşabiliyor ya da `reply` açıkken hiç bildirim oluşmayabiliyor → bu işten sonra iki karar tek tercih değerinden veriliyor.
