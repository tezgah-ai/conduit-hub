# Profile adres ekleme

## Neden

Kullanıcı, okuyanların kendisini başka yerlerde de bulmasını istiyor. Bugün profilde yalnızca avatar, username ve `bio` var.

## Ne değişiyor

- Kullanıcı profiline en çok beş adres ekler. Her adresin bir adı ve bir web adresi vardır.
- Adresler `/settings` sayfasının `Profil` bölümünde eklenir, sıralanır ve silinir; `Ayarları Kaydet` ile kaydedilir.
- Adresler profil sayfasında herkese, adıyla link olarak görünür.
- Bozuk adres ve boş ad reddedilir.
- Veri indirme dosyasına adresler de girer.

## Kullanıcı

Adres ekleyen her üye ve profil sayfasını açan her okuyucu (oturumsuz ziyaretçi dahil).

## Kapsam dışı

- Adreslerin makale sayfasında, yazar satırında, yorumlarda ya da RSS ve JSON feed'de gösterilmesi.
- `http` ve `https` dışındaki adresler (`mailto:`, `tel:` gibi).
- Adresin gerçekten açılıp açılmadığının ya da kullanıcıya ait olduğunun doğrulanması.
- Site adresine göre ikon gösterme.
- Sürükle bırak ile sıralama.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: saklama, doğrulama, `user` ve `profile` cevapları, dışa aktarma.
2. `conduit-web`: ayarlar formu ve profil sayfası.

### Mevcut durum

- `user` cevabında adres listesi yok; `username`, `email`, `bio`, `image`, `hideCovers`, `notificationPreferences` ve `token` döner (`conduit-api:src/conduit/api/users.py:16`).
- `profile` cevabında adres listesi yok (`conduit-api:src/conduit/api/profiles.py:15`).
- `PUT /api/user` tanımadığı alanları atlar; bugün `user.links` gönderen istek, öteki alanlar geçerliyse 200 alır ve `links` yok sayılır (`conduit-api:src/conduit/services/validation.py:263`).
- Yazı kaynaklarında ad ve web adresi doğrulaması zaten var (`conduit-api:src/conduit/services/validation.py:323`, `AC-article-sources-008`).
- Ayarlar formunda avatar adresi, username, `bio`, e-posta, şifre ve kapak tercihi var (`conduit-web:src/SettingsPage.tsx:137`).
- Profil bandında avatar, username, `bio` ve takipçi sayısı gösterilir (`conduit-web:src/ProfilePage.tsx:91`).
- Ayarlar sayfasının `h2` başlıkları sabit bir listedir (`AC-settings-031`).
- Dışa aktarmada `user` nesnesi yalnızca dört alan içerir (`AC-data-export-001`).

### Değişecekler ve eklenecekler

- `PUT /api/user` isteği `user.links` listesini kabul eder ve doğrular; bugün yok sayılan bu alan artık kaydedilir, geçersizse 422 döner.
- `user` ve `profile` cevaplarına `links` alanı eklenir.
- Dışa aktarma cevabına en üst düzeyde `links` alanı eklenir.
- Ayarlar sayfasının `Profil` bölümüne adres satırları, profil bandına adres listesi eklenir. Yeni `h2` bölümü açılmaz.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `Kullanıcı bilgilerini güncelleme`: bugün `PUT /api/user` içindeki `links` alanı yok sayılır → bu işten sonra kaydedilir, geçersizse istek 422 alır.
