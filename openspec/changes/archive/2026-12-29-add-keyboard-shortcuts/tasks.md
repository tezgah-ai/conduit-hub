## conduit-web

- [ ] 1.1 Bütün sayfalarda geçerli tek bir `keydown` dinleyicisi ekle. Şu durumlarda hiçbir şey yapma: odak `input`, `textarea`, `select` ya da düzenlenebilir içerikte; `Ctrl`, `Alt` ya da `Meta` basılı (`Shift` serbest); `isComposing` doğru; olay daha önce `preventDefault` edilmiş; açık bir modal `<dialog>` var
- [ ] 1.2 `/`: tarayıcının varsayılan davranışını engelle, `Makale ara` kutusuna odaklan; kutu sayfada yoksa `/` adresine git ve kutu çizilince odaklan
- [ ] 1.3 `j` / `k` (büyük harfleri de): sayfadaki `.preview-link` linklerini DOM sırasıyla al, odağın içinde olduğu karta göre sonraki ya da öncekine odaklan ve görünür alana getir; uçlarda seçimi koru; kart yoksa ya da liste henüz yükleniyorsa bir şey yapma. `Enter` için ayrı işleyici ekleme, linkin kendi davranışı kullanılır
- [ ] 1.4 `?`: `Klavye kısayolları` başlıklı modal `<dialog>` penceresini aç; tuş ve açıklama satırlarını ve `Kapat` butonunu koy; `Esc` ve `Kapat` ile kapat, odağı pencere açılmadan önceki öğeye kaydırmadan döndür
- [ ] 1.5 Pencereyi açık ve koyu temada ve 360 px genişlikte mevcut pencere stillerine uydur
- [ ] 1.6 Unit test'leri yaz: kart seçimi ve uçlar, `select` ve düzenlenebilir içerikte kısayolların çalışmaması, `Ctrl` / `Alt` / `Meta`, açık pencere, büyük harf `J` / `K`, `/` ile ana sayfaya geçiş
