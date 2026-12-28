# page-alignment Specification

## Purpose

Web uygulamasında logonun, renkli bantlardaki yazıların ve footer yazısının yatayda aynı yerden başlamasını tanımlar.

## Requirements

### Requirement: Telefonda logo sayfa içeriğiyle aynı hizadadır
544 px'ten dar ekranda `.navbar-brand` linkinin sol kenarı, sayfa içeriğinin sol kenarıyla aynı yerde olmalıdır (SHALL).

#### Scenario: AC-page-alignment-001 Telefonda ana sayfa
- **GIVEN** en az beş yayımlanmış makale vardır ve ekran 360x740 px'tir
- **WHEN** ziyaretçi `/` adresini açar
- **THEN** arama kutusunun sol kenarı ile `.navbar-brand` sol kenarı arasındaki fark en çok 1 px olur
- **AND** manşet başlığının sol kenarı ile `.navbar-brand` sol kenarı arasındaki fark en çok 1 px olur
- **AND** listenin ilk kartındaki başlığın sol kenarı ile `.navbar-brand` sol kenarı arasındaki fark en çok 1 px olur

#### Scenario: AC-page-alignment-002 Telefonda makale ve ayarlar sayfası
- **GIVEN** giriş yapmış kullanıcı ve bir makale vardır, ekran 390x844 px'tir
- **WHEN** makale sayfasını ve `/settings` adresini açar
- **THEN** makale başlığının sol kenarı ile `.navbar-brand` sol kenarı arasındaki fark en çok 1 px olur
- **AND** `Ayarlar` sayfa başlığının sol kenarı ile `.navbar-brand` sol kenarı arasındaki fark en çok 1 px olur

### Requirement: Geniş ekranda band yazıları logoyla aynı hizadadır
900 px ve daha geniş ekranda makale ve profil sayfasının bandındaki yazılar, `.navbar-brand` linkinin sol kenarıyla aynı yerden başlamalıdır (SHALL). Kapaklar gizliyken sade zeminli makale bandı da buna uymalıdır (MUST).

#### Scenario: AC-page-alignment-003 Makale bandı
- **GIVEN** açıklaması olan bir makale vardır
- **WHEN** ziyaretçi makale sayfasını sırayla 900, 1280 ve 1920 px genişlikte açar
- **THEN** her genişlikte banddaki başlığın sol kenarı ile `.navbar-brand` sol kenarı arasındaki fark en çok 1 px olur
- **AND** her genişlikte açıklamanın ve yazar avatarının sol kenarı başlığın sol kenarından en çok 1 px farklı olur

#### Scenario: AC-page-alignment-004 Profil bandı
- **GIVEN** `bio` değeri dolu bir kullanıcı vardır
- **WHEN** ziyaretçi kullanıcının profilini sırayla 900, 1280 ve 1920 px genişlikte açar
- **THEN** her genişlikte banddaki username'in sol kenarı ile `.navbar-brand` sol kenarı arasındaki fark en çok 1 px olur
- **AND** her genişlikte avatarın, `bio` metninin, takipçi sayısının ve takip butonunun sol kenarı username'in sol kenarından en çok 1 px farklı olur

#### Scenario: AC-page-alignment-006 Kapaklar gizliyken makale bandı
- **GIVEN** açıklaması olan bir makale vardır ve giriş yapmış kullanıcı kapakları gizlemiştir
- **WHEN** kullanıcı makale sayfasını sırayla 900, 1280 ve 1920 px genişlikte açar
- **THEN** her genişlikte banddaki başlığın sol kenarı ile `.navbar-brand` sol kenarı arasındaki fark en çok 1 px olur
- **AND** her genişlikte açıklamanın ve yazar avatarının sol kenarı başlığın sol kenarından en çok 1 px farklı olur

### Requirement: Footer yazısı logoyla aynı hizadadır
Web uygulaması, 544 px'ten dar ve 900 px ve daha geniş ekranda footer'daki API sürüm yazısını `.navbar-brand` linkinin sol kenarıyla aynı yerden başlatmalıdır (SHALL).

#### Scenario: AC-page-alignment-005 Footer'daki sürüm yazısı
- **GIVEN** API çalışıyor
- **WHEN** ziyaretçi `/` adresini sırayla 360, 900 ve 1280 px genişlikte açar
- **THEN** her genişlikte footer'daki `API <sürüm>` yazısının sol kenarı ile `.navbar-brand` sol kenarı arasındaki fark en çok 1 px olur
