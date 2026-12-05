# RVX Türkçe Çeviri Katkısı — YouTube & YouTube Music

lavinhoque33/revanced-patches (`rvx-latest` dalı) için hazırlanan eksik Türkçe (tr-rTR) çeviriler.

## İçerik

| Dosya | Açıklama |
|---|---|
| `youtube-strings-tr-rTR.xml` | YouTube için tam `tr-rTR/strings.xml` (mevcut 2571 + yeni 975 = 3546 kayıt) |
| `music-strings-tr-rTR.xml` | YouTube Music için tam `tr-rTR/strings.xml` (mevcut 983 + yeni 511 = 1494 kayıt) |
| `youtube-eksik-ve-onerilen-ceviriler.csv` | YouTube: anahtar / İngilizce kaynak / önerilen Türkçe |
| `music-eksik-ve-onerilen-ceviriler.csv` | Music: anahtar / İngilizce kaynak / önerilen Türkçe |

## Hedef dosya yolları (lavinhoque33/revanced-patches içinde)

```
patches/src/main/resources/youtube/translations/tr-rTR/strings.xml
patches/src/main/resources/music/translations/tr-rTR/strings.xml
```

## Yapılan doğrulamalar (hepsi geçti)

- `%s`, `%1$s`, `%2$s`, `%d`, `%d%%` biçim belirteçleri İngilizce kaynakla birebir aynı
- XML biçimliliği; yinelenen anahtar yok
- Mevcut 2571 + 983 çeviri **birebir korundu** (bayt düzeyinde doğrulandı)
- Almanca (de-rDE) örnek alınarak `revanced_about_credits_text` (yasal NOTICE) bilinçli olarak İngilizce bırakıldı

## PR'ı elle açma (2 dakika)

1. https://github.com/BlackDamage-Plugin/revanced-patches adresine git, üstteki dal seçiciden **rvx-latest**'i seç.
2. Şu dosyaya git: `patches/src/main/resources/youtube/translations/tr-rTR/strings.xml`
   → kalem (Edit this file) simgesi → tüm içeriği sil → depodaki `youtube-strings-tr-rTR.xml` içeriğini yapıştır → **Commit changes**.
3. Aynı şeyi `patches/src/main/resources/music/translations/tr-rTR/strings.xml` için yap → `music-strings-tr-rTR.xml` içeriğini yapıştır → commit.
4. Şu bağlantıyı aç ve **Create pull request** de:
   https://github.com/lavinhoque33/revanced-patches/compare/rvx-latest...BlackDamage-Plugin:revanced-patches:rvx-latest

PR başlığı: `chore(YouTube & YouTube Music - Translations): Update Turkish`

PR açıklaması:

```markdown
Adds the missing Turkish (tr-rTR) translations for both YouTube and YouTube Music.

- YouTube: 975 missing strings translated (2571 existing entries untouched)
- YouTube Music: 511 missing strings translated (983 existing entries untouched)
- Placeholder parity with the English source verified for every string (%s, %1$s, %2$s, %d, %d%%)
- `revanced_about_credits_text` intentionally left untranslated (legal NOTICE; same approach as de-rDE)
- XML validated: well-formed, no duplicate keys
```
