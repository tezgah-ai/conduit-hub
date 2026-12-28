# Hesap ve yorum silinirken gelen istekler sunucu hatası vermesin

## Neden

Aynı anda yapılan bir silme, kullanıcıya 500 gösterebiliyor ya da yarım veri döndürebiliyor. İki durum bildirildi: yazar yorumu gizlerken yorumun silinmesi ve kullanıcı verilerini dışa aktarırken hesabının silinmesi.

## Ne değişiyor

- Yorum gizlenirken ya da yeniden açılırken silinirse cevap 500 olmaz: istek silmeden önce tamamlandıysa 200, değilse yorum yokmuş gibi 404 döner.
- Dışa aktarma sürerken hesap silinirse oturum yokmuş gibi 401 döner. 200 yalnızca veriler eksiksiz okunduysa döner.
- Silme istekleri bugünkü gibi çalışır, kayıtlar bozulmaz.

## Kullanıcı

Makalesindeki yorumları yöneten yazar ve verilerini dışa aktaran kullanıcı.

## Kapsam dışı

- Yorum düzenleme, beğenme, cevaplama ve listeleme gibi öteki istekler.
- Liste okumalarında aynı anda silinen hesap (`#114/1`) ve makale güncellenirken silinen hesap (`#128/2`).
- Web arayüzünde yeni metin ya da davranış.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

- `conduit-api`

### Mevcut durum

Aşağıdakiler kod okunarak çıkarıldı, çalıştırılmadı.

- Gizleme ve açma yorumu kilitlemeden okur, değiştirir ve commit eder: `conduit-api:src/conduit/services/comments.py:160`.
- Yorum router'ı, silinen satıra yazan ya da onu yeniden okuyan isteği bir kez baştan çalıştırır; yorumun kendisi silinirse ikinci çalışma 404 verir: `conduit-api:src/conduit/api/comments.py:13`, `conduit-api:src/conduit/core/retry.py:23`.
- Cevap hazırlanırken yorum commit sonrası yeniden okunur, araya bir takip sorgusu girer, yazar ondan sonra okunur: `conduit-api:src/conduit/api/comments.py:34`.
- Yorum sahibinin hesabı bu arada silinirse yazar boş kalır ve cevap 500 olur: `conduit-api:src/conduit/api/formats.py:15`.
- Dışa aktarma endpoint'inin router'ı da isteği baştan çalıştırır; commit sonrası silinmiş kullanıcıyı yeniden okuyan istek 401 alır: `conduit-api:src/conduit/api/users.py:13`, `conduit-api:src/conduit/services/exports.py:45`.
- Commit olmayan dışa aktarmada hesabın silindiği fark edilmez: kalan sorgular boş döner ve cevap yarım veriyle 200 olabilir: `conduit-api:src/conduit/services/exports.py:46`.
- Mevcut unit test, dışa aktaran hesabını silerken hem 200 hem 401 cevabını kabul eder: `conduit-api:tests/test_data_export_concurrency.py:172`.

### Değişecekler ve eklenecekler

- Gizleme ve açma cevabı, yorum ya da yazarı silinmişken de sunucu hatası vermeden üretilir.
- Dışa aktarma, veriler okunduktan sonra hesabın hâlâ var olduğunu denetler. Bugün yarım veriyle 200 dönebilen istek 401 döner.
- İki durum için eşzamanlılık unit test'leri eklenir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- Dışa aktarma yalnızca sahibine aittir: bugün hesap dışa aktarma sürerken silinirse cevap yarım veriyle 200 olabiliyor → bu işten sonra 401 olur.

## Kapsanan bulgular

- `#109/1`: gizleme ile silme yarışı.
- `#241/4`: dışa aktarma ile hesap silme yarışı.

## Agent'ın kararları

- Silme, istek tamamlandıktan sonra gerçekleşmiş sayılabiliyorsa 200 kabul edilir (`AC-comment-moderation-023`, `AC-data-export-023`); gerekçe: iki istek aynı anda geldiğinde hangisinin önce olduğu belli değildir.
- Dışa aktarma sürerken hesap silinirse yarım dosya yerine 401 döner (`AC-data-export-023`); gerekçe: issue "oturum yokmuş gibi" diyor.
- Yorum sahibinin hesabının silinmesi de "yorum silinirse" durumuna dahildir (`AC-comment-moderation-024`); gerekçe: hesap silme yorumu da siler.
- Yeniden açma (`DELETE .../hide`) gizleme ile aynı kurala uyar (`AC-comment-moderation-023`); gerekçe: aynı işlemin ters yönüdür.
