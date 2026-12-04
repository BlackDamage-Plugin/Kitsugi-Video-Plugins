# ReVanced / Morphe (`rvp`) Ayar Dosyaları Temizleme Rehberi

Yeni `YouTube` ve `YouTube Music` ayar dışa aktarım (`.txt`) dosyaları geldiğinde paylaşım öncesi **birebir uygulanacak kurallar** aşağıdadır.

---

## 1. Format Kuralları (İçe Aktarmanın Bozulmaması İçin Şart)
- Her satır `"anahtar": değer,` biçimindedir; **yalnızca en son satırın sonunda virgül (`,`) bulunmaz**.
- Alfabetik satır sırası, kaçış karakterleri (`\/`) ve tırnak yapısı olduğu gibi korunur.
- Dosyanın başına `{` ve sonuna `}` eklendiğinde geçerli bir JSON nesnesi oluşturmalıdır.

---

## 2. YouTube Ayar Dosyasında Yapılacaklar

### A) Boşaltılacak (`""` yapılacak) Kişisel / API Alanları
| Anahtar | Yeni Değer | Açıklama |
|---|---|---|
| `"aislist_submit_username"` | `""` | Kişisel kullanıcı adı |
| `"live_chat_translate_deepl_api_key"` | `""` | Kişisel DeepL API anahtarı |
| `"overlay_button_gemini_summarize_api_key"` | `""` | Kişisel Gemini API anahtarı |
| `"return_youtube_username_youtube_data_api_v3_developer_key"` | `""` | Kişisel YouTube Data API v3 anahtarı |
| `"ryd_user_id"` | `""` | Kişisel Return YouTube Dislike kimliği |
| `"vot_mymemory_email"` | `""` | Kişisel e-posta adresi |

### B) Kapatılacak (`false` yapılacak) Hesap / API Bağlı Özellikler
| Anahtar | Yeni Değer | Neden Kapatılıyor? |
|---|---|---|
| `"aislist_submit_flyout_menu"` | `false` | `aislist_submit_username` silindiği için |
| `"live_chat_translate"` | `false` | DeepL API anahtarı silindiği için |
| `"overlay_button_gemini_summarize"` | `false` | Gemini API anahtarı silindiği için |
| `"shorts_custom_actions_gemini"` | `false` | Gemini API anahtarı silindiği için |
| `"return_youtube_username_enabled"` | `false` | YouTube Data API v3 anahtarı silindiği için |

### C) Sıfırlanacak (`0` yapılacak) Kişisel İstatistikler
- `"sb_local_time_saved_milliseconds": 0,`
- `"sb_local_time_saved_number_segments": 0,`

### D) Dokunulmayacak (Korunacak) Genel Alanlar
- `"vot_proxy_url": "vot-worker.vtrans.eu.cc"` (genel VOT proxy adresidir, kişisel bilgi değildir)
- `"external_downloader_package_name_video": "com.maheshtechnicals.sealplus"`
- `"settings_name": "MORPHING_TIME"`

---

## 3. YouTube Music Ayar Dosyasında Yapılacaklar

### A) Boşaltılacak (`""` yapılacak) Kişisel / API / Hesap Alanları
| Anahtar | Yeni Değer | Açıklama |
|---|---|---|
| `"music_deezer_arl"` | `""` | Kişisel Deezer oturum (ARL) tokeni |
| `"music_lastfm_session_key"` | `""` | Kişisel Last.fm oturum anahtarı |
| `"music_lastfm_username"` | `""` | Kişisel Last.fm kullanıcı adı |
| `"music_listenbrainz_token"` | `""` | Kişisel ListenBrainz tokeni |
| `"music_lyrics_ai_api_token"` | `""` | Kişisel AI (Gemini) API tokeni |
| `"music_lyrics_caption_cookies"` | `""` | Kişisel Google hesap çerezleri (`SID`, `SAPISID`, `LOGIN_INFO` vb.) |
| `"music_lyrics_deepl_api_key"` | `""` | Kişisel DeepL API anahtarı |
| `"music_lyrics_transcribe_key"` | `""` | Kişisel QuickLRC (`qlrc_...`) anahtarı |
| `"music_spotify_token"` | `""` | Kişisel Spotify erişim tokeni |
| `"return_youtube_username_youtube_data_api_v3_developer_key"` | `""` | Kişisel YouTube Data API v3 anahtarı |

### B) Kapatılacak (`false` yapılacak) Hesap / API Bağlı Özellikler
| Anahtar | Yeni Değer | Neden Kapatılıyor? |
|---|---|---|
| `"music_discord_rpc_enabled"` | `false` | Discord hesap bağlantısı gerektirdiği için |
| `"music_lastfm_enabled"` | `false` | Last.fm hesap bilgileri silindiği için |
| `"music_lastfm_love_on_like"` | `false` | Last.fm hesap bilgileri silindiği için |
| `"music_lastfm_now_playing"` | `false` | Last.fm hesap bilgileri silindiği için |
| `"music_listenbrainz_enabled"` | `false` | ListenBrainz tokeni silindiği için |
| `"music_listenbrainz_now_playing"` | `false` | ListenBrainz tokeni silindiği için |
| `"music_lyrics_use_ai_section"` | `false` | AI API tokeni silindiği için |
| `"return_youtube_username_enabled"` | `false` | YouTube Data API v3 anahtarı silindiği için |

### C) Dokunulmayacak (Korunacak) Genel Alanlar
- `"music_lyrics_ai_base_url"` ve `"music_lyrics_ai_model"` (genel Gemini endpoint ve model adıdır)
- `"music_lyrics_source"`, `"music_lyrics_romanization_provider"`, `"music_lyrics_translation_provider"`, `"music_lyrics_local_dictionaries"`
