#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ReVanced / Morphe (rvp) YouTube & YouTube Music ayar dosyalarindaki:
1) Kisisel API anahtarlarini, tokenleri, cerezleri (cookie), kullanici adlarini,
   e-postalari ve user ID'leri "" (bos string) yapar,
2) Bu hesap/API anahtarlarina bagli acik (true) ozellik anahtarlarini false yapar,
3) Kisisel istatistik sayaclarini (SponsorBlock vb.) 0'a sifirlar,
4) Dosya formatini (tirnaklar, virguller, son satirda virgul olmamasi, siralama)
   birebir korur; orijinal dosyaya dokunmadan *_temizlendi.txt uretir.

Kullanim:
    python3 tools/temizle_ayarlar.py "YouTube_..._settings.txt" "YouTube Music_..._settings.txt"
    python3 tools/temizle_ayarlar.py --dry-run dosya.txt
"""

import argparse
import json
import re
import sys
from pathlib import Path

# --- 1) Kesin olarak "" (bos) yapilacak kisisel / API / hesap alanlari ------

EXACT_BLANK_KEYS = {
    # YouTube
    "aislist_submit_username",
    "live_chat_translate_deepl_api_key",
    "overlay_button_gemini_summarize_api_key",
    "return_youtube_username_youtube_data_api_v3_developer_key",
    "ryd_user_id",
    "vot_mymemory_email",
    # YouTube Music
    "music_deezer_arl",
    "music_lastfm_session_key",
    "music_lastfm_username",
    "music_listenbrainz_token",
    "music_lyrics_ai_api_token",
    "music_lyrics_caption_cookies",
    "music_lyrics_deepl_api_key",
    "music_lyrics_transcribe_key",
    "music_spotify_token",
}

# --- 2) Hesap/API silindigi icin false (kapali) yapilacak ayarlar -----------

DISABLE_TOGGLE_KEYS = {
    # YouTube
    "aislist_submit_flyout_menu",
    "live_chat_translate",
    "overlay_button_gemini_summarize",
    "return_youtube_username_enabled",
    "shorts_custom_actions_gemini",
    # YouTube Music
    "music_discord_rpc_enabled",
    "music_lastfm_enabled",
    "music_lastfm_love_on_like",
    "music_lastfm_now_playing",
    "music_listenbrainz_enabled",
    "music_listenbrainz_now_playing",
    "music_lyrics_use_ai_section",
}

# --- 3) Sifirlanacak (0 yapilacak) kisisel kullanim istatistikleri ----------

RESET_ZERO_KEYS = {
    "sb_local_time_saved_milliseconds",
    "sb_local_time_saved_number_segments",
}

# --- 4) Genel ayar oldugu icin ASLA bosaltilmayacak guvenli anahtarlar ------

KEEP_SAFE_KEYS = {
    "vot_proxy_url",
    "music_lyrics_ai_base_url",
    "music_lyrics_ai_model",
    "return_youtube_username_display_format",
    "settings_name",
}

# --- 5) Yeni surumlerde gelebilecek hassas anahtarlar icin genel kurallar ---

SENSITIVE_PARTS = {
    "api", "key", "apikey", "token", "secret", "password", "passwd", "pwd",
    "auth", "authorization", "credential", "credentials", "cookie", "cookies",
    "session", "bearer", "private", "clientsecret", "clientid",
    "accesstoken", "refreshtoken", "authtoken", "idtoken", "bearertoken",
    "sessiontoken", "sessionkey", "authkey", "apitoken", "privatekey",
    "arl",
}

SENSITIVE_SUBSTRINGS = (
    "apikey", "token", "secret", "password", "credential", "privatekey",
    "clientsecret", "refreshtoken", "accesstoken", "authtoken", "idtoken",
    "bearertoken", "sessiontoken", "sessionkey", "authkey", "apitoken",
    "userid", "username", "email", "cookies",
)

SECRET_PATTERNS = [
    re.compile(r"AIza[0-9A-Za-z_\-]{35}"),                       # Google API key
    re.compile(r"ya29\.[0-9A-Za-z_\-\.]+"),                      # Google OAuth token
    re.compile(r"eyJ[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+"),  # JWT
    re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),                   # GitHub token
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),                 # GitHub PAT
    re.compile(r"AKIA[0-9A-Z]{16}"),                             # AWS access key
    re.compile(r"xox[baprs]-[A-Za-z0-9\-]+"),                   # Slack token
    re.compile(r"sk-[A-Za-z0-9_\-]{20,}"),                       # OpenAI-ish key
    re.compile(r"://[^/\s:@]+:[^/\s:@]+@"),                      # URL icindeki user:pass@
]

_CAMEL_BOUNDARY = re.compile(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])")


def _key_parts(key: str):
    """Anahtari parcalara boler: ayraclar + camelCase sinirlari."""
    parts = []
    for chunk in re.split(r"[^A-Za-z0-9]+", key):
        if not chunk:
            continue
        for sub in _CAMEL_BOUNDARY.split(chunk):
            if sub:
                parts.append(sub.lower())
    return parts


def is_sensitive_key(key: str) -> bool:
    """Anahtar adi hassas mi? (api key / token / secret / password / hesap vb.)"""
    if not isinstance(key, str) or not key.strip():
        return False
    k_clean = key.strip()
    if k_clean in KEEP_SAFE_KEYS:
        return False
    if k_clean in EXACT_BLANK_KEYS:
        return True
    parts = _key_parts(k_clean)
    if any(p in SENSITIVE_PARTS for p in parts):
        return True
    normalized = re.sub(r"[^a-z0-9]", "", k_clean.lower())
    return any(s in normalized for s in SENSITIVE_SUBSTRINGS)


def scrub_secret_patterns(text: str):
    """Metindeki bilinen gizli kalıplari bosaltir. (bulunan, yeni_metin)"""
    new = text
    found = False
    for pat in SECRET_PATTERNS:
        if pat.search(new):
            new = pat.sub("", new)
            found = True
    return found, new


# --- JSON temizleme ---------------------------------------------------------

def sanitize_json_value(node, cleaned_keys: list, path: str = ""):
    """
    JSON agacini yerinde temizler, ayni yapiyi dondurur.
    Hassas anahtarin degeri -> "" (bos string).
    DISABLE_TOGGLE_KEYS -> False.
    RESET_ZERO_KEYS -> 0.
    """
    if isinstance(node, dict):
        name_field = None
        for candidate in ("key", "name", "id", "setting", "settingKey"):
            if candidate in node and isinstance(node[candidate], str):
                name_field = candidate
                break
        if name_field and "value" in node:
            setting_name = node[name_field]
            if setting_name in DISABLE_TOGGLE_KEYS and node["value"] is True:
                cleaned_keys.append(f"{path}/{name_field}={setting_name} (-> false)")
                node["value"] = False
                return node
            if setting_name in RESET_ZERO_KEYS and isinstance(node["value"], (int, float)) and node["value"] != 0:
                cleaned_keys.append(f"{path}/{name_field}={setting_name} (-> 0)")
                node["value"] = 0
                return node
            if is_sensitive_key(setting_name):
                if node["value"] not in ("", None):
                    cleaned_keys.append(f"{path}/{name_field}={setting_name}")
                node["value"] = ""
                return node
            for k in list(node.keys()):
                if k == name_field:
                    continue
                node[k] = sanitize_json_value(
                    node[k], cleaned_keys, f"{path}/{k}" if path else k)
            return node

        for k in list(node.keys()):
            v = node[k]
            child_path = f"{path}/{k}" if path else k
            if k in DISABLE_TOGGLE_KEYS and isinstance(v, bool):
                if v is True:
                    cleaned_keys.append(f"{child_path} (-> false)")
                node[k] = False
            elif k in RESET_ZERO_KEYS and isinstance(v, (int, float)) and not isinstance(v, bool):
                if v != 0:
                    cleaned_keys.append(f"{child_path} (-> 0)")
                node[k] = 0
            elif is_sensitive_key(k):
                if isinstance(v, str):
                    if v != "":
                        cleaned_keys.append(child_path)
                    node[k] = ""
                else:
                    node[k] = sanitize_json_value(v, cleaned_keys, child_path)
            else:
                node[k] = sanitize_json_value(v, cleaned_keys, child_path)
        return node

    if isinstance(node, list):
        return [sanitize_json_value(item, cleaned_keys, f"{path}[{i}]")
                for i, item in enumerate(node)]

    if isinstance(node, str):
        found, new = scrub_secret_patterns(node)
        if found:
            cleaned_keys.append(f"{path} (gizli kalıp)")
            return new
        return node

    return node


def detect_indent(text: str) -> str:
    """Orijinal JSON'un girintisini tahmin eder (2/4 bosluk, tab, compact)."""
    lines = text.splitlines()
    for line in lines:
        stripped = line.lstrip()
        if stripped.startswith('"') and len(line) > len(stripped):
            indent = line[: len(line) - len(stripped)]
            if indent.strip() == "":
                return indent
    if len([l for l in lines if l.strip()]) <= 1:
        return None
    return "  "


def sanitize_json_text(text: str):
    """JSON metni temizler. (yeni_metin, temizlenen_anahtarlar)"""
    data = json.loads(text)
    cleaned: list = []
    data = sanitize_json_value(data, cleaned)
    indent = detect_indent(text)
    if indent is None:
        out = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    else:
        out = json.dumps(data, ensure_ascii=False, indent=indent)
    if not out.endswith("\n"):
        out += "\n"
    return out, cleaned


# --- Duz metin / ReVanced-Morphe satir formati temizleme --------------------

_KV_RE = re.compile(
    r"^(\s*\"?[A-Za-z0-9_\-\.\/ ]+\"?\s*[:=]\s*)(\"[^\"]*\"|'[^']*'|\S+)?(.*)$"
)


def sanitize_plain_text(text: str):
    """
    ReVanced/Morphe satir formatindaki ("anahtar": deger,) veya key=value
    metinlerde:
    - Hassas string satirlari "" yapar,
    - DISABLE_TOGGLE_KEYS satirlarini false yapar,
    - RESET_ZERO_KEYS satirlarini 0 yapar.
    Virgul ve satir sonlarini birebir korur.
    """
    cleaned: list = []
    out_lines = []
    for line in text.splitlines(keepends=True):
        newline = ""
        body = line
        if body.endswith("\r\n"):
            body, newline = body[:-2], "\r\n"
        elif body.endswith("\n"):
            body, newline = body[:-1], "\n"

        m = _KV_RE.match(body)
        if m:
            prefix, value, rest = m.group(1), m.group(2) or "", m.group(3) or ""
            key_part = re.sub(r"^\s*\"?", "", prefix)
            key_part = re.sub(r"\"?\s*[:=]\s*$", "", key_part).strip()

            #Virgul value'nun sonunda kalmissa ayir (orn: true, veya 422670,)
            trailing_comma = ""
            raw_val = value
            if raw_val.endswith(",") and not (
                (raw_val.startswith('"') and not raw_val[:-1].endswith('"'))
            ):
                raw_val = raw_val[:-1]
                trailing_comma = ","

            # 1) Hesap/API'ye bagli ozellik anahtarlarini false yap
            if key_part in DISABLE_TOGGLE_KEYS and raw_val in ("true", "false"):
                if raw_val == "true":
                    cleaned.append(f"{key_part} (-> false)")
                body = f"{prefix}false{trailing_comma}{rest}"
                out_lines.append(body + newline)
                continue

            # 2) Kisisel istatistik sayaclarini 0 yap
            if key_part in RESET_ZERO_KEYS and re.fullmatch(r"-?\d+(\.\d+)?", raw_val):
                if raw_val != "0":
                    cleaned.append(f"{key_part} (-> 0)")
                body = f"{prefix}0{trailing_comma}{rest}"
                out_lines.append(body + newline)
                continue

            # 3) Hassas anahtarlarin degerini bosalt
            if is_sensitive_key(key_part):
                if raw_val in ("true", "false", "null") or re.fullmatch(
                        r"-?\d+(\.\d+)?", raw_val or ""):
                    out_lines.append(body + newline)
                    continue
                if raw_val.strip() not in ("", '""', "''"):
                    cleaned.append(key_part)
                if raw_val.startswith('"') and raw_val.endswith('"') and len(raw_val) >= 2:
                    body = f'{prefix}""{trailing_comma}{rest}'
                elif raw_val.startswith("'") and raw_val.endswith("'") and len(raw_val) >= 2:
                    body = f"{prefix}''{trailing_comma}{rest}"
                else:
                    body = f"{prefix}{trailing_comma}{rest}"
                out_lines.append(body + newline)
                continue

        found, new_body = scrub_secret_patterns(body)
        if found:
            cleaned.append("(gizli kalıp)")
            body = new_body
        out_lines.append(body + newline)
    return "".join(out_lines), cleaned


# --- Dosya isleme -----------------------------------------------------------

def read_text(path: Path):
    """Dosyayi okur. (metin, bom_var_mi)"""
    raw = path.read_bytes()
    bom = raw.startswith(b"\xef\xbb\xbf")
    try:
        return raw.decode("utf-8-sig"), bom
    except UnicodeDecodeError:
        return raw.decode("utf-8", errors="replace"), bom


def output_path_for(path: Path) -> Path:
    out = path.with_name(f"{path.stem}_temizlendi{path.suffix}")
    if not out.exists() or out.resolve() == path.resolve():
        return out
    i = 2
    while True:
        cand = path.with_name(f"{path.stem}_temizlendi_{i}{path.suffix}")
        if not cand.exists():
            return cand
        i += 1


def process_file(path: Path, dry_run: bool = False) -> int:
    if not path.exists():
        print(f"  [atlandı] Bulunamadı: {path}")
        return 1
    if path.stat().st_size == 0:
        print(f"  [atlandı] Dosya boş (0 bayt), temizlenecek içerik yok: {path.name}")
        return 1

    text, bom = read_text(path)
    stripped = text.strip()

    is_json = False
    new_text = None
    cleaned: list = []
    if stripped.startswith("{") or stripped.startswith("["):
        try:
            new_text, cleaned = sanitize_json_text(text)
            is_json = True
        except json.JSONDecodeError:
            is_json = False
    if new_text is None:
        new_text, cleaned = sanitize_plain_text(text)

    kind = "JSON" if is_json else "ReVanced/Morphe ayar metni"
    print(f"  {path.name} ({kind})")
    if cleaned:
        print(f"    Temizlenen / kapatılan ayarlar ({len(cleaned)}):")
        for c in cleaned:
            print(f"      - {c}")
    else:
        print("    Temizlenecek hassas değer bulunamadı.")

    if dry_run:
        print("    [dry-run] Dosya yazılmadı.")
        return 0

    out = output_path_for(path)
    payload = new_text.encode("utf-8")
    if bom:
        payload = b"\xef\xbb\xbf" + payload
    out.write_bytes(payload)

    # ReVanced format dogrulamasi: "{" + metin + "}" gecerli JSON mu?
    if is_json:
        try:
            json.loads(out.read_text(encoding="utf-8-sig"))
            print(f"    ✓ Çıktı geçerli JSON: {out.name}")
        except json.JSONDecodeError as e:
            print(f"    ✗ UYARI: Çıktı JSON doğrulanamadı: {e}")
            return 1
    else:
        try:
            json.loads("{\n" + out.read_text(encoding="utf-8-sig") + "\n}")
            print(f"    ✓ Yazıldı ve ReVanced import formatı doğrulandı: {out.name}")
        except json.JSONDecodeError:
            print(f"    ✓ Yazıldı: {out.name}")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Ayar dosyalarındaki kişisel API anahtarlarını/hesap "
                    "bilgilerini boşaltır ve ilgili özellikleri kapatır."
    )
    parser.add_argument("files", nargs="*", help="Temizlenecek ayar dosyaları")
    parser.add_argument("--dry-run", action="store_true",
                        help="Sadece raporla, dosya yazma")
    args = parser.parse_args(argv)

    if not args.files:
        parser.print_help()
        print("\nÖrnek: python3 tools/temizle_ayarlar.py \"ayarlar.txt\"")
        return 2

    print("Ayar dosyaları temizleniyor (orijinaller korunuyor)...\n")
    rc = 0
    for f in args.files:
        rc |= process_file(Path(f), dry_run=args.dry_run)
        print()
    print("Bitti. *_temizlendi dosyalarını arkadaşlarınla güvenle paylaşabilirsin.")
    return rc


if __name__ == "__main__":
    sys.exit(main())
