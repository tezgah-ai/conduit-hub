# Etiket susturma

## Neden

Kullanıcı ana sayfada ilgilenmediği konuları çok görüyor ve bunları gizleyemiyor.

## Ne değişiyor

- Oturumlu kullanıcı bir etiketi etiketin sayfasından susturabilir.
- Susturulan etiketi taşıyan yazılar `Genel Akış`, `En Beğenilenler` ve `Akışım` listelerinde çıkmaz. Etiketin kendi sayfasında görünmeye devam eder.
- Arama sonuçları `Genel Akış` içinde gösterilse de susturulan etiketli yazıları gizlemez; tarih aralığı ve sıralama seçimi bunu değiştirmez.
- Susturulan etiketler `/settings` sayfasındaki yeni `Susturulan etiketler` bölümünde listelenir ve oradan geri açılır.
- Takip edilen etiket susturulursa takip bırakılır. Susturulan etiket takip edilirse susturma kalkar.
- Susturulan etiketler veri dışa aktarma dosyasına girer.

## Kullanıcı

Oturum açmış okuyucu. Ziyaretçi için listeler değişmez.

## Kapsam dışı

- Arama sonuçları, profil sayfaları, etiket sayfaları, okuma listesi ve `Sıradaki yazı` önerisinde yazı gizlemek.
- Susturulan etiketli yazılar için bildirimleri kesmek.
- Susturulan etiketi `Popüler Etiketler` kutusundan ya da yazı kartlarından kaldırmak.
- Ayarlar sayfasından ad yazarak yeni etiket susturmak.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: susturma kaydı, endpoint'ler, liste süzmesi ve dışa aktarma.
2. `conduit-web`: etiket sayfasındaki buton, ana sayfa listeleri ve ayarlar bölümü.

### Mevcut durum

- Kişisel akış, takip edilen yazarların ya da etiketlerin yazılarını döndürür; etikete göre dışlama yoktur: `conduit-api:src/conduit/repositories/articles.py:120`
- `GET /api/articles` ana sayfa, etiket sayfası, profil ve arama için ortaktır; yalnızca istekteki süzgeçleri uygular: `conduit-api:src/conduit/repositories/articles.py:92`
- Arama sonuçları `Genel Akış` içinde gösterilir ve tarih aralığı ile `En çok beğenilen` sıralaması seçilebilir: `AC-article-search-011`, `AC-article-search-023`, `AC-article-search-024`
- Ana sayfa ve etiket sayfası aynı liste bileşenini kullanır: `conduit-web:src/HomePage.tsx:414`
- Etiket sayfasında yalnızca takip butonu vardır: `conduit-web:src/TagFollow.tsx:55`
- Etiket takibi en fazla 100 karakterlik etiketi kabul eder: `conduit-api:src/conduit/services/validation.py:126`
- Ayarlar sayfası altı bölümden oluşur: `AC-settings-031`
- Dışa aktarma takip edilen etiketleri içerir: `AC-data-export-020`

### Değişecekler ve eklenecekler

- Yeni `POST` ve `DELETE /api/tags/:tag/mute` ile `GET /api/tags/muted`.
- `GET /api/articles` için yeni `hideMuted=true` parametresi; parametresiz istek bugünkü cevabı verir.
- `GET /api/articles/feed` susturulan etiketli yazıları döndürmez. Hiç susturma yapmamış kullanıcının cevabı değişmez.
- `POST /api/tags/:tag/follow` aynı etiketin susturmasını da kaldırır.
- Etiket sayfasına susturma butonu, ayarlara yeni bölüm (altı bölüm yedi olur).

### Etkilenen mevcut acceptance example'ler

- `AC-settings-031`

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `AC-settings-031`: bugün ayarlar sayfasında altı bölüm başlığı var → bu işten sonra `Bildirimler` ile `Verileriniz` arasında `Susturulan etiketler` başlığıyla yedi bölüm olur.
