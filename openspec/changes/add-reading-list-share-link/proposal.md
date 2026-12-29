# Okuma listesini linkle paylaşma

## Neden

Kullanıcı, okuma listelerinden birini arkadaşına göstermek istiyor. Arkadaşının hesap açması ya da giriş yapması gerekmemeli, listeyi de değiştirememeli.

## Ne değişiyor

- Liste sahibi, listesinin sayfasından paylaşım linki oluşturur, kopyalar ve iptal eder.
- Linki olan herkes `/shared-list/<token>` adresinde listeyi giriş yapmadan, salt okunur görür.
- Paylaşım kapatılınca link çalışmaz; yeniden açılınca yeni bir link verilir.

## Kullanıcı

- Listesini paylaşan giriş yapmış kullanıcı.
- Linki alan, hesabı olan ya da olmayan kişi.

## Kapsam dışı

- Linki alanın listeye yazı eklemesi, listeden yazı çıkarması ya da ortak liste.
- Bütün paylaşılan listeleri gösteren bir sayfa, profilde listeler ya da arama.
- Belirli kişilere paylaşma, linke parola ya da son kullanma tarihi.
- `Sonra Oku` listesini (`/reading-list`) paylaşma.
- Paylaşılan listenin RSS adresi.
- Görüntülenme sayısı, listeyi takip etme ya da kendi listelerine kopyalama.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: paylaşım linkinin saklanması, yönetimi ve oturumsuz okuma adresi.
2. `conduit-web`: liste sayfasındaki paylaşım bölümü ve paylaşılan liste sayfası.

### Mevcut durum

- Liste adresleri `/api/user/lists/...` altındadır ve oturum ister; başkasının listesi 404 alır (`conduit-api:src/conduit/services/reading_lists.py:42`, AC-reading-lists-015).
- Listedeki yazılar son eklenen başta gelir, taslaklar süzülür (`conduit-api:src/conduit/repositories/articles.py:161`, AC-reading-lists-012).
- Taslaklar için iptal edilebilir paylaşım linki var; oturumsuz okuma `conduit-api:src/conduit/api/share_links.py:56`. O link makaleye bağlıdır, listeye kullanılamaz (`openspec/specs/draft-links/spec.md`).
- Liste sayfası `/lists/:id` adresindedir ve oturumsuz ziyaretçiyi `/login` sayfasına yönlendirir (`conduit-web:src/App.tsx:80`).
- Web'de link yönetimi bölümü yalnızca taslak içindir (`conduit-web:src/ShareLinkSection.tsx:16`).
- `/shared-list/<token>` adresi bugün bulunamadı sayfasını gösterir (`conduit-web:src/App.tsx:273`).
- Makale kartı yayımlanmış her yazıda favori düğmesi gösterir (`conduit-web:src/HomePage.tsx:80`, `openspec/specs/favorites/spec.md`).
- Kapakların gizlenmesi okuyanın oturumuna göre belirlenir (`conduit-web:src/App.tsx:144`).

### Değişecekler ve eklenecekler

- Liste başına en çok bir paylaşım linki tutan yeni tablo ve migration.
- `/api/user/lists/:id/share-link` yönetim adresi (`GET`, `POST`, `DELETE`).
- Oturumsuz `GET /api/shared-lists/<token>` adresi.
- Liste sayfasında paylaşım bölümü ve yeni `/shared-list/:token` sayfası.
- "Listeler yalnızca sahibinindir" gereksinimine paylaşım linki istisnası eklenir.
- "Makale kartında favori düğmesi" gereksinimine paylaşılan liste sayfası istisnası eklenir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- Listeler yalnızca sahibinindir: bugün bir listeyi sahibinden başkası göremez → bu işten sonra sahibi link açarsa linki olan herkes o listeyi salt okunur görür.
- Makale kartında favori düğmesi: bugün gereksinim her kartta favori düğmesi ister → bu işten sonra paylaşılan liste sayfasındaki kartlarda düğme yoktur; öteki kartlar değişmez.
