# Form kutuları aynı boyda, Ayarlar başlığı öteki sayfalar gibi

## Neden

Formlardaki kutular birbirini tutmuyor: yazı yazma sayfasında başlık kutusu altındakilerden büyük, ayarlarda profil resmi kutusu diğerlerinden ince. Ayarlar sayfasının başlığı da öteki sayfaların başlıklarından farklı duruyor.

## Ne değişiyor

- Tek satırlık bütün yazı kutuları 46 px yüksekliğinde olur: giriş, kayıt, şifre sayfaları, editör, ayarlar ve arama kutusu.
- Çok satırlı kutular dahil bütün yazı kutularındaki yazı 16 px olur.
- Kutuların köşe yuvarlaklığı her yerde 10 px olur.
- `Ayarlarınız` başlığı `Bildirimler` ve `Okuma Listesi` başlıkları gibi solda ve kalın durur.

## Kullanıcı

Giriş yapan, kayıt olan, şifresini yenileyen, yazı yazan, arama yapan ve ayarlarını düzenleyen herkes.

## Kapsam dışı

- Çok satırlı kutuların (makale metni, biyografi, yorum) satır sayısını değiştirmek.
- `Kapakları gizle` onay kutusu.
- Butonların boyu ve yazısı.
- Etiketler, `placeholder` metinleri, renkler ve sayfa düzeni.
- Yorum kutusunun kart içindeki iç boşluğu ve çerçevesiz görünümü.
- `Ayarlarınız` başlığının metni ve öteki sayfaların başlıkları.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-web`: stil dosyası, form sayfaları ve ayarlar başlığı.

### Mevcut durum

- Normal kutu 16 px yazılı, 8 px köşelidir; koda göre yaklaşık 38 px yüksektir (ölçülmedi): `conduit-web:public/styles.css:410`
- Büyük kutu (`.form-control-lg`) 20 px yazılı, 10 px köşeli ve yanlardan 24 px dolguludur; koda göre yaklaşık 51 px yüksektir (ölçülmedi): `conduit-web:public/styles.css:445`
- Editörde yalnızca başlık kutusu büyüktür: `conduit-web:src/EditorPage.tsx:167`
- Ayarlarda profil resmi kutusu normal boydadır: `conduit-web:src/SettingsPage.tsx:129`
- Ayarlarda öteki kutular büyüktür: `conduit-web:src/SettingsPage.tsx:139`
- Giriş ve kayıt kutuları büyüktür: `conduit-web:src/AuthPage.tsx:78`
- Giriş, kayıt ve şifre kutuları en az 46 px ve 10 px köşelidir: `conduit-web:public/styles.css:1957`, AC-auth-pages-003
- Arama kutusu normal boydadır: `conduit-web:src/SearchBox.tsx:47`
- `Ayarlarınız` başlığı ortalıdır ve varsayılan başlık stilindedir (40 px, 500 kalınlık): `conduit-web:src/SettingsPage.tsx:116`, `conduit-web:public/styles.css:175`
- `Bildirimler` ve `Okuma Listesi` başlıkları sola yaslı, 800 kalınlıkta ve ekran genişliğine göre 32–48 px'tir: `conduit-web:public/styles.css:1726`

### Değişecekler ve eklenecekler

- Başlık kutusu ve ayarlar, giriş, kayıt, şifre kutuları bugünkünden küçülür; profil resmi, editörün öteki kutuları ve arama kutusu yükselir.
- Büyük kutuların yazısı 20 px'ten 16 px'e iner; giriş ve kayıt sayfalarında da.
- `Ayarlarınız` başlığı sola yaslanır ve öteki sayfa başlıklarının boyunu ve kalınlığını alır.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
