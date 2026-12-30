# Yazarın en sevilen yazıları profilde ayrı görünsün

## Neden

Yeni bir yazar bulan okuyucu nereden başlayacağını bilemiyor. Profildeki liste yeniden eskiye sıralı olduğu için beğenilen yazılar aralarda kayboluyor.

## Ne değişiyor

Profil sayfasının `Makaleler` sekmesine, listenin üstünde ayrı bir `En Sevilen Yazıları` alanı eklenir. Alanda yazarın en çok favorilenen üç yazısı başlık ve favori sayısıyla durur. Yazarın üçten az yayımlanmış yazısı varsa alan hiç görünmez. Taslaklar ve silinen yazılar sayılmaz.

## Kullanıcı

Bir yazarın profiline bakan herkes (oturumsuz ziyaretçi, oturumlu okuyucu ve yazarın kendisi).

## Kapsam dışı

- Üçten fazla yazı göstermek ya da sayıyı seçtirmek.
- Yazarın bu alandaki yazıları elle seçmesi ya da sıralaması.
- Favori dışında bir ölçü (okunma, yorum, tepki) ve tarih aralığı.
- Alanda kapak, açıklama, etiket ya da favori butonu göstermek.
- Ana sayfa, etiket sayfası ve API değişikliği.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`. API gereken listeyi ve toplam sayıyı bugün veriyor.

### Mevcut durum

- Profilin `Makaleler` sekmesi tek bir liste gösterir; en çok favorilenenler için ayrı bir alan yoktur: `conduit-web:src/ProfilePage.tsx:184`
- `GET /api/articles` isteğinde `sort=favorites` makaleleri favori sayısına göre çoktan aza, eşitlikte yeniden eskiye sıralar: `openspec/specs/article-list/spec.md`
- Liste sorgusu taslakları ve silinen makaleleri dışarıda bırakır ve `articlesCount` yalnızca kalanları sayar: `conduit-api:src/conduit/repositories/articles.py:312`
- Web'deki liste isteği `author`, `sort` ve `limit` parametrelerini zaten gönderebilir: `conduit-web:src/api.ts:843`
- Profil listesinde sabit makale en üsttedir: `AC-article-pinning-018`
- Uyarılı yazının etiketi `.article-preview` kartlarında ve `Sıradaki yazı` alanında gösterilir: `openspec/specs/content-warnings/spec.md`

### Değişecekler ve eklenecekler

- `conduit-web`: profil sayfasına `.top-articles` alanı eklenir; `author`, `sort=favorites` ve `limit=3` ile ayrı bir liste isteği yapılır.
- Alan `.article-preview` kartı kullanmaz; alttaki listenin kartları, sırası ve sayfalaması değişmez.
- Yeni capability: `author-top-articles`.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
