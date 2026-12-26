# Yazar kendi makalesindeki yorumları silebilsin

## Neden

Makalelerin altına spam yorumlar geliyor. Gizleme yorumu yalnızca öteki okurlardan saklıyor; makale yazarı gizli yorumu görmeye devam ediyor ve yorumu kalıcı olarak kaldıramıyor.

## Ne değişiyor

- Makale yazarı, kendi makalesindeki her yorumu (gizli olanlar dahil) API üzerinden silebilir.
- Makale sayfasında yazar, her yorumda silme simgesini görür.
- Yorum sahibi kendi yorumunu eskisi gibi silebilir.

## Kullanıcı

Makalesinin altındaki yorumları temizlemek isteyen makale yazarı.

## Kapsam dışı

- Toplu yorum silme.
- Kullanıcı engelleme ve otomatik spam filtreleme.
- Silinen yorumu geri alma.
- Makale yazarının başkasının yorumunu düzenlemesi.
- Silme öncesi onay penceresi.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: silme yetkisi genişler.
2. `conduit-web`: silme simgesi makale yazarına da gösterilir. API değişikliğine bağlıdır.

### Mevcut durum

- API yorumu yalnızca sahibine sildirir; makale yazarı başkasının yorumunda 403 `{"errors": {"comment": ["forbidden"]}}` alır: `conduit-api:src/conduit/services/comments.py:88`
- Silme isteğinde kontroller kimlik, makale, yorum, sahiplik sırasıyla yapılır: `conduit-api:src/conduit/api/comments.py:107`
- Silme kalıcıdır; yorum satırı veritabanından kaldırılır: `conduit-api:src/conduit/repositories/comments.py:54`
- Yorum bildirimi, yorum silinince veritabanı tarafından silinir: `conduit-api:src/conduit/models/notification.py:44`
- Makale sayfası silme simgesini yalnızca yorum sahibine gösterir: `conduit-web:src/Comments.tsx:233`
- Makale sayfası, makale yazarının kim olduğunu zaten bilir ve `Hide` düğmesini buna göre gösterir: `conduit-web:src/Comments.tsx:215`

### Değişecekler ve eklenecekler

- Makale yazarının başkasının yorumuna gönderdiği `DELETE` isteği bugün 403 alırken bundan sonra 204 alır ve yorum silinir.
- Ne yorumun sahibi ne de makalenin yazarı olan kullanıcı 403 almaya devam eder.
- Makale sayfasında makale yazarı her yorumda silme simgesini görür.

### Etkilenen mevcut acceptance example'ler

- AC-comments-012
- AC-comments-024
- AC-comment-moderation-017

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `AC-comments-012`: bugün makale yazarı başkasının yorumunu silmeyi deneyince 403 alıyor → bu işten sonra 403'ü yalnızca ne yorumun sahibi ne de makalenin yazarı olan kullanıcı alır.
- `AC-comments-024`: bugün makale yazarı başkasının yorumunda silme simgesi görmüyor → bu işten sonra simgeyi görür; simge yalnızca ne yorumun sahibi ne de makalenin yazarı olana gösterilmez.
- `AC-comment-moderation-017`: bugün makale yazarı gizlediği yorumu silemiyor (403) → bu işten sonra silebilir (204).
