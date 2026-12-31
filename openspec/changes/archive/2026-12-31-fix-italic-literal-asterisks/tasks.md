## conduit-web

- [ ] 1.1 `src/bodyFormat.ts` içinde `Kalın` ve `Eğik` için biçim işareti olan yıldızları düz yıldızlardan ayır: iki yanı boşluk olan, `\` ile kaçışlı, satır içi kodda kalan ve eşi olmayan yıldız düz yıldızdır; seçim içindeki işaretler birleştirilirken yalnızca eşleşen açılış ve kapanış işaretleri kaldırılsın.
- [ ] 1.2 Seçimin ucunda kalan düz yıldızı ve ona bitişik boşluğu işaretlerin dışında bırak; kaçışlı yıldızı `\` işaretinden ayırma.
- [ ] 1.3 Düz yıldız içeren metinde ikinci basışın yalnızca eklenen işaretleri kaldırmasını sağla (`5 * 3`, `5*3`, `\*yıldız\*`, `2 ** 3`).
- [ ] 1.4 `tests/body-format.test.ts` dosyasına düz yıldız durumları için unit test ekle; mevcut kalın, eğik ve karışık seçim testleri geçmeye devam etsin.
