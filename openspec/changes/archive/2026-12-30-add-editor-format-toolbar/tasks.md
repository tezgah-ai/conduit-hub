## conduit-web

- [ ] 1.1 Metin, seçim başlangıcı ve sonu alıp yeni metni ve yeni seçimi veren saf biçimlendirme fonksiyonlarını yaz (kalın, eğik): `*` sayısına göre kalın, eğik ve ikisi birden ayrımı, baş ve sondaki boşluğun dışarıda kalması, seçimsiz kelime ve örnek metin, çok satırda her dolu satırın başlık ve liste işaretinden sonra ayrı sarılması (hepsi sarılıysa kaldırılır). Yalnızca boşluktan oluşan seçimde boşluğu silme; seçim yok say.
- [ ] 1.2 Başlık ve liste fonksiyonlarını yaz: herhangi bir düzeydeki başlık `Başlık` ile kalkar, `* ` ve `+ ` satırları da liste sayılır, sonraki satırın başında biten seçim o satırı kapsamaz.
- [ ] 1.3 Link fonksiyonunu yaz: imleç ya da seçim linkin içindeyse (metin ya da adres) linki metnine döndür; resim yazımının (`![...](...)`) içinde ve çok satırlı seçimde hiçbir şey yapma.
- [ ] 1.4 `EditorPage.tsx`'e gövde alanının üstünde `Biçimlendirme` araç çubuğunu ekle (`type="button"`, kopya seçim beklerken devre dışı); değişikliği tarayıcının geri alma geçmişini koruyacak biçimde uygula (`insertText`, desteklenmeyen ortamda durumu doğrudan güncelle), odağı ve seçimi gövde alanında bırak.
- [ ] 1.5 `styles.css`'te çubuğun yerleşimini yap: butonlar en az 44x44 px, aralarında en az 8 px, dar ekranda alt satıra geçer; açık ve koyu temada okunur.
- [ ] 1.6 Biçimlendirme fonksiyonları (kenar durumlarıyla) ve araç çubuğu için unit test yaz.
