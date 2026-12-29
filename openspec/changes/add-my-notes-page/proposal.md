# Notlarımı bir arada göreyim

## Neden

Kullanıcı yazılara düştüğü notları tek tek yazıları açmadan görmek, aramak ve nottan yazıya dönmek istiyor.

## Ne değişiyor

- Yalnızca sahibinin okuyabildiği `/notes` sayfası (`Notlarım`) eklenir. Notlar, en son kaydedilen üstte, sayfa başına 20 tane listelenir.
- Her satırda yazının başlığı (yazıya giden link), yazarın adı ve notun tamamı görünür.
- Sayfadaki `Notlarda ara` kutusu notların metninde arar.
- `Okuma Listesi` sayfasına `Listelerim` linkinin yanında `Notlarım` linki eklenir.
- API'ye `GET /api/user/notes` endpoint'i eklenir.

## Kullanıcı

Giriş yapmış ve yazılara not düşen okuyucu.

## Kapsam dışı

- Not yazmak, düzeltmek ve silmek (#528'in işi); `/notes` sayfasından da düzeltme ve silme yapılmaz.
- Yazı başlığında, gövdesinde ya da yazar adında arama.
- Sıralama seçimi, tarih ya da yazar süzgeci.
- Navbar'a ve alt menüye yeni link.
- Veri indirme ve hesap silmede notlar (#528'in işi).

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: not listeleme ve arama endpoint'i.
2. `conduit-web`: `/notes` sayfası ve link.

İkisi de #528 bittikten sonra yapılır.

### Mevcut durum

- API'de not modeli yoktur. `conduit-api:src/conduit/models/__init__.py:1`
- Kişiye özel listeler `/api/user/...` altındadır; örnek `GET /api/user/read-later`. `conduit-api:src/conduit/api/articles.py:129`
- Okuma listesi taslakları ve silinen yazıları göstermez. `conduit-api:src/conduit/repositories/articles.py:165`, `AC-read-later-015`
- Yazı araması kelimelere ayırır, büyük/küçük harfe bakmaz ve en çok 100 karakter alır. `openspec/specs/article-search/spec.md`
- `Okuma Listesi` sayfasında `Listelerim` linki vardır. `conduit-web:src/ReadingListPage.tsx:16`
- Web'de `/notes` adresi tanımlı değildir; bilinmeyen adres bulunamadı sayfasını açar. `conduit-web:src/App.tsx:286`
- Notun kayıt zamanının ve API biçiminin #528'de nasıl tanımlanacağı belli değildir. [tahmin]

### Değişecekler ve eklenecekler

- `conduit-api`: `GET /api/user/notes` (`q`, `limit`, `offset`); #528 notun son kaydedilme zamanını tutmuyorsa bu alan.
- `conduit-web`: `/notes` sayfası, arama kutusu, sayfalama ve `Notlarım` linki.
- Yeni capability: `my-notes`.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
