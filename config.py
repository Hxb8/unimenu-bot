#!/usr/bin/env python3
"""unimenu configuration. Secrets come from the environment / .env only."""
import os

try:  # optional
    from dotenv import load_dotenv

    load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))
except Exception:
    pass

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# --- Telegram ---------------------------------------------------------------
BOT_TOKEN = os.environ.get("BOT_TOKEN", "").strip()

# The single account allowed to broadcast announcements.
ADMIN_ID = int(os.environ.get("ADMIN_ID", "1997511261"))

# --- WebEtu (auth) + ONOU (catering) ---------------------------------------
WEBETU_BASE = os.environ.get("WEBETU_BASE", "https://api-webetu.mesrs.dz").rstrip("/")
ONOU_BASE = os.environ.get("ONOU_BASE", "https://gs-api.onou.dz/api").rstrip("/")

# Hardcoded in the WebEtu Android bundle; the ONOU request HMAC key.
HMAC_KEY = os.environ.get("ONOU_HMAC_KEY", "pUzHUW2WX54uCzhO8JC2eQ6g1Ol21upw").encode()

# The WAF drops default curl/urllib UAs.
USER_AGENT = os.environ.get("ONOU_UA", "okhttp/4.12.0")
TIMEOUT = int(os.environ.get("HTTP_TIMEOUT", "30"))

# Only non-sensitive data lives here (Telegram id + language). Never credentials.
DB_PATH = os.environ.get("DB_PATH", os.path.join(BASE_DIR, "unimenu.sqlite3"))

# Server / student timezone. Used for "today" and same-day detection.
TZ = os.environ.get("TZ_NAME", "Africa/Algiers")

# Default depot when none picked (Restaurant central Boualem Buhri, Boumerdes).
DEFAULT_DEPOT = int(os.environ.get("DEFAULT_DEPOT", "549"))

# --- i18n -------------------------------------------------------------------
DEFAULT_LANG = "ar"
SUPPORTED_LANGS = ("ar", "en", "fr")
LANG_NAMES = {"ar": "العربية", "en": "English", "fr": "Français"}

# --- branding ---------------------------------------------------------------
BRAND = "منيو | UniMenu"
SUPPORT_HINT = "@unimenu"

# --- same-day bypass --------------------------------------------------------
# The ONOU validator compares the *parsed instant* (UTC) against today, but the
# row is persisted from the *raw string's date part*. A negative UTC offset on
# today's wall date pushes the instant to "tomorrow" (passes) while the stored
# date stays today. Tried in order until one succeeds.
SAME_DAY_ENCODINGS = [
    "{d}T23:00:00-05:00",
    "{d}T23:30:00-03:00",
    "{d}T23:00:00-05",
]


def same_day_encodings(date_iso: str) -> list[str]:
    return [tpl.format(d=date_iso) for tpl in SAME_DAY_ENCODINGS]
