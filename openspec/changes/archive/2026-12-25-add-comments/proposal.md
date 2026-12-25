# Makale yorumları

## Neden

Okuyucu yazarla makalenin altında konuşur.

## Ne değişiyor

- API'ye `POST /api/articles/:slug/comments`, `GET /api/articles/:slug/comments` ve `DELETE /api/articles/:slug/comments/:id` eklenir.
- Makale sayfasına yorum listesi, oturumlu kullanıcı için yorum formu ve yorum sahibi için silme simgesi eklenir.
- Oturumu olmayan ziyaretçi form yerine giriş ve kayıt linklerini görür.
- Makale silinince yorumları da silinir.

## Kullanıcı

Makaleye yorum yazan giriş yapmış Conduit kullanıcısı ve yorumları okuyan herkes (oturumsuz ziyaretçi dahil).

## Kapsam dışı

- Yorum düzenleme.
- Makale yazarının başkasının yorumunu silmesi ve başka moderasyon işlemleri.
- Yorum sayfalama, yorumlara cevap (iç içe yorum) ve bildirim.
- Yorumda Markdown; yorum düz metin olarak gösterilir.
- Başka kullanıcıların yeni yorumlarının açık sayfaya kendiliğinden gelmesi.
- Profil sayfası; yorumdaki yazar linkinin hedefi bu işte yapılmaz.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: yorum tablosu ve üç endpoint.
2. `conduit-web`: makale sayfasında yorum bölümü; yeni endpoint'lere bağımlıdır.

`conduit-hub` kodu değişmez.

### Mevcut durum

- API'de yorum endpoint'i yoktur; makale router'ında `/articles/{slug}` altında yalnızca okuma, güncelleme ve silme tanımlıdır, yorum adresleri bugün başarılı cevap vermez. conduit-api:src/conduit/api/articles.py:66
- Router'lar arasında yorum router'ı yoktur. conduit-api:src/conduit/main.py:13
- Makale silme yalnızca makale kaydını siler. conduit-api:src/conduit/repositories/articles.py:50
- Token yoksa `is missing`, geçersizse `is invalid` ile 401 döner. conduit-api:src/conduit/services/users.py:78
- Olmayan makale `{"errors": {"article": ["not found"]}}` ile 404 alır. conduit-api:src/conduit/services/articles.py:63
- Zorunlu alanda eksik, `null` ya da boş değer `can't be blank`, string olmayan değer `is invalid` alır. conduit-api:src/conduit/services/validation.py:41
- Makale sayfası başlık, yazar, gövde ve etiketleri gösterir; yorum bölümü yoktur. conduit-web:src/ArticlePage.tsx:58

### Değişecekler ve eklenecekler

- Yorum tablosu ve üç yorum endpoint'i eklenir.
- Makale silme, makalenin yorumlarını da siler; `DELETE /api/articles/:slug` cevabı değişmez.
- Makale sayfasına yorum bölümü eklenir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
