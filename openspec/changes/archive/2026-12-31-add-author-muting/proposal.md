# Yazarı sessize alma

## Neden

Okuyucu bazı yazarları engellemek istemiyor ama yazılarını bir süre ana sayfasında ve akışında görmek de istemiyor. Bugün bunun tek yolu takibi bırakmak; o da yazarın yazılarını `Genel Akış`tan çıkarmıyor.

## Ne değişiyor

- Başkasının profiline `Sessize al: {username}` / `Sessizden çıkar: {username}` butonu gelir.
- Sessize alınan yazarın yazıları `Genel Akış`, `En Beğenilenler` ve `Akışım` listelerinde çıkmaz.
- `/settings` sayfasına `Sessize alınan yazarlar` bölümü gelir; kullanıcı buradan yazarı geri açar.
- Sessize alınanlar veri indirme dosyasına eklenir.

## Kullanıcı

Oturumlu okuyucu. Sessize alınan yazar bundan haberdar olmaz.

## Kapsam dışı

- Profil, etiket sayfası, arama sonuçları, favori listeleri, okuma listeleri ve makale sayfasındaki öneriler değişmez.
- Sessize alınan yazarın yorumları ve bildirimleri (yeni yazı bildirimi dahil) gizlenmez.
- Süreli sessize alma (belirli bir süre sonra kendiliğinden açılma) yoktur.
- Takip ve engelleme davranışı değişmez.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: sessize alma kaydı, adresler, liste ve akış süzgeci, dışa aktarma.
2. `conduit-web`: profil butonu ve ayarlar bölümü.

### Mevcut durum

- `hideMuted=true` yalnızca susturulan etiketleri uygular: `conduit-api:src/conduit/services/articles.py:209`, `conduit-api:src/conduit/repositories/articles.py:150`.
- Kişisel akış kendi, engellenen kullanıcı ve susturulan etiket makalelerini çıkarır; yazar susturma yoktur: `conduit-api:src/conduit/repositories/articles.py:168`.
- Web `hideMuted` parametresini yalnızca `Genel Akış` ve `En Beğenilenler` için gönderir: `conduit-web:src/HomePage.tsx:464`.
- Profil cevabında `blocking` vardır, sessize alma alanı yoktur: `conduit-api:src/conduit/api/profiles.py:22`.
- Başkasının profilinde takip ve engelleme butonları vardır: `conduit-web:src/ProfilePage.tsx:137`.
- Ayarlarda yalnızca susturulan etiketler listelenir: `conduit-web:src/SettingsPage.tsx:220`, `AC-settings-031`.
- Dışa aktarma susturulan etiketleri `mutedTags` ile verir: `conduit-api:src/conduit/api/exports.py:165`.

### Değişecekler ve eklenecekler

- Yeni `POST` ve `DELETE /api/profiles/:username/mute` ile `GET /api/user/muted-authors` adresleri.
- Profil cevabına `muted` alanı.
- `hideMuted=true` listesi ve kişisel akış sessize alınan yazarları da çıkarır. Kimseyi sessize almamış kullanıcı için cevap değişmez.
- Dışa aktarma cevabına `mutedAuthors` alanı.
- Ayarlar sayfasının bölüm listesine `Sessize alınan yazarlar` eklenir.

### Etkilenen mevcut acceptance example'ler

- AC-settings-031

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `AC-settings-031`: bugün ayarlar sayfasında `Susturulan etiketler` bölümünden sonra `Verileriniz` gelir → bu işten sonra araya `Sessize alınan yazarlar` bölümü girer.
