## conduit-api

- [ ] 1.1 `markdown-it-py` paketiyle yorum metninin ekranda okunan halini çıkar: web'deki yorum gösterimiyle aynı satır içi kurallar (link, emphasis, ters eğik çizgi kaçışı), `html`, resim, entity, autolink ve code kapalı; güvensiz adresli link dahil her linkte yalnızca link metni kalsın; satır sonu kelimeleri ayırsın
- [ ] 1.2 Küfür kontrolünü (`conduit-api/src/conduit/services/profanity.py`) hem bugünkü gibi yazılan metinde hem de okunan halden `*` ve `_` çıkarılmış metinde yap; biri küfür bulursa reddet. Saklanan metin değişmesin
- [ ] 1.3 Unit test'ler: araya konan `*`, `__`, `\*`, `\_`, link yazımıyla bölünen küfür, bugün reddedilen metinlerin hâlâ reddedilmesi, `f*ck` ve `s.h.i.t` gibi bugün kabul edilenlerin kabulü, çok sayıda tekrar eden `**`, `[` ve yarım link içeren uzun yorumun isteği kilitlememesi ve sunucu hatası vermemesi

## conduit-web

- [ ] 2.1 Kurulu `markdown-it` paketiyle yorumlara özel, makale gösteriminden ayrı bir bileşen ekle: yalnızca link, linkify ve emphasis kuralları (ters eğik çizgi kaçışı dahil) açık, `html` kapalı, satır içi (`renderInline`) çıktı. Resim, başlık, liste, alıntı, kod, üstü çizili, tablo, entity ve autolink kuralları kapalı olsun
- [ ] 2.2 Linkify yalnızca `http://` ve `https://` adreslerini tanısın (`www.`, çıplak alan adı, e-posta, `ftp:`, `//` ve `mailto:` kapalı); link metni adresin yazıldığı hali olsun (percent-encoding ve punycode çözülmesin)
- [ ] 2.3 `[metin](adres)` linklerine makale gövdesindeki güvenli adres kuralını uygula (`conduit-web/src/Markdown.tsx`); güvensiz adreste yalnızca metin kalsın. Linkler makale gövdesindekiler gibi aynı sekmede açılsın
- [ ] 2.4 Yorum ve cevap kartında metni bu bileşenle `.card-text` içinde göster; düzenleme alanı ham metni göstermeye devam etsin
- [ ] 2.5 Uzun link ve uzun kelimenin yorum kartından taşmamasını sağla
- [ ] 2.6 Unit test'ler: biçimler, kapalı yazımlar, güvensiz adresler, ham HTML, ve çok sayıda tekrar eden `**` ile yarım link içeren yorumun sayfayı kilitlememesi
