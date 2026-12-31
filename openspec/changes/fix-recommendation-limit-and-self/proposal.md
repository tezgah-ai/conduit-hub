# Öneri sınırı silmeyle yeniden açılmasın, kendi adım alıcı listesinde çıkmasın

## Neden

Günlük on öneri sınırı yalnızca duran öneri kayıtlarını sayıyor. Önerilen makale kalıcı silinince ya da alıcı hesabını silince kayıtlar da siliniyor ve 24 saat içinde ondan fazla öneri gönderilebiliyor. Ayrıca öneri yaparken alıcı listesinde kullanıcının kendi adı çıkabiliyor.

## Ne değişiyor

- Kabul edilmiş her öneri, makale ya da alıcı sonradan silinse de 24 saat boyunca sınıra sayılır.
- Öneri alıcılarının listesinde token sahibi hiçbir zaman bulunmaz.

## Kullanıcı

Takipçilerine yazı öneren oturumlu kullanıcı ve bu önerileri bildirim olarak alan takipçiler.

## Kapsam dışı

- Sınırın sayısını (on) ya da süresini (24 saat) değiştirmek.
- Silinen makale ya da hesapla birlikte silinen önerileri ve bildirimlerini saklamak; bunlar bugünkü gibi silinir.
- Bu işten önce silinmiş önerileri sınıra geri saymak.
- Veritabanında kalmış olabilecek "kendini takip" kayıtlarını silmek ya da takipçi sayısını düzeltmek.
- `Öner` panelinin görünümü ve metinleri.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-api`. Web uygulaması `daily limit reached` cevabının mesajını zaten gösteriyor; adres ve cevap biçimi değişmiyor.

### Mevcut durum

- Günlük sınır, öneri tablosunda duran ve son 24 saatte oluşturulmuş kayıtları sayıyor: `conduit-api:src/conduit/repositories/article_recommendations.py:41`
- Alıcı ya da makale silinince öneri kaydını veritabanı siliyor, bu yüzden bugün on öneriden sonra bunlardan biri silinirse yeni istek 201 alıyor: `conduit-api:src/conduit/models/article_recommendation.py:25`
- On öneri duruyorken yeni istek 422 `daily limit reached` alıyor: `conduit-api:src/conduit/services/article_recommendations.py:48`
- Alıcı listesi, gönderene ait bütün takip kayıtlarını döndürüyor ve gönderenin kendisini ayrıca süzmüyor: `conduit-api:src/conduit/repositories/article_recommendations.py:58`
- Bugünkü kod kendini takibi kaydetmiyor, bu yüzden kendi follow isteğinden sonra da kullanıcı listede çıkmıyor: `conduit-api:src/conduit/services/follows.py:15`, AC-profiles-009
- Kullanıcının gördüğü kendi adı, veritabanında kalmış eski bir "kendini takip" kaydından geliyor olabilir [tahmin]
- Kendine öneri bugün 422 `not a follower` alıyor: AC-article-recommendations-003

### Değişecekler ve eklenecekler

- Kabul edilen her öneri için yalnızca göndereni ve zamanı tutan bir sayım kaydı eklenir; günlük sınır bu kayıtlardan sayılır. Son 24 saatin duran önerileri migration ile bu kayda aktarılır.
- Değişen cevap: on öneriden sonra makale kalıcı silinmiş ya da alıcı hesabını silmiş olsa da yeni istek artık 201 değil 422 `daily limit reached` alır.
- Alıcı listesi sorgusu token sahibini dışarıda bırakır.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `Günlük öneri sınırı`: bugün makale kalıcı silinince ya da alıcı hesabını silince o öneriler sınırdan düşüyor → bu işten sonra 24 saat boyunca sayılmaya devam ediyor.
- `Öneri alıcılarının listesi`: bugün gereksinim bütün takipçilerin listelenmesini istiyor → bu işten sonra token sahibi, kendisini takip ettiği kayıtlı olsa da listelenmiyor.
