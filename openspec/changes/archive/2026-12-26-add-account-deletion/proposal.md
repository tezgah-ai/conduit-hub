# Kullanıcı hesabını silebilsin

## Neden

Bazı kullanıcılar hesabını kapatmak istiyor; bugün bunun bir yolu yok.

## Ne değişiyor

Kullanıcı ayarlar sayfasından şifresini girerek hesabını kalıcı olarak silebilir. Hesapla birlikte makaleleri (taslaklar dahil) ve yorumları silinir. Favorileri, takip ilişkileri ve bildirimleri de kalkar.

## Kullanıcı

Hesabını kapatmak isteyen, giriş yapmış kullanıcı.

## Kapsam dışı

- Silinen hesabı geri getirme, bekleme süresi ya da hesabı geçici olarak dondurma.
- Silmeden önce verileri dışa aktarma.
- E-posta ile onay ya da bildirim.
- Başka bir kullanıcının hesabını silme (yönetici işlemi).
- Şifre denemelerine hız sınırı.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: hesap silme endpoint'i.
2. `conduit-web`: ayarlar sayfasında silme formu; API'ye bağımlıdır.

### Mevcut durum

- Kullanıcı için kayıt, giriş, okuma ve güncelleme endpoint'leri var, silme yok: `conduit-api:src/conduit/api/users.py:48`
- Token'ın sahibi olan kullanıcı bulunamazsa cevap 401 `token is invalid` olur: `conduit-api:src/conduit/services/users.py:85`
- Makalelerin yazar bağlantısı kullanıcı silinince kendiliğinden silinmez: `conduit-api:src/conduit/models/article.py:31`
- Yorumlar makale silinince veritabanında silinir, yazar silinince silinmez: `conduit-api:src/conduit/models/comment.py:21`
- Favoriler ve takipler kullanıcıya cascade olmadan bağlıdır: `conduit-api:src/conduit/models/favorite.py:13`, `conduit-api:src/conduit/models/follow.py:13`
- Bildirimler alıcıya ve eylemi yapana cascade olmadan bağlıdır: `conduit-api:src/conduit/models/notification.py:38`
- Ayarlar sayfasında güncelleme formu ve logout butonu var: `conduit-web:src/SettingsPage.tsx:123`

### Değişecekler ve eklenecekler

- Yeni endpoint: `DELETE /api/user`, gövde `{"user": {"password": "..."}}`, başarıda 204.
- Ayarlar sayfasına `input[name="currentPassword"]` alanı ve `Delete Account` butonu eklenir.
- Mevcut endpoint'lerin cevap biçimi değişmez.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
