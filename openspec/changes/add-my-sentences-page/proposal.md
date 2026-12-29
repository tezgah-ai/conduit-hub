# Sakladığım cümleleri göreyim

## Neden

Okuyucu yazılarda sakladığı cümleleri yazıları tek tek açmadan görmek, aramak ve cümleden yazıya dönmek istiyor.

## Ne değişiyor

- Yalnızca sahibinin okuyabildiği `/sentences` sayfası (`Cümlelerim`) eklenir. Cümleler, en son saklanan üstte, sayfa başına 20 tane listelenir.
- Her satırda cümlenin tamamı, yazının başlığı ve yazarın adı görünür. Cümleye ya da başlığa tıklayınca yazı açılır.
- Sayfadaki `Cümlelerde ara` kutusu saklanan cümlelerin metninde arar.
- `Okuma Listesi` sayfasına `Listelerim` ve `Notlarım` linklerinin yanında `Cümlelerim` linki eklenir.
- API'ye `GET /api/user/sentences` endpoint'i eklenir.

## Kullanıcı

Giriş yapmış ve yazılarda cümle saklayan okuyucu.

## Kapsam dışı

- Cümle saklama, kaldırma ve yazıda işaretli gösterme; bunlar #567'nin işidir.
- `/sentences` sayfasından cümle kaldırma ya da düzeltme.
- Yazı açılınca cümlenin bulunduğu yere kaydırma.
- Yazı başlığında, gövdesinde ya da yazar adında arama.
- Sıralama seçimi, yazıya göre gruplama, tarih ya da yazar süzgeci.
- Navbar'a ve alt menüye yeni link.
- Veri indirme ve hesap silmenin davranışını değiştirmek.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: saklanan cümleleri listeleme ve arama endpoint'i.
2. `conduit-web`: `/sentences` sayfası ve link.

### Mevcut durum

- Üründe cümle saklama henüz yoktur; kaydı ve saklama/kaldırma davranışını #567 ekleyecektir. [tahmin]
- Benzer kişisel liste `GET /api/user/notes` adresindedir. `conduit-api:src/conduit/api/articles.py:146`
- Notlar sayfası aramayı ve sayfa numarasını adreste tutar, sayfalar. `conduit-web:src/NotesPage.tsx:58`
- Not araması kelimelere ayırır, büyük/küçük harfe bakmaz ve en çok 100 karakter alır. `AC-my-notes-009`, `AC-my-notes-012`
- Silinen yazının notu listede görünmez, yazı geri gelince görünür. `AC-my-notes-008`
- `Okuma Listesi` sayfasında `Listelerim` ve `Notlarım` linkleri vardır. `conduit-web:src/ReadingListPage.tsx:16`

### Değişecekler ve eklenecekler

- `conduit-api`: `GET /api/user/sentences` (`q`, `limit`, `offset`).
- `conduit-web`: `/sentences` sayfası, arama kutusu, sayfalama ve `Cümlelerim` linki.
- Yeni capability: `my-sentences`.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
