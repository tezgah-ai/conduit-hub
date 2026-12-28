## conduit-api

- [ ] 1.1 Kullanıcı tablosuna boş olamayan, varsayılanı `false` olan kapak tercihi sütununu yeni bir migration ile ekle; mevcut hesaplar `false` olsun
- [ ] 1.2 `PUT /api/user` doğrulamasına `hideCovers` alanını ekle: yalnızca `true` ve `false` geçerli, `null` dahil başka her değer `is invalid`; gönderilmezse tercih değişmez
- [ ] 1.3 User döndüren cevaplara `hideCovers` alanını, `GET /api/user/export` cevabının en üst düzeyine `hideCovers` alanını ekle
- [ ] 1.4 Doğrulama, saklama, migration ve dışa aktarma için unit test'leri yaz

## conduit-web

- [ ] 2.1 `User` tipine `hideCovers` alanını ekle; ayarlar sayfasının `Profil` bölümündeki formda, `Ayarları Kaydet` butonunun üstüne `Kapakları gizle` onay kutusunu koy (`input[name="hideCovers"]`); yeni bölüm açma
- [ ] 2.2 `hideCovers` alanını yalnızca kullanıcı kutuyu değiştirdiyse gönder; eski açılmış bir form başka cihazda yapılan seçimi ezmesin
- [ ] 2.3 Tercih açıkken `.article-preview` kartlarındaki (manşet dahil) ve makale sayfasının `.banner` alanındaki `.cover` öğelerini yer kaplamayacak biçimde gizle; seçiciyi bu iki yerle sınırla: profil bandındaki desen (`.user-info .cover`) ve editör önizlemesi (`.editor-page .cover`) görünür kalmalı
- [ ] 2.4 Kayıtlı token ile oturum geri yüklenirken kapak çizme: gizleyen kullanıcı kapağı bir an görüp kaybetmesin; oturum doğrulanamazsa kapaklar görünsün
- [ ] 2.5 Onay kutusu, gönderme kuralı, gizleme ve oturum yüklenirkenki durum için unit test'leri yaz
