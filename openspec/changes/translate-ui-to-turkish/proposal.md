# Site arayüzü Türkçe olsun

## Neden

Sitenin kullanıcıları Türk, arayüz ise İngilizce. Kullanıcılar menüleri, düğmeleri ve mesajları kendi dillerinde görmeli.

## Ne değişiyor

Şifremi unuttum ve şifre yenileme sayfaları dahil, web uygulamasının menüleri, başlıkları, düğmeleri, sekmeleri, placeholder'ları, erişilebilirlik adları, boş liste ve bildirim metinleri, tarihleri ve hata mesajları Türkçe olur. API değişmez; hata mesajlarını web çevirir.

## Kullanıcı

Siteyi kullanan herkes: ziyaretçi, okur ve yazar.

## Kapsam dışı

- Dil seçici ya da çok dil desteği; İngilizce arayüz kalmaz.
- API'nin hata mesajları ve cevap gövdeleri.
- API'nin gönderdiği şifre yenileme e-postasının konusu ve metni; İngilizce kalır.
- Kullanıcıların yazdığı içerik ve etiketler.
- `conduit` marka adı, adresler (`/login`, `/settings` gibi), CSS class'ları ve form alanlarının `name` değerleri.
- Tarayıcının kendi çizdiği parçalar (örneğin tarih-saat seçicisinin biçimi).
- `docs/product/` altındaki belgeler.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`.

### Mevcut durum

- Navbar linkleri İngilizce (`Home`, `Sign in`, `New Article`, `Settings`): `conduit-web:src/Navbar.tsx:16`
- Ana sayfa sekmeleri (`Most Favorited` dahil), slogan ve etiket başlığı İngilizce: `conduit-web:src/HomePage.tsx:273`
- Giriş ve kayıt formunun metinleri İngilizce: `conduit-web:src/AuthPage.tsx:5`
- Editor placeholder'ları ve butonları İngilizce: `conduit-web:src/EditorPage.tsx:168`
- Makale sayfasında okuma süresi `min read`, yorum kilidi düğmeleri `Open Comments` / `Close Comments`: `conduit-web:src/ArticlePage.tsx:130`, `conduit-web:src/ArticlePage.tsx:185`
- Yorum alanı, düğmeleri ve `Comments are closed` metni İngilizce: `conduit-web:src/Comments.tsx:162`
- Hesap silme uyarısı, alanı ve butonu İngilizce: `conduit-web:src/SettingsPage.tsx:146`
- Bildirim cümleleri İngilizce: `conduit-web:src/NotificationsPage.tsx:14`
- Profil sayfasındaki takipçi sayısı `Followers: N` biçiminde: `conduit-web:src/ProfilePage.tsx:70`
- Sabitleme düğmesi `Pin Article` / `Unpin Article`, kart etiketi `Pinned`: `conduit-web:src/ArticlePage.tsx:174`, `conduit-web:src/HomePage.tsx:71`
- Link kopyalama butonu `Copy Link` / `Link Copied`, elle kopyalama alanının adı `Article link`: `conduit-web:src/CopyLinkButton.tsx:34`
- Arama kutusunun placeholder'ı ve erişilebilirlik adı `Search articles`: `conduit-web:src/SearchBox.tsx:50`
- Uzun arama metninde API `q` alanı için İngilizce hata döndürüyor: `conduit-api:src/conduit/services/validation.py:111`
- Giriş sayfasındaki `Forgot password?` linki ve şifre yenilendi mesajı İngilizce: `conduit-web:src/AuthPage.tsx:93`, `conduit-web:src/AuthPage.tsx:66`
- Şifremi unuttum ve şifre yenileme sayfalarının başlık, placeholder, buton ve bilgi metinleri İngilizce: `conduit-web:src/PasswordPages.tsx:72`
- Geçersiz ya da eksik yenileme token'ı bugün `token is invalid` / `token can't be blank` olarak görünüyor: `conduit-api:src/conduit/services/password_resets.py:41`, AC-password-reset-017
- Yenileme e-postası İngilizce: `conduit-api:src/conduit/services/password_resets.py:34`
- Tarihler `en-US` biçiminde: `conduit-web:src/format.ts:2`
- Sayfanın dili `en`: `conduit-web:index.html:2`
- Hata mesajı API'nin alan adı ve İngilizce mesajı birleştirilerek gösteriliyor: `conduit-web:src/api.ts:103`
- API hata mesajları İngilizce üretiliyor: `conduit-api:src/conduit/services/validation.py:11`
- Genel istek hatası ve footer'daki sürüm hatası zaten Türkçe: `conduit-web:src/api.ts:16`, `conduit-web:src/App.tsx:128`

### Değişecekler ve eklenecekler

- Web'deki bütün sabit İngilizce metinler Türkçe karşılıklarıyla değişir; mevcut davranış değişir.
- Tarihler `15 Ocak 2026` biçiminde görünür.
- Web'e hata mesajı çevirisi eklenir; tanınmayan mesaj `İstek tamamlanamadı` olur.
- Yeni `localization` capability'si eklenir.

### Etkilenen mevcut acceptance example'ler

- AC-account-deletion-013
- AC-account-deletion-014
- AC-account-deletion-015
- AC-article-link-copy-001
- AC-article-link-copy-002
- AC-article-link-copy-003
- AC-article-link-copy-004
- AC-article-link-copy-005
- AC-article-link-copy-006
- AC-article-pinning-014
- AC-article-pinning-015
- AC-article-pinning-016
- AC-article-pinning-017
- AC-article-pinning-018
- AC-article-pinning-019
- AC-article-search-011
- AC-article-search-015
- AC-article-search-016
- AC-article-list-017
- AC-article-list-033
- AC-articles-025
- AC-articles-026
- AC-articles-028
- AC-articles-030
- AC-articles-032
- AC-articles-036
- AC-articles-040
- AC-articles-041
- AC-articles-042
- AC-articles-043
- AC-articles-044
- AC-articles-045
- AC-articles-046
- AC-articles-053
- AC-articles-054
- AC-articles-055
- AC-articles-056
- AC-articles-057
- AC-articles-068
- AC-auth-019
- AC-auth-020
- AC-auth-021
- AC-auth-022
- AC-auth-023
- AC-auth-024
- AC-auth-025
- AC-auth-027
- AC-comment-profanity-006
- AC-comment-moderation-018
- AC-comment-moderation-019
- AC-comment-moderation-020
- AC-comment-moderation-021
- AC-comment-moderation-022
- AC-comments-021
- AC-comments-022
- AC-comments-025
- AC-comments-039
- AC-comments-040
- AC-comments-041
- AC-comments-042
- AC-comments-043
- AC-comments-058
- AC-comments-059
- AC-comments-060
- AC-comments-061
- AC-comments-062
- AC-drafts-035
- AC-drafts-036
- AC-drafts-037
- AC-drafts-038
- AC-drafts-039
- AC-drafts-040
- AC-drafts-041
- AC-drafts-042
- AC-drafts-043
- AC-drafts-044
- AC-drafts-046
- AC-favorites-027
- AC-favorites-028
- AC-favorites-029
- AC-favorites-030
- AC-favorites-031
- AC-favorites-033
- AC-feed-013
- AC-feed-014
- AC-feed-015
- AC-feed-016
- AC-feed-017
- AC-feed-018
- AC-feed-020
- AC-feed-023
- AC-notifications-024
- AC-notifications-025
- AC-notifications-026
- AC-notifications-027
- AC-notifications-028
- AC-password-reset-014
- AC-password-reset-015
- AC-password-reset-016
- AC-password-reset-017
- AC-password-reset-018
- AC-profiles-019
- AC-profiles-022
- AC-profiles-026
- AC-profiles-027
- AC-profiles-028
- AC-profiles-029
- AC-profiles-030
- AC-profiles-031
- AC-profiles-032
- AC-profiles-033
- AC-profiles-034
- AC-profiles-041
- AC-profiles-042
- AC-profiles-043
- AC-profiles-044
- AC-scheduled-publishing-018
- AC-scheduled-publishing-019
- AC-scheduled-publishing-020
- AC-scheduled-publishing-021
- AC-scheduled-publishing-022
- AC-scheduled-publishing-023
- AC-scheduled-publishing-024
- AC-scheduled-publishing-025
- AC-scheduled-publishing-026
- AC-settings-015
- AC-settings-016
- AC-settings-017
- AC-settings-018
- AC-settings-019
- AC-settings-020
- AC-settings-021

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `AC-account-deletion-013`: bugün `Delete Account`, `Sign in` → bu işten sonra `Hesabı Sil`, `Giriş Yap`
- `AC-account-deletion-014`: bugün `password is invalid` → bu işten sonra `Şifre geçersiz`
- `AC-account-deletion-015`: bugün `password can't be blank` → bu işten sonra `Şifre boş bırakılamaz`
- `AC-article-link-copy-001`: bugün buton `Copy Link` → bu işten sonra `Linki Kopyala`
- `AC-article-link-copy-002`: bugün buton `Copy Link` → bu işten sonra `Linki Kopyala`
- `AC-article-link-copy-003`: bugün buton `Copy Link` → bu işten sonra `Linki Kopyala`
- `AC-article-link-copy-004`: bugün buton `Copy Link` → bu işten sonra `Linki Kopyala`
- `AC-article-link-copy-005`: bugün `Copy Link`, `Link Copied` → bu işten sonra `Linki Kopyala`, `Link Kopyalandı`
- `AC-article-link-copy-006`: bugün aranan `Copy Link` → bu işten sonra `Linki Kopyala`
- `AC-article-pinning-014`: bugün `Pin Article`, `Unpin Article` → bu işten sonra `Makaleyi Sabitle`, `Sabitlemeyi Kaldır`
- `AC-article-pinning-015`: bugün `Unpin Article`, `Pin Article` → bu işten sonra `Sabitlemeyi Kaldır`, `Makaleyi Sabitle`
- `AC-article-pinning-016`: bugün aranan `Pin Article` ve `Unpin Article` → bu işten sonra `Makaleyi Sabitle` ve `Sabitlemeyi Kaldır`
- `AC-article-pinning-017`: bugün düğme `Pin Article` → bu işten sonra `Makaleyi Sabitle`
- `AC-article-pinning-018`: bugün kart etiketi `Pinned` → bu işten sonra `Sabitlendi`
- `AC-article-pinning-019`: bugün aranan `Pinned` → bu işten sonra `Sabitlendi`
- `AC-article-search-011`: bugün etkin link `Global Feed` → bu işten sonra `Genel Akış`
- `AC-article-search-015`: bugün etkin link `Global Feed` → bu işten sonra `Genel Akış`
- `AC-article-search-016`: bugün link `Global Feed` → bu işten sonra `Genel Akış`
- `AC-article-list-017`: bugün etkin sekme `Global Feed` → bu işten sonra `Genel Akış`
- `AC-article-list-033`: bugün `Most Favorited`, `Global Feed` → bu işten sonra `En Beğenilenler`, `Genel Akış`
- `AC-articles-025`: bugün buton `Publish Article` → bu işten sonra `Makaleyi Yayımla`
- `AC-articles-026`: bugün buton `Publish Article` → bu işten sonra `Makaleyi Yayımla`
- `AC-articles-028`: bugün `title can't be blank` gibi İngilizce hatalar → bu işten sonra `Başlık boş bırakılamaz` gibi Türkçe hatalar
- `AC-articles-030`: bugün buton `Publish Article` → bu işten sonra `Makaleyi Yayımla`
- `AC-articles-032`: bugün `Article not found` → bu işten sonra `Makale bulunamadı`
- `AC-articles-036`: bugün link `New Article` → bu işten sonra `Yeni Makale`
- `AC-articles-040`: bugün `Article not found` → bu işten sonra `Makale bulunamadı`
- `AC-articles-041`: bugün link `Edit Article` → bu işten sonra `Makaleyi Düzenle`
- `AC-articles-042`: bugün buton `Delete Article` → bu işten sonra `Makaleyi Sil`
- `AC-articles-043`: bugün aranan `Edit Article` ve `Delete Article` → bu işten sonra `Makaleyi Düzenle` ve `Makaleyi Sil`
- `AC-articles-044`: bugün aranan `Edit Article` ve `Delete Article` → bu işten sonra `Makaleyi Düzenle` ve `Makaleyi Sil`
- `AC-articles-045`: bugün link `Home` → bu işten sonra `Ana Sayfa`
- `AC-articles-046`: bugün link `Home` → bu işten sonra `Ana Sayfa`
- `AC-articles-053`: bugün `3 min read` → bu işten sonra `3 dk okuma`
- `AC-articles-054`: bugün `1 min read` → bu işten sonra `1 dk okuma`
- `AC-articles-055`: bugün `2 min read` → bu işten sonra `2 dk okuma`
- `AC-articles-056`: bugün `1 min read` → bu işten sonra `1 dk okuma`
- `AC-articles-057`: bugün `1 min read` → bu işten sonra `1 dk okuma`
- `AC-articles-068`: bugün buton `Publish Article` → bu işten sonra `Makaleyi Yayımla`
- `AC-auth-019`: bugün buton `Sign up` → bu işten sonra `Kayıt Ol`
- `AC-auth-020`: bugün buton `Sign in` → bu işten sonra `Giriş Yap`
- `AC-auth-021`: bugün `email has already been taken` → bu işten sonra `E-posta zaten kullanılıyor`
- `AC-auth-022`: bugün `username can't be blank` gibi İngilizce hatalar → bu işten sonra `Kullanıcı adı boş bırakılamaz` gibi Türkçe hatalar
- `AC-auth-023`: bugün `credentials invalid` → bu işten sonra `E-posta ya da şifre hatalı`
- `AC-auth-024`: bugün `Home`, `Sign in`, `Sign up` → bu işten sonra `Ana Sayfa`, `Giriş Yap`, `Kayıt Ol`
- `AC-auth-025`: bugün aranan `Sign in` ve `Sign up` → bu işten sonra `Giriş Yap` ve `Kayıt Ol`
- `AC-auth-027`: bugün link `Sign in` → bu işten sonra `Giriş Yap`
- `AC-comment-profanity-006`: bugün `Post Comment`, `body contains profanity` → bu işten sonra `Yorum Gönder`, `Metin küfür içeriyor`
- `AC-comment-moderation-018`: bugün `Hide`, `Hidden`, `Unhide` → bu işten sonra `Gizle`, `Gizli`, `Göster`
- `AC-comment-moderation-019`: bugün `Unhide`, `Hidden`, `Hide` → bu işten sonra `Göster`, `Gizli`, `Gizle`
- `AC-comment-moderation-020`: bugün `Hidden` yazısı → bu işten sonra `Gizli`
- `AC-comment-moderation-021`: bugün aranan `Hide` ve `Unhide` → bu işten sonra `Gizle` ve `Göster`
- `AC-comment-moderation-022`: bugün `comment not found` → bu işten sonra `Yorum bulunamadı`
- `AC-comments-021`: bugün buton `Post Comment` → bu işten sonra `Yorum Gönder`
- `AC-comments-022`: bugün `body can't be blank` → bu işten sonra `Metin boş bırakılamaz`
- `AC-comments-025`: bugün placeholder `Write a comment...` → bu işten sonra `Yorum yazın...`
- `AC-comments-039`: bugün düğme `Edit` → bu işten sonra `Düzenle`
- `AC-comments-040`: bugün `Edit`, `Save`, `Edited` → bu işten sonra `Düzenle`, `Kaydet`, `Düzenlendi`
- `AC-comments-041`: bugün `Edit`, `Cancel`, `Edited` → bu işten sonra `Düzenle`, `Vazgeç`, `Düzenlendi`
- `AC-comments-042`: bugün `body can't be blank` → bu işten sonra `Metin boş bırakılamaz`
- `AC-comments-043`: bugün `Edited` → bu işten sonra `Düzenlendi`
- `AC-comments-058`: bugün `Close Comments`, `Open Comments`, `Comments are closed` → bu işten sonra `Yorumları Kapat`, `Yorumları Aç`, `Yorumlar kapalı`
- `AC-comments-059`: bugün `Open Comments`, `Comments are closed` → bu işten sonra `Yorumları Aç`, `Yorumlar kapalı`
- `AC-comments-060`: bugün aranan `Close Comments` ve `Open Comments` → bu işten sonra `Yorumları Kapat` ve `Yorumları Aç`
- `AC-comments-061`: bugün `Comments are closed` → bu işten sonra `Yorumlar kapalı`
- `AC-comments-062`: bugün `Post Comment`, `comments closed` → bu işten sonra `Yorum Gönder`, `Yorumlar kapalı`
- `AC-drafts-035`: bugün `Save Draft`, `Draft` → bu işten sonra `Taslak Kaydet`, `Taslak`
- `AC-drafts-036`: bugün buton `Save Draft` → bu işten sonra `Taslak Kaydet`
- `AC-drafts-037`: bugün buton `Publish Article` → bu işten sonra `Makaleyi Yayımla`
- `AC-drafts-038`: bugün `Publish Article`, `Save Draft` → bu işten sonra `Makaleyi Yayımla`, `Taslak Kaydet`
- `AC-drafts-039`: bugün `title can't be blank` → bu işten sonra `Başlık boş bırakılamaz`
- `AC-drafts-040`: bugün `Draft`, `Write a comment...`, `Favorite Article` → bu işten sonra `Taslak`, `Yorum yazın...`, `Favorilere Ekle`
- `AC-drafts-041`: bugün `Article not found` → bu işten sonra `Makale bulunamadı`
- `AC-drafts-042`: bugün aranan `Draft` → bu işten sonra `Taslak`
- `AC-drafts-043`: bugün sekme `Drafts` → bu işten sonra `Taslaklar`
- `AC-drafts-044`: bugün aranan `Drafts` → bu işten sonra `Taslaklar`
- `AC-drafts-046`: bugün sekme `Drafts` → bu işten sonra `Taslaklar`
- `AC-favorites-027`: bugün `Favorite Article` / `Unfavorite Article` → bu işten sonra `Favorilere Ekle` / `Favorilerden Çıkar`
- `AC-favorites-028`: bugün `Unfavorite Article` / `Favorite Article` → bu işten sonra `Favorilerden Çıkar` / `Favorilere Ekle`
- `AC-favorites-029`: bugün düğme `Favorite Article` → bu işten sonra `Favorilere Ekle`
- `AC-favorites-030`: bugün aranan `Favorite Article` ve `Unfavorite Article` → bu işten sonra `Favorilere Ekle` ve `Favorilerden Çıkar`
- `AC-favorites-031`: bugün `Favorited Articles`, `My Articles` → bu işten sonra `Favori Makaleler`, `Makaleler`
- `AC-favorites-033`: bugün `Profile not found` → bu işten sonra `Profil bulunamadı`
- `AC-feed-013`: bugün `Your Feed`, `Global Feed` → bu işten sonra `Akışım`, `Genel Akış`
- `AC-feed-014`: bugün aranan `Your Feed` → bu işten sonra `Akışım`
- `AC-feed-015`: bugün `Your Feed`, `Global Feed` → bu işten sonra `Akışım`, `Genel Akış`
- `AC-feed-016`: bugün link `Global Feed` → bu işten sonra `Genel Akış`
- `AC-feed-017`: bugün link `Your Feed` → bu işten sonra `Akışım`
- `AC-feed-018`: bugün link `Your Feed` → bu işten sonra `Akışım`
- `AC-feed-020`: bugün `/?feed=following&page=2` adresinde etkin link `Your Feed` → bu işten sonra `Akışım`
- `AC-feed-023`: bugün `Global Feed`, `Your Feed` → bu işten sonra `Genel Akış`, `Akışım`
- `AC-notifications-024`: bugün link `Notifications` → bu işten sonra `Bildirimler`
- `AC-notifications-025`: bugün link `Notifications` → bu işten sonra `Bildirimler`
- `AC-notifications-026`: bugün link `Home` → bu işten sonra `Ana Sayfa`
- `AC-notifications-027`: bugün aranan `Notifications` → bu işten sonra `Bildirimler`
- `AC-notifications-028`: bugün İngilizce bildirim cümleleri → bu işten sonra Türkçe cümleler
- `AC-password-reset-014`: bugün `Forgot password?`, `Send reset link` → bu işten sonra `Şifremi unuttum`, `Yenileme bağlantısı gönder`
- `AC-password-reset-015`: bugün `Send reset link`, `If an account exists for that email, we sent a reset link.` → bu işten sonra `Yenileme bağlantısı gönder`, `Bu e-postaya ait bir hesap varsa yenileme bağlantısı gönderdik.`
- `AC-password-reset-016`: bugün `Reset password`, `Your password has been reset. Sign in with your new password.` → bu işten sonra `Şifreyi yenile`, `Şifreniz yenilendi. Yeni şifrenizle giriş yapın.`
- `AC-password-reset-017`: bugün `token is invalid` → bu işten sonra `Şifre yenileme bağlantısı geçersiz ya da süresi dolmuş`
- `AC-password-reset-018`: bugün `email can't be blank` → bu işten sonra `E-posta boş bırakılamaz`
- `AC-profiles-019`: bugün sekme `My Articles` → bu işten sonra `Makaleler`
- `AC-profiles-022`: bugün `Profile not found` → bu işten sonra `Profil bulunamadı`
- `AC-profiles-026`: bugün `Follow <yazar>` → bu işten sonra `Takip et: <yazar>`
- `AC-profiles-027`: bugün `Unfollow <yazar>` → bu işten sonra `Takibi bırak: <yazar>`
- `AC-profiles-028`: bugün `Follow <yazar>` → bu işten sonra `Takip et: <yazar>`
- `AC-profiles-029`: bugün `Edit Profile Settings`, `Follow` → bu işten sonra `Profil Ayarlarını Düzenle`, `Takip et:`
- `AC-profiles-030`: bugün `Follow <yazar>` → bu işten sonra `Takip et: <yazar>`
- `AC-profiles-031`: bugün `Follow` / `Unfollow` → bu işten sonra `Takip et:` / `Takibi bırak:`
- `AC-profiles-032`: bugün `Unfollow` / `Follow` → bu işten sonra `Takibi bırak:` / `Takip et:`
- `AC-profiles-033`: bugün `Follow <yazar>` → bu işten sonra `Takip et: <yazar>`
- `AC-profiles-034`: bugün aranan `Follow` → bu işten sonra `Takip et:`
- `AC-profiles-041`: bugün `Followers: 2` → bu işten sonra `Takipçi: 2`
- `AC-profiles-042`: bugün `Followers: 0` → bu işten sonra `Takipçi: 0`
- `AC-profiles-043`: bugün `Follow <yazar>`, `Followers: 1` → bu işten sonra `Takip et: <yazar>`, `Takipçi: 1`
- `AC-profiles-044`: bugün `Unfollow <yazar>`, `Followers: 0` → bu işten sonra `Takibi bırak: <yazar>`, `Takipçi: 0`
- `AC-scheduled-publishing-018`: bugün düğme `Schedule Article` → bu işten sonra `Makaleyi Zamanla`
- `AC-scheduled-publishing-019`: bugün `publishAt is invalid` → bu işten sonra `Yayın zamanı geçersiz`
- `AC-scheduled-publishing-020`: bugün `publishAt is invalid` → bu işten sonra `Yayın zamanı geçersiz`
- `AC-scheduled-publishing-021`: bugün düğme `Save Draft` → bu işten sonra `Taslak Kaydet`
- `AC-scheduled-publishing-022`: bugün düğme `Save Draft` → bu işten sonra `Taslak Kaydet`
- `AC-scheduled-publishing-023`: bugün buton `Publish Article` → bu işten sonra `Makaleyi Yayımla`
- `AC-scheduled-publishing-024`: bugün `Publish Article`, `Schedule Article` → bu işten sonra `Makaleyi Yayımla`, `Makaleyi Zamanla`
- `AC-scheduled-publishing-025`: bugün `Scheduled for <zaman>` → bu işten sonra `Zamanlandı: <zaman>`
- `AC-scheduled-publishing-026`: bugün `Scheduled for <zaman>` → bu işten sonra `Zamanlandı: <zaman>`
- `AC-settings-015`: bugün buton `Update Settings` → bu işten sonra `Ayarları Kaydet`
- `AC-settings-016`: bugün buton `Update Settings` → bu işten sonra `Ayarları Kaydet`
- `AC-settings-017`: bugün buton `Update Settings` → bu işten sonra `Ayarları Kaydet`
- `AC-settings-018`: bugün `username has already been taken` → bu işten sonra `Kullanıcı adı zaten kullanılıyor`
- `AC-settings-019`: bugün buton `Update Settings` → bu işten sonra `Ayarları Kaydet`
- `AC-settings-020`: bugün link `Settings` → bu işten sonra `Ayarlar`
- `AC-settings-021`: bugün `Or click here to logout` → bu işten sonra `Çıkış Yap`
