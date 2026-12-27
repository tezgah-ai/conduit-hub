# auth-pages Specification

## Purpose

Giriş, kayıt, `Şifremi unuttum` ve `Şifre yenileme` sayfalarının `docs/design` tasarımının form parçalarına göre yerleşimini tanımlar.

## Requirements

### Requirement: Dar ve ortalanmış form kolonu
`/login`, `/register`, `/forgot-password` ve `/reset-password` sayfalarının içeriği en çok 420 px genişliğinde, ortalanmış bir kolonda durmalıdır (SHALL). Başlık, linkler, iletiler ve form kolonun soluna yaslanmalı, başlık 800 kalınlıkta olmalıdır (MUST). Dar ekranda iki yanda en az 16 px boşluk kalmalıdır (MUST).

#### Scenario: AC-auth-pages-001 Geniş ekranda giriş sayfası
- **GIVEN** oturumsuz ziyaretçinin penceresi 1280x720'dir
- **WHEN** `/login` adresini açar
- **THEN** `input[name="email"]` alanının genişliği en çok 420 px'tir
- **AND** alanın sol ve sağ tarafında kalan boşluklar arasındaki fark en çok 2 px'tir
- **AND** `Giriş Yap` başlığının, `Hesabınız yok mu?` linkinin ve alanın sol kenarları arasındaki fark en çok 2 px'tir
- **AND** başlığın `font-size` değeri `48px`, `font-weight` değeri `800` olur

#### Scenario: AC-auth-pages-002 Telefonda dört sayfa
- **GIVEN** oturumsuz ziyaretçinin penceresi 360x740'tır
- **WHEN** `/login`, `/register`, `/forgot-password` ve `/reset-password?token=abc` adreslerini açar
- **THEN** her sayfada başlık, alanlar ve gönderme butonu ekranın iki kenarından en az 16 px içeridedir

### Requirement: Alanların görünür etiketi
Bu dört sayfadaki her alanın üstünde, alana bağlı görünür bir etiket bulunmalıdır (SHALL): `Kullanıcı adı`, `E-posta`, `Şifre`; şifre yenilemede `Yeni şifre`. Bugünkü `placeholder` metinleri değişmemelidir (MUST NOT). Alanlar en az 46 px yüksekliğinde ve 10 px köşe yarıçaplı olmalıdır (MUST).

#### Scenario: AC-auth-pages-003 Kayıt sayfasının etiketleri
- **GIVEN** oturumsuz ziyaretçi `/register` sayfasındadır
- **WHEN** `E-posta` etiketine basar
- **THEN** odak `input[name="email"]` alanına geçer
- **AND** `Kullanıcı adı`, `E-posta` ve `Şifre` etiketlerinin her biri kendi alanının üstünde görünür
- **AND** üç alanın yüksekliği en az 46 px, `border-radius` değeri `10px` olur

#### Scenario: AC-auth-pages-004 Şifre sayfalarının etiketleri
- **GIVEN** oturumsuz ziyaretçi vardır
- **WHEN** `/forgot-password` ve `/reset-password?token=abc` adreslerini açar
- **THEN** ilk sayfada erişilebilir adı `E-posta` olan alanın üstünde `E-posta` etiketi görünür
- **AND** ikinci sayfada erişilebilir adı `Yeni şifre` olan alanın üstünde `Yeni şifre` etiketi görünür

#### Scenario: AC-auth-pages-005 İki temada okunur etiketler
- **GIVEN** ziyaretçi `/login` sayfasındadır
- **WHEN** sayfaya önce açık, sonra koyu temada bakar
- **THEN** başlık ve alan etiketlerinin görünen zemine kontrast oranı iki temada da en az `4.5` olur

### Requirement: Gönderme butonu kolon genişliğindedir
Bu dört sayfanın gönderme butonu formun altında, alanlarla aynı genişlikte durmalıdır (SHALL). Buton dolu (`.btn-primary`), hap biçiminde ve en az 44 px yüksekliğinde olmalıdır (MUST).

#### Scenario: AC-auth-pages-006 Dört sayfanın butonu
- **GIVEN** oturumsuz ziyaretçinin penceresi 1280x720'dir
- **WHEN** `/login`, `/register`, `/forgot-password` ve `/reset-password?token=abc` adreslerini açar
- **THEN** her sayfada gönderme butonunun genişliği ile alanın genişliği arasındaki fark en çok 2 px'tir
- **AND** buton son alanın altındadır
- **AND** buton en az 44 px yüksektir ve `border-radius` değeri yüksekliğinin yarısından küçük değildir

### Requirement: İletiler form kolonunda görünür
Bu dört sayfadaki hata listesi ve bilgi iletisi form kolonunun içinde, formun üstünde görünmelidir (SHALL). İleti göründüğünde kullanıcının yazdığı değerler alanlarda kalmalıdır (MUST).

#### Scenario: AC-auth-pages-007 Yanlış şifreyle giriş
- **GIVEN** kayıtlı bir kullanıcı `/login` sayfasında doğru e-posta ve yanlış şifre yazmıştır
- **WHEN** `Giriş Yap` butonuna basar
- **THEN** `.error-messages` listesi e-posta alanının üstünde görünür
- **AND** listenin sol ve sağ kenarları alanın sol ve sağ kenarlarını aşmaz
- **AND** e-posta alanında yazılan değer durur

#### Scenario: AC-auth-pages-008 Yenileme bağlantısı iletisi
- **GIVEN** ziyaretçi `/forgot-password` sayfasında bir e-posta adresi yazmıştır
- **WHEN** `Yenileme bağlantısı gönder` butonuna basar
- **THEN** `Bu e-postaya ait bir hesap varsa yenileme bağlantısı gönderdik.` metni alanın üstünde, kolonun içinde görünür
