## conduit-api

- [ ] 1.1 Cevap eklerken makale yazarının `comment` tercihini bir kez oku; `reply` alıcısı ve yorum bildirimi kararlarını bu tek değerden ver. Doğrudan makaleye yazılan yorumun davranışı değişmesin.
- [ ] 1.2 Unit test: yazarın yorumuna cevap sırasında, `comment` tercihi ilk okunduktan hemen sonra ayrı bir transaction'da değiştirilir (açıktan kapalıya ve kapalıdan açığa, `reply` açık). İki durumda da yazara tam bir bildirim oluşur: ilk okunan değer açıksa `comment`, kapalıysa `reply`.
- [ ] 1.3 Unit test: `comment` ve `reply` birlikte kapalıyken (`mention` açık, metinde etiket yok) yazarın yorumuna cevap bildirim oluşturmaz.
