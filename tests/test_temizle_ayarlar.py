"""tools/temizle_ayarlar.py icin testler.

Calistirma: python3 tests/test_temizle_ayarlar.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import temizle_ayarlar as t


def test_is_sensitive_key():
    assert t.is_sensitive_key("sponsorblock-api-key")
    assert t.is_sensitive_key("ryd-api-key")
    assert t.is_sensitive_key("api_key")
    assert t.is_sensitive_key("accessToken")
    assert t.is_sensitive_key("refresh_token")
    assert t.is_sensitive_key("client_secret")
    assert t.is_sensitive_key("password")
    assert t.is_sensitive_key("Authorization")
    assert t.is_sensitive_key("sessionToken")
    # ReVanced/Morphe kisisel alanlar
    assert t.is_sensitive_key("music_deezer_arl")
    assert t.is_sensitive_key("music_lyrics_caption_cookies")
    assert t.is_sensitive_key("ryd_user_id")
    assert t.is_sensitive_key("vot_mymemory_email")
    assert t.is_sensitive_key("music_lastfm_username")
    assert t.is_sensitive_key("aislist_submit_username")
    # Korunacak guvenli alanlar (yanlis pozitif olmamali)
    assert not t.is_sensitive_key("vot_proxy_url")
    assert not t.is_sensitive_key("music_lyrics_ai_base_url")
    assert not t.is_sensitive_key("music_lyrics_ai_model")
    assert not t.is_sensitive_key("return_youtube_username_display_format")
    assert not t.is_sensitive_key("settings_name")
    assert not t.is_sensitive_key("author")
    assert not t.is_sensitive_key("keyboard-shortcut")
    assert not t.is_sensitive_key("theme")
    assert not t.is_sensitive_key("volume")


def test_plain_text_rvx_format():
    src = (
        '"aislist_submit_flyout_menu": true,\n'
        '"aislist_submit_username": "BlackDamage",\n'
        '"live_chat_translate": true,\n'
        '"live_chat_translate_deepl_api_key": "SECRET",\n'
        '"music_deezer_arl": "ARLSECRET",\n'
        '"music_lastfm_enabled": true,\n'
        '"sb_local_time_saved_milliseconds": 422670,\n'
        '"vot_proxy_url": "vot-worker.vtrans.eu.cc"\n'
    )
    out, cleaned = t.sanitize_plain_text(src)
    assert '"aislist_submit_flyout_menu": false,' in out
    assert '"aislist_submit_username": "",' in out
    assert '"live_chat_translate": false,' in out
    assert '"live_chat_translate_deepl_api_key": "",' in out
    assert '"music_deezer_arl": "",' in out
    assert '"music_lastfm_enabled": false,' in out
    assert '"sb_local_time_saved_milliseconds": 0,' in out
    assert '"vot_proxy_url": "vot-worker.vtrans.eu.cc"' in out
    # "{" + out + "}" gecerli JSON olmali
    parsed = json.loads("{\n" + out + "\n}")
    assert parsed["vot_proxy_url"] == "vot-worker.vtrans.eu.cc"
    assert parsed["music_lastfm_enabled"] is False
    assert parsed["sb_local_time_saved_milliseconds"] == 0


def test_json_dict_format():
    src = json.dumps({
        "sponsorblock-api-key": "SECRET123",
        "music_lastfm_enabled": True,
        "sb_local_time_saved_milliseconds": 1000,
        "theme": "dark",
        "nested": {"access_token": "TOK", "volume": 80},
    }, indent=2, ensure_ascii=False)
    out, cleaned = t.sanitize_json_text(src)
    data = json.loads(out)
    assert data["sponsorblock-api-key"] == ""
    assert data["music_lastfm_enabled"] is False
    assert data["sb_local_time_saved_milliseconds"] == 0
    assert data["theme"] == "dark"
    assert data["nested"]["access_token"] == ""
    assert data["nested"]["volume"] == 80


if __name__ == "__main__":
    test_is_sensitive_key()
    test_plain_text_rvx_format()
    test_json_dict_format()
    print("Tum testler gecti.")
