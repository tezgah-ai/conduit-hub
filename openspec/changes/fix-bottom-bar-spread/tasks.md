## conduit-web

- [ ] 1.1 1100 px altında `İşlemler` çubuğunun tek satır mı, birden çok satır mı olduğunu gerçek yerleşimden belirle (sabit genişlik sınırına bağlama: düğme sayısı oturuma ve yazarlığa göre değişir); ekran genişliği, düğme metni ya da font değişince yeniden belirle, ölçüm olmayan ortamda (jsdom) bugünkü iki satır ölçülerine düş
- [ ] 1.2 `.back-to-top` için `margin-left: auto` yalnızca çubuk satır kırdığında uygulansın; tek satırda `space-around` dağılımı geçerli olsun ve gizli düğmenin yeri korunsun
- [ ] 1.3 Tek satırda `footer` boşluğunu çubuğun gerçek yüksekliğine eşitle; `.article-toast` ve `.section-link-field` çubuğun en çok 32 px üstünde dursun; iki satır, 1100 px ve üstü, editör önizlemesi ve paylaşılan taslak ölçüleri değişmesin
- [ ] 1.4 Unit test'leri yaz: tek ve iki satır durumlarında düğmenin margin'i, `footer` boşluğu, bildirim ve bölüm linki alanının yeri; satır sayısı değişince güncellenmesi
