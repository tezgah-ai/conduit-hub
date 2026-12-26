# Makale linkini kopyalama

## Neden

Okuyan kişi makaleyi arkadaşına göndermek istiyor; bugün linki tarayıcının adres çubuğundan elle kopyalaması gerekiyor.

## Ne değişiyor

Makale sayfasına `Copy Link` butonu eklenir. Buton makalenin adresini tek tıkla panoya kopyalar ve kopyalandığını kısa süre `Link Copied` yazısıyla gösterir.

## Kullanıcı

Makale sayfasını açan herkes: oturumsuz ziyaretçi, oturumlu okuyucu ve makalenin yazarı.

## Kapsam dışı

- Sosyal ağ, e-posta ya da mesajlaşma uygulaması paylaşım butonları ve cihazın paylaşım menüsü.
- Ana sayfa, profil gibi makale listelerinden link kopyalama.
- Kısa link üretmek ve paylaşım sayısını izlemek.
- Taslak makaleler için link kopyalama.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`. API değişmez.

### Mevcut durum

- Makale sayfasının `.article-meta` bölümünde takip, favori ve yazar işlemleri var; link kopyalama butonu yok (`conduit-web:src/ArticlePage.tsx:101`).
- Makale oturum istemeden `/article/:slug` adresinde açılıyor (`AC-articles-037`).
- Eski `slug` ile açılan adres güncel `slug` ile değiştiriliyor (`conduit-web:src/ArticlePage.tsx:56`, `AC-articles-066`).
- Taslak makale sayfasında `Draft` etiketi gösteriliyor ve makale yalnızca yazarına açılıyor (`conduit-web:src/ArticlePage.tsx:99`, `openspec/specs/drafts/spec.md`).

### Değişecekler ve eklenecekler

- Yayımlanmış makalenin sayfasındaki `.article-meta` bölümüne `Copy Link` butonu eklenir.
- Panoya yazılamayan tarayıcıda link, elle kopyalanabilecek bir metin alanında gösterilir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
