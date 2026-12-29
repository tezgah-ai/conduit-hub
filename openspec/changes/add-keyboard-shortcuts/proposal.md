# Klavye kısayolları

## Neden

Kullanıcı fareye uzanmadan gezmek istiyor: aramaya gitmek, listede yazıdan yazıya geçmek ve seçtiği yazıyı açmak.

## Ne değişiyor

- `/` arama kutusuna gider; başka bir sayfadaysa önce ana sayfayı açar.
- `j` ve `k` yazı listesinde sonraki ve önceki yazıyı seçer, `Enter` seçili yazıyı açar.
- `?` kısayolların listesini bir pencerede gösterir, `Esc` kapatır.
- Bir kutuya yazı yazarken ve bir onay ya da resim penceresi açıkken kısayollar çalışmaz.

## Kullanıcı

Klavyesi olan herkes: ziyaretçiler ve oturum açmış kullanıcılar.

## Kapsam dışı

- Kısayolları kapatma ya da tuşları değiştirme ayarı.
- Beğenme, listeye ekleme, yeni yazı gibi başka eylemler için kısayol.
- `j` ile sayfalamada sonraki sayfaya geçmek.
- Yazıdan geri dönünce son seçili kartın hatırlanması.
- Kısayolları tanıtan yeni bir buton, menü ya da link.
- Bildirim satırları, yorumlar ve istatistik tablosu gibi yazı kartı olmayan listelerde `j` / `k`.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`. API değişmez.

### Mevcut durum

- Uygulamanın her sayfasında geçerli bir klavye kısayolu yoktur; `/`, `?`, `j` ve `k` tuşlarına uygulama cevap vermez: `conduit-web:src/App.tsx:130`
- Arama kutusu `Makale ara` adlıdır ve en çok 100 karakter alır: `conduit-web:src/SearchBox.tsx:91`
- Arama kutusu ana sayfada vardır, etiket sayfasında yoktur: `conduit-web:src/HomePage.tsx:481`
- Her yazı kartının başlık ve açıklaması tek bir linktir (`.preview-link`); link odaktayken `Enter` yazıyı açar: `conduit-web:src/HomePage.tsx:114`
- Odaktaki linkin görünür bir çerçevesi vardır: `conduit-web:public/styles.css:139`
- Silme onayı ve büyütülmüş resim `<dialog>` penceresidir: `conduit-web:src/AuthorMenu.tsx:127`
- Büyütülmüş resim penceresi `Esc` ile kapanır: `AC-image-zoom-003`

### Değişecekler ve eklenecekler

- Bütün sayfalarda geçerli tek bir tuş dinleyicisi eklenir.
- `Klavye kısayolları` penceresi eklenir.
- Kart seçimi klavye odağıyla yapılır; kartların görünümü ve `Enter` davranışı değişmez.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
