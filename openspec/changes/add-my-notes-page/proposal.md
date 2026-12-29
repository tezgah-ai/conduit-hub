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

- Not yazma, düzeltme ve silmenin bugünkü davranışını değiştirmek; `/notes` sayfasından düzeltme ve silme yapılmaz.
- Yazı başlığında, gövdesinde ya da yazar adında arama.
- Sıralama seçimi, tarih ya da yazar süzgeci.
- Navbar'a ve alt menüye yeni link.
- Veri indirme ve hesap silmenin notlarla ilgili davranışını değiştirmek.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: notun kayıt zamanı, not listeleme ve arama endpoint'i.
2. `conduit-web`: `/notes` sayfası ve link.

### Mevcut durum

- Kullanıcının yazı başına bir notu vardır; API bunu yalnızca tek yazının adresinden verir, notları listeleyen endpoint yoktur. `conduit-api:src/conduit/api/articles.py:402`
- Not tablosunda yalnızca kullanıcı, yazı ve metin tutulur; kayıt ya da oluşturulma zamanı yoktur. `conduit-api:src/conduit/models/article_note.py:18`
- Not değiştirilince yalnızca metin güncellenir. `conduit-api:src/conduit/repositories/article_notes.py:17`
- Not yalnızca yayımlanmış yazıya yazılır; silinen yazının notu saklanır ve yazı geri gelince görünür. `AC-article-notes-011`, `AC-article-notes-012`
- Yayımlanmış yazı taslağa çevrilemez. `conduit-api:src/conduit/services/validation.py:238`
- Veri indirme notları zaten içerir. `AC-data-export-029`
- Kişiye özel listeler `/api/user/...` altındadır; örnek `GET /api/user/read-later`. `conduit-api:src/conduit/api/articles.py:130`
- Yazı araması kelimelere ayırır, büyük/küçük harfe bakmaz ve en çok 100 karakter alır. `openspec/specs/article-search/spec.md`
- `Okuma Listesi` sayfasında `Listelerim` linki vardır. `conduit-web:src/ReadingListPage.tsx:16`
- Web'de `/notes` adresi tanımlı değildir; bilinmeyen adres bulunamadı sayfasını açar. `conduit-web:src/App.tsx:286`

### Değişecekler ve eklenecekler

- `conduit-api`: `GET /api/user/notes` (`q`, `limit`, `offset`) ve notun son kaydedilme zamanını tutan alan; var olan notlar bu alanın eklendiği zamanı alır.
- `conduit-web`: `/notes` sayfası, arama kutusu, sayfalama ve `Notlarım` linki.
- Yeni capability: `my-notes`.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
