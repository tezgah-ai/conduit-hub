# Editör ve ayarlar sayfasını yeni tasarıma göre düzelt, editörde kapağı göster

## Neden

Editörün alttaki butonları birbirine yapışık duruyor. Ayarlar sayfasında `Ayarları Kaydet` butonu alttaki bölümün üstüne biniyor. Yazar ayrıca yazarken makalenin kapağının nasıl olacağını görmek istiyor.

## Ne değişiyor

- Editörün butonları alta yapışık bir çubukta, aralarında boşlukla durur. Dar ekranda `Makaleyi Yayımla` tek başına bir satırdadır.
- Editörün üstünde, başlık ve ilk etiket yazıldıkça değişen bir kapak önizlemesi görünür.
- Ayarlar sayfası `Profil`, `Verileriniz`, `Oturum` ve `Hesabı sil` bölümlerine ayrılır; butonlar bölümlerin üstüne binmez.

## Kullanıcı

Makale yazan ya da düzenleyen ve hesap ayarlarını değiştiren, giriş yapmış kullanıcı.

## Kapsam dışı

- Kapağın makale sayfasında, listelerde ya da ana sayfada gösterilmesi.
- Yeni yazı tipleri ve renkler, hap biçimli butonlar, menünün telefonda alta inmesi ve sitenin yana kaymasının giderilmesi.
- Editörde alan sırasının değişmesi, görünür alan etiketleri, kapak altında açıklama metni ve buton metinleri.
- Ayarlarda alan sırasının, alan metinlerinin ve `Ayarlarınız` başlığının değişmesi.
- Diğer sayfaların butonları.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`. API değişmez.

### Mevcut durum

- Editörün üç butonu `pull-xs-right` ile sağa yaslanır ve aralarında boşluk tanımı yoktur: `conduit-web:src/EditorPage.tsx:230`
- `pull-xs-right` yalnızca `float: right` verir: `conduit-web:public/styles.css:1073`
- `Ayarları Kaydet` butonu da sağa yaslıdır: `conduit-web:src/SettingsPage.tsx:156`
- Butondan sonraki ayırıcı ve `Verilerimi İndir` bölümü float'u temizlemeden gelir; binmenin sebebi budur [tahmin]
- Ayarlar sayfasında bölüm başlığı yoktur, bölümler `hr` ile ayrılır: `conduit-web:src/SettingsPage.tsx:160`
- Editörde ve üründe kapak yoktur: `conduit-web:src/EditorPage.tsx:149`
- Başlık API'de kenar boşluğu atılmadan saklanır: `conduit-api:src/conduit/services/validation.py:55`
- Etiketler gönderildiği sırayla saklanır: `conduit-api:src/conduit/services/validation.py:185`

### Değişecekler ve eklenecekler

- Editöre kapak önizlemesi ve buton çubuğu eklenir.
- Desen ve renk kuralı `docs/design/kanal.html`'den web uygulamasına taşınır.
- Ayarlar sayfasının yerleşimi bölümlü hale gelir. Formların davranışı değişmez.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
