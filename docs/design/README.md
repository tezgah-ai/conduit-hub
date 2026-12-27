# Tasarım: Kanal

Conduit'in arayüz tasarımı. [kanal.html](kanal.html) tarayıcıda açılan, tıklanabilir prototiptir; renk, ölçü ve yerleşim için kaynak odur. İçindeki makaleler ve kişiler örnektir. Prototip ile onaylı spec çelişirse spec geçerlidir.

## İlkeler

*   **"Conduit" kanal demektir.** Her makalenin kapağı, birbirine bağlı kanallardan oluşan bir desendir (prototipte `art`). Desen makalenin başlığından, renk çifti ilk etiketinden hesaplanır (`hash`, `pal`); aynı makale her yerde aynı kapağı alır. Kapak süstür, ekran okuyucuya söylenmez.
*   **Metin sakindir.** Renk kapakta ve makalenin başlık bandındadır; okunan metin düz zemindedir.
*   **Tek ölçü.** Sayfa en çok 1200 px, okuma kolonu en çok 660 px, yan boşluk 16–40 px. Hiçbir genişlikte (en az 360 px) sayfa yana kaymaz.
*   **Butonlar.** Yükseklik 44 px. Ekranda tek dolu buton olur; seyrek ve tehlikeli işlemler menüdedir. Yan yana iki buton birbirine değmez.

## Yazı ve renk

*   Başlık ve arayüz `Schibsted Grotesk`, makale metni `Literata`. Yazı tipleri siteden servis edilir, dış adresten yüklenmez.
*   Makale metni masaüstünde 20 px, telefonda 18 px; satır aralığı 1,62.
*   Açık ve koyu temanın renkleri prototipin `:root` bloğundadır. Metin kontrastı en az 4,5'tir.

## Ekranlar

| Ekran | Yerleşim |
| :-- | :-- |
| Menü | Geniş ekranda üstte. 900 px altında sayfa linkleri altta sabit çubuktadır; menü sayfada bir kez bulunur |
| Akış | Bir manşet, üç kart, sonra küçük kapaklı satırlar |
| Makale | Renkli başlık bandı, ortada metin; geniş ekranda solda içindekiler, sağda işlemler; telefonda işlemler altta |
| Editör | Kapak, başlık ve etiket yazıldıkça değişir |
| Profil, okuma listesi, bildirimler, ayarlar | Aynı satır, sekme ve form parçaları |
