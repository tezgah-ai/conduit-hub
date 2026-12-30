# Yazıyı Markdown dosyası olarak indirme

## Neden

Okuyucu bir yazıyı kendi bilgisayarında saklamak istiyor. Bugün bunun için metni elle kopyalaması ya da yazdırması gerekiyor.

## Ne değişiyor

- Yazı sayfasında, gövdenin ve etiketlerin altında `İndir` butonu görünür.
- Basınca `<slug>.md` adlı bir dosya iner. Dosyada başlık, yazar, tarih ve yazının Markdown metni vardır.
- Giriş yapmak gerekmez. Yazı sayfasını açamayan kişi butonu da göremez.

## Kullanıcı

- Ziyaretçi ve oturumlu okuyucu: gördüğü yazıyı indirir.
- Yazar: kendi yazısını, taslaklar dahil, indirir.

## Kapsam dışı

- PDF, HTML ya da başka bir biçim.
- Birden çok yazıyı ya da bir listeyi, seriyi topluca indirme.
- Açıklama, etiketler, kapak, kaynaklar, anket, yorumlar ve kişisel notlar.
- Gövdedeki resimlerin dosyayla birlikte indirilmesi; dosyada yalnızca adresleri kalır.
- Taslak paylaşım linkiyle açılan sayfaya `İndir` butonu.
- İndirme için yeni bir API endpoint'i.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`.

### Mevcut durum

- Yazı sayfası başlığı, yazarı, tarihi ve gövdeyi zaten yüklenen makaleden gösteriyor: `conduit-web:src/ArticlePage.tsx:279`, `conduit-web:src/ArticlePage.tsx:422`.
- Tek makale cevabı gövdenin Markdown kaynağını `body` alanında veriyor ve oturum istemiyor: `conduit-api:src/conduit/api/articles.py:75`, `conduit-api:src/conduit/api/articles.py:338`.
- Taslağı yalnızca yazarı açabiliyor; başkası 404 alıyor: `conduit-api:src/conduit/services/articles.py:122`.
- Bulunamayan yazıda ve onaylanmamış içerik uyarısında yazı sayfasının içeriği hiç çizilmiyor: `conduit-web:src/ArticlePage.tsx:164`, `conduit-web:src/ArticlePage.tsx:187`.
- Etiket listesi gövdenin altında: `conduit-web:src/ArticlePage.tsx:440`.
- Web'de dosya indirme bugün veri dışa aktarmada kullanılıyor: `conduit-web:src/SettingsPage.tsx:48`.

### Değişecekler ve eklenecekler

- Yazı sayfasına `İndir` butonu eklenir.
- Dosya, tarayıcıda sayfaya yüklenmiş makaleden üretilir; API ve veritabanı değişmez.
- Buton yazdırma çıktısında gizlenir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
