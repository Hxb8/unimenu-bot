# منيو · UniMenu

> A professional Telegram bot for booking campus meals — in Arabic, English and
> French — with **same-day booking at any time** and **zero credential storage**.

منيو مساعد ذكي يتيح لطلبة الجامعة حجز وجباتهم بسهولة، بواجهة عربية افتراضية،
وبدون تخزين كلمة المرور أو الجلسة إطلاقاً.

---

## ✨ Features

- 🍽 **Book breakfast, lunch, dinner** at any campus restaurant that serves it.
- ⚡ **Same-day booking, any time.** No waiting, no 24-hour rule. Pick **Today** and
  the bot handles the rest.
- 📅 **My reservations** — list them and cancel anything still cancellable.
- 🏫 **Restaurants** — see every depot and which meals it serves.
- 🌐 **Three languages** — العربية (default), English, Français — switchable live
  from **Settings**.
- 🔐 **Login with WebEtu**, including two-factor (MFA) accounts.
- 📢 **Admin broadcast** — the administrator can push an announcement to every user.

---

## 🔒 Privacy & trust (the core promise)

We designed the bot so that **even we cannot recover your credentials**.

| Data | Where it lives | Persisted? |
|------|----------------|------------|
| Password | process memory, used once | ❌ never |
| WebEtu / ONOU session token | process memory (`sessions.py`) | ❌ never on disk |
| Student identifiers (uuid, wilaya, residence) | process memory | ❌ never on disk |
| Telegram id | local SQLite | ✅ (needed to deliver announcements) |
| Interface language | local SQLite | ✅ |
| Password message in chat | Telegram | deleted by the bot right after use |

Consequences, stated plainly:

- **No password is ever written to disk** — it is used once for login and discarded.
- **Sessions are RAM-only.** Logging out, or restarting the service, erases them.
  Users simply log in again. This is intentional: a stolen database yields nothing.
- The SQLite file contains only `tg_id` and `lang`. An old schema that stored
  tokens is **detected and dropped** on startup (`store.init()`), purging secrets.
- No analytics, no third-party sharing.

A user can verify the spirit of this in `/about`, which states the same pledge.

---

## 🚀 Quick start

```bash
cd unimenu
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # then set BOT_TOKEN (and ADMIN_ID if different)
python3 bot.py
```

Or just:

```bash
./run.sh                      # creates .venv, installs, starts
```

Then open the bot in Telegram and press **Start**.

### Run as a service

```bash
sudo cp unimenu.service /etc/systemd/system/unimenu.service
# edit User= / paths if needed
sudo systemctl daemon-reload
sudo systemctl enable --now unimenu
journalctl -u unimenu -f
```

---

## ⚙️ Configuration

All configuration is environment-based (`.env` is loaded automatically).

| Variable | Default | Meaning |
|----------|---------|---------|
| `BOT_TOKEN` | — | Telegram token from @BotFather (required). |
| `ADMIN_ID` | `1997511261` | The only Telegram id allowed to broadcast. |
| `WEBETU_BASE` | `https://api-webetu.mesrs.dz` | Auth / student data. |
| `ONOU_BASE` | `https://gs-api.onou.dz/api` | Catering API. |
| `ONOU_HMAC_KEY` | (bundle key) | HMAC key for ONOU request signing. |
| `TZ_NAME` | `Africa/Algiers` | Timezone used to compute “today”. |
| `DB_PATH` | `./unimenu.sqlite3` | Minimal store (tg_id + lang only). |
| `DEFAULT_DEPOT` | `549` | Fallback restaurant id. |
| `HTTP_TIMEOUT` | `30` | API timeout (seconds). |

---

## 🧭 How a student uses it

1. `/start` → welcome + feature overview.
2. **🔐 Log in** → send matricule → send password (message auto-deleted) → MFA if enabled.
3. **🍽 Book a meal** → meal → date (Today ⚡ / Tomorrow / +2 / +3) → restaurant → confirm.
4. **📅 My reservations** → see status; cancel rows that are still open.
5. **⚙️ Settings** → switch language at any time.

When **Today** is chosen, the confirmation shows `⚡ same-day` and the booking is
placed with the proven encoding so it lands on today's date.

---

## 📢 Admin broadcast

Only `ADMIN_ID` sees the **📢 Broadcast** button (and the `/broadcast` command).

1. Admin taps **Broadcast** (or sends `/broadcast`).
2. Sends the announcement text.
3. Reviews the preview and user count, then taps **✅ Send now**.
4. The bot delivers it to every stored user with gentle rate limiting
   (≈25 msg/s), skips blocked users, and reports sent/failed counts.

Announcements accept Telegram HTML. If a message fails to parse, it is retried as
plain text for that user.

---

## 🗂 Project layout

```
unimenu/
├── bot.py          # Telegram UI: auth, menus, booking, settings, broadcast
├── onou.py         # WebEtu + ONOU client (HMAC signing, booking bypass)
├── keyboards.py    # localized inline keyboards
├── i18n.py         # ar / en / fr strings
├── sessions.py     # RAM-only session store (never on disk)
├── store.py        # minimal SQLite: tg_id + lang (purges legacy secrets)
├── config.py       # env config, branding, same-day encodings
├── requirements.txt
├── .env.example
├── run.sh
├── unimenu.service
└── README.md
```

---

## 🛡 Operational notes

- **Restarts log everyone out** (by design — sessions are memory-only). Users
  re-login with one tap; the welcome explains this.
- The bot deletes the password message after use, but Telegram may retain it in
  the user's own chat history depending on their client. The bot never stores it.
- Tokens expire (~24 h); an expired session surfaces a friendly re-login prompt.
- Broadcasts are rate-limited to stay within Telegram limits.
- Be considerate: respect your institution's rules and the API's limits.

---

## ⚠️ Disclaimer

UniMenu is an independent, unofficial helper. It relies on the university's public
web interface, and the same-day capability depends on that interface's behavior,
which may change without notice. Use it responsibly and in line with your
institution's policies.
# unimenu-bot
