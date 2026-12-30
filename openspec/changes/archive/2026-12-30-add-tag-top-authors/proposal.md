# Etiket sayfasında en çok yazan beş kişi

## Neden

Okuyucu bir etiketi açtığında o konuda en çok kimin yazdığını göremiyor; bunun için bütün listeyi gezip yazarları kendisi saymak zorunda.

## Ne değişiyor

- Etiket sayfasında, o etiketi taşıyan en çok yazıya sahip en fazla beş yazar, yazı sayılarıyla gösterilir.
- Bir yazara tıklayınca profil sayfası açılır.
- Oturumlu kullanıcının engellediği kişiler bu listede görünmez; boşalan yeri sıradaki yazar alır.
- API bu listeyi `GET /api/tags/{etiket}/authors` adresinden verir.

## Kullanıcı

Etiket sayfasını gezen ziyaretçi ve oturumlu kullanıcı.

## Kapsam dışı

- Engellenen kişilerin yazılarını etiket sayfasının makale listesinden gizlemek.
- Beşten fazla yazarı gösteren bir sayfa ya da "tümünü gör" linki.
- Zaman aralığına ya da favori sayısına göre sıralama.
- Listeden doğrudan takip etme ya da engelleme.
- Ana sayfada, arama sonuçlarında ve akışlarda yazar listesi.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: yeni endpoint.
2. `conduit-web`: etiket sayfasındaki yazar listesi; endpoint'e bağlıdır.

### Mevcut durum

- Etiket uçlarında etiket listesi, takip ve susturma var; etikete göre yazar listesi yok: `conduit-api:src/conduit/api/tags.py:24`
- `/` içeren etiketler için ayrı bir yol dönüştürücüsü kullanılıyor: `conduit-api:src/conduit/api/tags.py:12`
- Etiket sayıları yalnızca yayımlanmış ve silinmemiş makaleleri sayıyor, zamanı gelen yazıları önce yayımlıyor: `conduit-api:src/conduit/repositories/articles.py:338`
- Oturum istemeyen okumalarda geçersiz token ziyaretçi sayılıyor: `conduit-api:src/conduit/services/users.py:111`
- Etiket sayfası başlık sekmesini, takip ve susturma butonlarını ve makale listesini gösteriyor: `conduit-web:src/HomePage.tsx:521`
- Etiket eşleşmesi birebir ve büyük/küçük harfe duyarlı: AC-article-list-013
- Engel yalnızca engelleyene görünür: AC-blocking-005

### Değişecekler ve eklenecekler

- `conduit-api`: etiketin en çok yazan yazarlarını döndüren yeni, oturum istemeyen endpoint.
- `conduit-web`: `/tag/:tag` sayfasında butonların altında, makale listesinin üstünde `En çok yazanlar` bölümü.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
