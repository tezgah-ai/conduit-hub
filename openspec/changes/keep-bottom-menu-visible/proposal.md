# Telefonda alt menü kaydırınca kaybolmasın

## Neden

Telefonda alttaki menünün kaydırınca kaybolması kullanıcının hoşuna gitmiyor; menünün hep durmasını istiyor.

## Ne değişiyor

- 900 px'ten dar ekranda, alt menüsü olan sayfalarda menü aşağı ya da yukarı kaydırınca ekranın altında kalır.
- Menü hep göründüğü için sayfanın sonundaki içerik menünün üstünde kalır, altında kaybolmaz.

## Kullanıcı

Siteyi telefondan kullanan okur ve yazar.

## Kapsam dışı

- Makale sayfasına ve editöre alt menü eklemek. Bu sayfalarda menü kaydırmadan bağımsız olarak hiç yoktur.
- Üstteki bölümün (marka, `Ayarlar`, `Koyu tema`) ekrana sabitlenmesi.
- 900 px ve üstündeki üst menü.
- Menünün linkleri, simgeleri ve görünümü.
- Telefon tarayıcısının kendi adres ve araç çubuklarının davranışı.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

- `conduit-web`: tek etkilenen repo. API değişmez. Alt menüyü ekleyen #245 işinden sonra uygulanır.

### Mevcut durum

- Bugünkü üründe alt menü yoktur; menü tek bir listedir ve sayfanın üstünde çizilir: `conduit-web:src/App.tsx:78`
- Menü kaydırmaya tepki veren bir kod taşımaz: `conduit-web:src/Navbar.tsx:9`
- Alt menü ve aşağı kaydırınca gizlenmesi, henüz bitmemiş #245 işinin spec'indedir: `conduit-hub:openspec/changes/adapt-mobile-layout/specs/responsive-layout/spec.md:77`
- Aynı spec makale ve editör sayfalarında alt menüyü hiç göstermez: `conduit-hub:openspec/changes/adapt-mobile-layout/specs/responsive-layout/spec.md:52`

### Değişecekler ve eklenecekler

- `responsive-layout` capability'sine alt menünün kaydırınca yerinde kalacağını söyleyen bir gereksinim eklenir.
- Alt menünün kaydırma yönüne göre gizlenip geri gelmesi kaldırılır.
- Sayfa sonundaki içeriğin menünün üstünde kalması korunur.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
