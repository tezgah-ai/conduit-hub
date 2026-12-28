# En çok beğenilen yorum üstte dursun

## Neden

Yorumlar uzadıkça iyi yorumlar aşağıda kayboluyor. Okuyan kişi en çok beğenilen yorumu aramadan görmek istiyor.

## Ne değişiyor

- Makale sayfasında en çok beğenilen yorum, cevaplarıyla birlikte en üstte gösterilir.
- Kalan yorumlar bugünkü sırasıyla (en yeniden eskiye) gelir.
- Hiçbir yorum beğenilmemişse sıra bugünkü gibidir.
- Sıra sayfa açılırken belirlenir; sayfa açıkken beğeni yorumları yerinden oynatmaz.

## Kullanıcı

Makale sayfasında yorumları okuyan herkes (oturumlu ya da oturumsuz).

## Kapsam dışı

- Yorum beğenme, kalp düğmesi ve beğeni sayısı (#371'in işi).
- Bütün yorumları beğeni sayısına göre sıralamak.
- Bir konu içindeki cevapları beğeniye göre sıralamak ya da bir cevabı üst yorumundan ayırıp yukarı taşımak.
- Üstteki yoruma `En beğenilen` gibi bir etiket eklemek.
- Sıralama seçeneği sunmak.
- `GET /api/articles/:slug/comments` cevabının sırasını değiştirmek.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`. Beğeni sayısını yorum cevabında #371'in getirmesi beklenir; bu yüzden #371 önce bitmelidir.

### Mevcut durum

- Web uygulaması üst düzey yorumları API'den gelen sırayla gösterir, her birinin altına cevaplarını eskiden yeniye koyar: `conduit-web:src/Comments.tsx:306`
- Üst yorumu listede olmayan cevap üst düzey yorum gibi gösterilir: `conduit-web:src/Comments.tsx:304`
- API yorumları en yeniden eskiye döndürür: `conduit-api:src/conduit/repositories/comments.py:28`
- Sayfada eklenen yorum listenin en başına konur: `conduit-web:src/Comments.tsx:153`
- Yorumda beğeni bilgisi yoktur: `conduit-api:src/conduit/models/comment.py:15`
- Liste sayfalanmaz, görülebilen bütün yorumlar tek cevapta gelir: `conduit-api:src/conduit/services/comments.py:75`

### Değişecekler ve eklenecekler

- Makale sayfasının yorum listesi: en çok beğenilen üst düzey yorum başa alınır.
- Sayfada yeni eklenen yorum, başa alınmış bir yorum varsa artık en üstte değil onun (ve cevaplarının) hemen altında görünür.
- Başa alınmış yorum yoksa sıra ve yeni yorumun yeri bugünkü gibidir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- Makale sayfasında yorumları gösterme: bugün üst düzey yorumların tümü en yeniden eskiye sıralanır ve yeni eklenen yorum en üste gelir → bu işten sonra en çok beğenilen yorum en üstte durur, kalanlar ve yeni eklenen yorum onun altında en yeniden eskiye gelir.
