# Takip edilen yazarları gruplama

## Neden

Çok yazar takip eden kullanıcının `Akışım` listesinde bütün konular birbirine karışıyor. Kullanıcı takip ettiklerini konusuna göre ayırıp yalnızca bir grubun yazılarını okumak istiyor.

## Ne değişiyor

- Kullanıcı en çok 10 adlandırılmış grup açar, adını değiştirir ve siler.
- Takip ettiği yazarı profil sayfasındaki `Gruba Ekle` düğmesiyle bir ya da birden çok gruba koyar, gruptan çıkarır.
- `Akışım` sayfasındaki `Gruplarım` linki `/groups` sayfasını açar. Bir gruba tıklanınca yalnızca o gruptaki yazarların yazıları görünür.
- Gruplar yalnızca sahibine görünür ve veri indirme dosyasına girer.

## Kullanıcı

Birçok yazar takip eden, oturum açmış okuyucu.

## Kapsam dışı

- Takip edilmeyen yazarı gruba koymak.
- Etiketleri gruba koymak.
- Grup paylaşmak ya da başkasının grubunu görmek.
- Grupları ya da yazarları elle sıralamak.
- Grup sayfasından yazar aramak ve eklemek.
- Grup bazında bildirim, RSS ya da OPML.
- Üst menüye yeni link eklemek.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: grup verisi, endpoint'ler, dışa aktarma.
2. `conduit-web`: grup sayfaları, profildeki panel, `Akışım` sayfasındaki link.

### Mevcut durum

- Takip edilen yazarlar tek bir akışta birlikte listelenir; akış yazara göre daraltılamaz (`conduit-api:src/conduit/repositories/articles.py:207`).
- Akış, sessize alınan yazarların, susturulan etiketlerin ve engellenen kullanıcıların yazılarını çıkarır (`conduit-api:src/conduit/repositories/articles.py:222`).
- Takip bırakılınca takip kaydı silinir (`conduit-api:src/conduit/services/follows.py:28`).
- Engelleme iki yöndeki takibi kaldırır (`conduit-api:src/conduit/services/blocks.py:19`).
- Profil sayfasında başkasının profilinde takip, sessize alma ve engelleme düğmeleri vardır (`conduit-web:src/ProfilePage.tsx:139`).
- Ana sayfada `Akışım` sekmesi `/?feed=following` adresini açar (`AC-feed-015`).
- Adlandırılmış listelerde ad karşılaştırması Türkçe harf eşlemesiyle büyük/küçük harfe duyarsızdır (`conduit-api:src/conduit/services/reading_lists.py:21`).

### Değişecekler ve eklenecekler

- Grup ve grup üyeliği için yeni tablolar.
- `/api/user/groups` altında yeni endpoint'ler. `GET /api/articles/feed` değişmez.
- `GET /api/user/export` cevabına yeni `followGroups` alanı.
- Yeni `/groups` ve `/groups/:id` sayfaları.
- Profil sayfasında takip edilen yazar için `Gruba Ekle` düğmesi.
- `Akışım` sayfasında `Gruplarım` linki.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
