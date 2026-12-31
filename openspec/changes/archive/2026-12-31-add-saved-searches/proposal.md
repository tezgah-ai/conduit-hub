# Aramayı kaydetme

## Neden

Aynı şeyleri tekrar tekrar arayan kullanıcı her seferinde metni yazıp süzgeçleri yeniden seçmek zorunda.

## Ne değişiyor

- Oturumlu kullanıcı ana sayfadaki aramasını, tarih aralığı ve sıralama seçimiyle birlikte bir adla kaydeder.
- Kayıtlı aramalar arama kutusunun altında durur ve tek tıkla açılır.
- Kullanıcı en çok 10 arama tutar; adlarını değiştirir ve siler.
- Kayıtlı aramaları yalnızca sahibi görür; indirilen veri dosyasında da bulunur.

## Kullanıcı

Giriş yapmış, aynı aramaları sık yapan okuyucu.

## Kapsam dışı

- Kayıtlı aramanın metnini ya da süzgeçlerini sonradan değiştirmek (silip yeniden kaydedilir).
- Kayıtlı aramaya yeni yazı düşünce bildirim.
- Aramaları paylaşmak ya da elle sıralamak.
- Etiket, profil ve okuma listesi sayfalarını kaydetmek; yeni arama süzgeci eklemek.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: saklama, endpoint'ler ve dışa aktarma.
2. `conduit-web`: ana sayfadaki kaydetme, açma ve yönetme.

### Mevcut durum

- Aramanın süzgeçleri tarih aralığı (`period`) ve sıralamadır (`sort`); adreste tutulur: `conduit-web:src/SearchBox.tsx:24`
- Arama kutusu ana sayfada ve etiket sayfası dışında gösterilir: `conduit-web:src/HomePage.tsx:488`
- Süzgeçler yalnızca arama metni varken uygulanır: `conduit-web:src/HomePage.tsx:380`
- Aramayı kaydetmenin yolu yoktur; arama yalnızca adresle tekrarlanabilir (`AC-article-search-025`).
- Kullanıcıya özel adlı kayıtların benzer örneği okuma listeleridir; ad karşılaştırması Türkçe harf eşlemesiyle yapılır: `conduit-api:src/conduit/services/reading_lists.py:21`
- Web, `name` alanının hatasını `Liste adı` diye çevirir; bu yüzden arama adı hataları ayrı bir alan adı ister: `conduit-web:src/api.ts:165`
- Dışa aktarma verisi tek yerde toplanır: `conduit-api:src/conduit/services/exports.py:75`

### Değişecekler ve eklenecekler

- Yeni kayıtlı arama tablosu ve migration'ı; hesap silinince kayıtlar da silinir.
- Yeni `/api/user/saved-searches` endpoint'leri.
- `GET /api/user/export` cevabına `savedSearches` alanı eklenir; öteki alanlar değişmez.
- Ana sayfaya `Aramayı Kaydet` düğmesi ve `.saved-searches` bölümü eklenir. Oturumsuz ziyaretçinin gördüğü sayfa değişmez.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
