## conduit-api

- [ ] 1.1 Migration ekle: kullanıcıya varsayılanı `true` olan `notify_goal` sütunu ve son `goal` bildiriminin haftasını tutan boş olabilir bir alan
- [ ] 1.2 `goal` türünü bildirim tercihlerine ekle (User cevapları, `PUT /api/user`, veri dışa aktarma)
- [ ] 1.3 Haftalık sayıyı artıran bir okuma sayıyı hedefin altından hedefe çıkarınca, tür açıksa ve bu hafta bildirim oluşmadıysa `goal` bildirimi oluştur (`actor` ve alıcı okuyucu, makalesiz); sayı ve hafta için haftalık hedefin kendi hesabını (`reading_summary.weekly`) kullan
- [ ] 1.4 Aynı kullanıcının aynı anda gelen okumalarında bildirimin ne kaybolmasını ne ikilenmesini sağla (kullanıcı satırını kilitle) ve unit test yaz
- [ ] 1.5 Saati ileri alan unit test yaz: yeni haftada hedefe ulaşınca yeni bildirim oluşur, hafta Türkiye saatiyle Pazartesi döner
- [ ] 1.6 Unit test yaz: geçmişten silip yeniden okuma aynı hafta ikinci bildirim üretmez; tür kapalıyken ulaşıp sonra açan ve yükseltilen hedefe ulaşan kullanıcı bildirim alır; `goal` bildirimi dışa aktarmada `article: null` ile bulunur

## conduit-web

- [ ] 2.1 Bildirim tipine ve tercih tipine `goal` ekle
- [ ] 2.2 `/notifications` sayfasında `goal` öğesini username'siz `Haftalık okuma hedefinize ulaştınız` metni ve `/reading-summary` linkiyle göster
- [ ] 2.3 Ayarlardaki `Bildirimler` bölümüne `Haftalık okuma hedefine ulaşınca` kutusunu en sona ekle
