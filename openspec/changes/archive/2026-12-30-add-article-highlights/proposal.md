# Yazıdan beğenilen cümleyi saklama

## Neden

Okur beğendiği cümleyi sonra bulamıyor. Cümleyi seçip saklayabilmeli ve yazıyı açınca işaretli görmeli.

## Ne değişiyor

- Yayımlanmış yazının gövdesinde metin seçilince `Sakla` butonu çıkar; saklanan yer işaretlenir.
- Gövdenin altında `Sakladığım cümleler` listesi görünür; her cümle oradan `Kaldır` ile silinir.
- Yazar cümleyi değiştirir ya da çıkarırsa cümle listede `Yazıda artık yok` notuyla kalır.
- Saklananları yalnızca sahibi görür; `Verilerimi İndir` dosyasında da bulunur.

## Kullanıcı

Giriş yapmış okur. Yazar da kendi yazısından cümle saklayabilir.

## Kapsam dışı

- Saklanan bütün cümleleri tek yerde toplayan sayfa ve cümlelerde arama.
- Saklanan cümleyi paylaşma, başkalarının işaretlerini ya da sayısını gösterme.
- Cümleye not ekleme, renk seçme.
- Başlık, açıklama, yorum, anket ve taslak metninden saklama.
- Yazar cümleyi düzelttiğinde yeni hâlini tahmin edip işaretleme.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Önce `conduit-api` (yeni endpoint'ler, tablo, dışa aktarma alanı), sonra `conduit-web`.

### Mevcut durum

- Gövde `.article-content` içinde Markdown'dan HTML olarak çizilir; seçimle ilgili bir işlem yoktur: `conduit-web:src/ArticlePage.tsx:375`
- Gövde HTML'i kaynak metinden üretilip tek parça yazılır; işaretler bu HTML üzerine sonradan eklenmelidir: `conduit-web:src/Markdown.tsx:167`
- Kişisel not yalnızca sahibine döner ve yayımlanmış makaleye bağlıdır: `conduit-api:src/conduit/api/articles.py:426`
- Dışa aktarmada saklanan cümle alanı yoktur: `conduit-api:src/conduit/services/exports.py:17`
- Yazdırmada `.article-main` içinden yalnızca gövde ve adres görünür: `conduit-web:public/styles.css:3717`
- Dar ekranda işlem çubuğu altta sabittir: `conduit-web:public/styles.css:3051`
- API hata mesajları web'de Türkçeye çevrilir; tanınmayan alan `İstek tamamlanamadı` olur: `conduit-web:src/api.ts:191`

### Değişecekler ve eklenecekler

- `/api/articles/:slug/highlights` için `GET`, `POST`, `DELETE .../:id` ve yeni tablo eklenecek.
- Dışa aktarmaya `highlights` alanı eklenecek.
- Makale sayfasına `Sakla` butonu, işaretler ve `Sakladığım cümleler` listesi eklenecek.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
