## conduit-web

- [ ] 1.1 Kurulu `markdown-it` paketiyle yorumlara özel, makale gösteriminden ayrı bir bileşen ekle: yalnızca link, linkify ve emphasis kuralları (ters eğik çizgi kaçışı dahil) açık, `html` kapalı, satır içi (`renderInline`) çıktı. Resim, başlık, liste, alıntı, kod, üstü çizili, tablo, entity ve autolink kuralları kapalı olsun
- [ ] 1.2 Linkify yalnızca `http://` ve `https://` adreslerini tanısın (`www.`, çıplak alan adı, e-posta, `ftp:`, `//` ve `mailto:` kapalı)
- [ ] 1.3 `[metin](adres)` linklerine makale gövdesindeki güvenli adres kuralını uygula (`conduit-web/src/Markdown.tsx`); güvensiz adreste yalnızca metin kalsın. Linkler makale gövdesindekiler gibi aynı sekmede açılsın
- [ ] 1.4 Yorum ve cevap kartında metni bu bileşenle `.card-text` içinde göster; düzenleme alanı ham metni göstermeye devam etsin
- [ ] 1.5 Uzun link ve uzun kelimenin yorum kartından taşmamasını sağla
- [ ] 1.6 Unit test'ler: biçimler, kapalı yazımlar, güvensiz adresler, ham HTML, ve çok sayıda tekrar eden `**` ile yarım link içeren yorumun sayfayı kilitlememesi
