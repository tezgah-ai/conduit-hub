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

- Adlandırılmış okuma listeleri bugün yok; tek liste kişiye özel `Sonra Oku` listesidir (`openspec/specs/read-later/spec.md`, AC-read-later-010). [tahmin] Adlandırılmış listeleri #489 getirecek; spec'i henüz yazılmadı.
- Taslaklar için iptal edilebilir paylaşım linki var: token üretimi `conduit-api:src/conduit/services/share_links.py:17`, oturumsuz okuma `conduit-api:src/conduit/api/share_links.py:56`.
- O link makaleye bağlıdır, listeye kullanılamaz (`conduit-api:src/conduit/models/share_link.py:13`).
- Web'de link yönetimi bölümü `conduit-web:src/ShareLinkSection.tsx:16`, paylaşılan sayfanın route'u `conduit-web:src/App.tsx:231`.
- `/shared-list/<token>` adresi bugün bulunamadı sayfasını gösterir (`conduit-web:src/App.tsx:244`).
- Makale kartı yayımlanmış her yazıda favori düğmesi gösterir (`conduit-web:src/HomePage.tsx:75`).
- Kapakların gizlenmesi okuyanın oturumuna göre belirlenir (`conduit-web:src/App.tsx:130`).

### Değişecekler ve eklenecekler

- Liste başına en çok bir paylaşım linki tutan yeni tablo ve migration.
- Listenin API adresine eklenen `share-link` yönetim adresi (`GET`, `POST`, `DELETE`).
- Oturumsuz `GET /api/shared-lists/<token>` adresi.
- Liste sayfasında paylaşım bölümü ve yeni `/shared-list/:token` sayfası.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
