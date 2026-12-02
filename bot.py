#!/usr/bin/env python3
"""
unimenu — a professional Telegram bot for campus meal booking.

Highlights:
  * Arabic by default; English and French switchable at runtime.
  * Same-day booking at any time (no 24-hour rule) via the proven encoding.
  * RAM-only sessions: passwords are never stored and tokens never hit disk.
  * Admin-only broadcast to every bot user.

Run:  BOT_TOKEN=... python3 bot.py
"""
import asyncio
import html
import logging
import traceback
from datetime import datetime
from zoneinfo import ZoneInfo

from telegram import BotCommand, Update
from telegram.constants import ParseMode
from telegram.error import BadRequest, Forbidden, RetryAfter
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

import config
import keyboards as kb
import onou
import sessions
import store
from i18n import t

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
# Never let HTTP client INFO logs print request URLs — they embed the bot token.
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)
log = logging.getLogger("unimenu")

TZ = ZoneInfo(config.TZ)


# --------------------------------------------------------------------------- helpers
def today_iso() -> str:
    return datetime.now(TZ).date().isoformat()


def esc(x) -> str:
    return html.escape(str(x if x is not None else ""))


def lang_of(uid) -> str:
    return store.get_lang(uid)


def is_admin(uid) -> bool:
    return int(uid) == config.ADMIN_ID


def _name(update) -> str:
    u = update.effective_user
    return esc(getattr(u, "first_name", None) or getattr(u, "full_name", None) or "")


async def render(update: Update, text: str, markup=None):
    """Edit (callback) or send (message) a localized, HTML-formatted view."""
    text = text[:4000]
    q = update.callback_query
    if q is not None:
        try:
            await q.edit_message_text(
                text, reply_markup=markup, parse_mode=ParseMode.HTML,
                disable_web_page_preview=True,
            )
            return
        except BadRequest as e:
            if "not modified" in str(e).lower():
                return
        except Exception:
            pass
    await update.effective_chat.send_message(
        text, reply_markup=markup, parse_mode=ParseMode.HTML,
        disable_web_page_preview=True,
    )


def _main_markup(uid):
    return kb.main_menu(lang_of(uid), sessions.get(uid) is not None, is_admin(uid))


async def show_main(update: Update, uid):
    lang = lang_of(uid)
    if sessions.get(uid):
        text = t(lang, "welcome_back", name=_name(update)) + "\n\n" + t(lang, "menu_title")
    else:
        text = t(lang, "welcome_title") + "\n\n" + t(lang, "welcome_body")
    await render(update, text, _main_markup(uid))


def _clear_flow(ctx):
    for k in ("auth_step", "auth_matricule", "auth_password", "bc_step", "bc_text",
              "bk_meal", "bk_date", "bk_depot"):
        ctx.user_data.pop(k, None)


# --------------------------------------------------------------------------- commands
async def cmd_start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    store.touch(uid)
    _clear_flow(ctx)
    await show_main(update, uid)


async def cmd_help(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    store.touch(uid)
    _clear_flow(ctx)
    lang = lang_of(uid)
    await render(
        update,
        f"{t(lang, 'help_title')}\n\n{t(lang, 'help_body')}",
        kb.back_kb(lang),
    )


async def cmd_about(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    store.touch(uid)
    _clear_flow(ctx)
    lang = lang_of(uid)
    await render(
        update,
        f"{t(lang, 'about_title')}\n\n{t(lang, 'about_body')}",
        kb.back_kb(lang),
    )


async def cmd_settings(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    store.touch(uid)
    _clear_flow(ctx)
    lang = lang_of(uid)
    await render(update, t(lang, "settings_title"), kb.lang_kb(lang))


async def cmd_login(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    store.touch(uid)
    lang = lang_of(uid)
    if sessions.get(uid):
        await render(update, t(lang, "login_ok") + "\n\n" + t(lang, "menu_title"), _main_markup(uid))
        return
    _clear_flow(ctx)
    ctx.user_data["auth_step"] = "matricule"
    await render(update, t(lang, "ask_matricule"))


async def cmd_logout(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    store.touch(uid)
    lang = lang_of(uid)
    sessions.delete(uid)
    _clear_flow(ctx)
    await render(update, t(lang, "logout_ok") + "\n\n" + t(lang, "welcome_title"), kb.welcome_kb(lang))


async def cmd_cancel(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    store.touch(uid)
    lang = lang_of(uid)
    _clear_flow(ctx)
    await render(update, t(lang, "cancelled"), _main_markup(uid))


async def cmd_broadcast(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    store.touch(uid)
    lang = lang_of(uid)
    if not is_admin(uid):
        await render(update, t(lang, "admin_only"), _main_markup(uid))
        return
    ctx.user_data.pop("bc_text", None)
    ctx.user_data["bc_step"] = "text"
    await render(update, t(lang, "broadcast_prompt"))


# --------------------------------------------------------------------------- auth
async def _do_password(update, ctx, lang, password):
    matricule = ctx.user_data.get("auth_matricule", "")
    await render(update, t(lang, "logging_in"))
    try:
        sess = await asyncio.to_thread(onou.login, matricule, password)
    except onou.MfaRequired:
        ctx.user_data["auth_password"] = password
        ctx.user_data["auth_step"] = "mfa"
        await render(update, t(lang, "ask_mfa"))
        return
    except onou.ApiError as e:
        ctx.user_data["auth_step"] = "password"
        await render(update, t(lang, "login_fail"))
        return
    except Exception:
        log.error("login error: %s", traceback.format_exc())
        ctx.user_data["auth_step"] = "password"
        await render(update, t(lang, "generic_error"))
        return
    await _finish_login(update, ctx, lang, sess)


async def _do_mfa(update, ctx, lang, code):
    matricule = ctx.user_data.get("auth_matricule", "")
    password = ctx.user_data.get("auth_password", "")
    await render(update, t(lang, "logging_in"))
    try:
        sess = await asyncio.to_thread(onou.login, matricule, password, code)
    except onou.ApiError:
        await render(update, t(lang, "mfa_fail"))
        return
    except Exception:
        log.error("mfa error: %s", traceback.format_exc())
        await render(update, t(lang, "mfa_fail"))
        return
    await _finish_login(update, ctx, lang, sess)


async def _finish_login(update, ctx, lang, sess):
    uid = update.effective_user.id
    sessions.put(uid, sess)          # RAM only
    for k in ("auth_step", "auth_matricule", "auth_password"):
        ctx.user_data.pop(k, None)
    await render(
        update,
        t(lang, "login_ok") + "\n\n" + t(lang, "menu_title"),
        kb.main_menu(lang, True, is_admin(uid)),
    )


# --------------------------------------------------------------------------- booking
def _meal_name(lang, meal):
    return t(lang, f"meal_{meal}")


async def _book_execute(update, ctx, uid, lang):
    sess = sessions.get(uid)
    if not sess:
        await render(update, t(lang, "session_expired"), kb.welcome_kb(lang))
        return
    meal = ctx.user_data.get("bk_meal")
    date = ctx.user_data.get("bk_date")
    depot = ctx.user_data.get("bk_depot")
    if meal is None or not date or depot is None:
        await render(update, t(lang, "booking_state_lost"), _main_markup(uid))
        return

    await render(update, t(lang, "booking_in_progress"))
    try:
        res = await asyncio.to_thread(onou.book, sess, date, meal, depot, today_iso())
    except onou.ApiError as e:
        await render(update, t(lang, "api_error", status=e.status), _main_markup(uid))
        return
    except Exception:
        log.error("book error: %s", traceback.format_exc())
        await render(update, t(lang, "generic_error"), _main_markup(uid))
        return

    depots = []
    try:
        depots = await asyncio.to_thread(onou.get_depots, sess)
    except Exception:
        pass
    dname = next((kb.depot_name(d) for d in depots if int(d.get("id", -1)) == int(depot)), f"#{depot}")

    head = t(lang, "booking_ok") if res["ok"] else t(lang, "booking_fail")
    body = t(lang, "booking_detail_line", date=esc(date), meal=esc(_meal_name(lang, meal)), depot=esc(dname))
    note = t(lang, "bypass_used") if res["ok"] and res["bypassed"] else ""
    await render(update, f"{head}\n\n{body}{note}", _main_markup(uid))


async def _show_reservations(update, uid, lang):
    sess = sessions.get(uid)
    if not sess:
        await render(update, t(lang, "session_expired"), kb.welcome_kb(lang))
        return
    try:
        rows = await asyncio.to_thread(onou.list_reservations, sess)
    except onou.ApiError as e:
        await render(update, t(lang, "api_error", status=e.status), _main_markup(uid))
        return
    except Exception:
        log.error("list error: %s", traceback.format_exc())
        await render(update, t(lang, "generic_error"), _main_markup(uid))
        return

    if not rows:
        await render(update, t(lang, "no_reservations"), _main_markup(uid))
        return

    lines = [t(lang, "res_title"), ""]
    for r in rows:
        meal = _meal_name(lang, _meal_id(r))
        lines.append(
            t(
                lang, "res_line",
                id=r.get("id"),
                date=esc(r.get("date_reserve")),
                meal=esc(meal),
                depot=esc(r.get("depot_fr") or r.get("depot_ar") or ""),
                locked="" if r.get("candelete") else t(lang, "locked_tag"),
            )
        )
    await render(update, "\n".join(lines), kb.reservations_kb(lang, rows))


def _meal_id(r):
    """Map a reservation row to a meal id when possible."""
    txt = (r.get("mealtype_fr") or r.get("mealtype_ar") or "").lower()
    if "petit" in txt or "فطور" in txt:
        return 1
    if "dîner" in txt or "diner" in txt or "عشاء" in txt:
        return 3
    return 2


# --------------------------------------------------------------------------- admin
async def _broadcast(update, ctx, uid, lang, text):
    ids = await asyncio.to_thread(store.all_ids)
    targets = [i for i in ids if int(i) != int(uid)]
    if not targets:
        await render(update, t(lang, "broadcast_empty"), _main_markup(uid))
        return

    prog = await update.effective_chat.send_message(
        t(lang, "broadcast_sending", done=0, total=len(targets)), parse_mode=ParseMode.HTML
    )
    ok = fail = 0
    for n, target in enumerate(targets, 1):
        try:
            await ctx.bot.send_message(
                target, text, parse_mode=ParseMode.HTML, disable_web_page_preview=True
            )
            ok += 1
        except RetryAfter as e:
            await asyncio.sleep(e.retry_after + 1)
            try:
                await ctx.bot.send_message(target, text, parse_mode=ParseMode.HTML)
                ok += 1
            except Exception:
                fail += 1
        except BadRequest:
            try:
                await ctx.bot.send_message(target, text)
                ok += 1
            except Exception:
                fail += 1
        except Forbidden:
            fail += 1
        except Exception:
            fail += 1
        await asyncio.sleep(0.04)
        if n % 25 == 0:
            try:
                await prog.edit_text(
                    t(lang, "broadcast_sending", done=n, total=len(targets)),
                    parse_mode=ParseMode.HTML,
                )
            except Exception:
                pass

    await prog.edit_text(t(lang, "broadcast_done", ok=ok, fail=fail), parse_mode=ParseMode.HTML)


# --------------------------------------------------------------------------- text
async def on_text(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    store.touch(uid)
    lang = lang_of(uid)
    text = (update.message.text or "").strip()

    step = ctx.user_data.get("auth_step")
    if step == "matricule":
        if not text:
            await render(update, t(lang, "ask_matricule"))
            return
        ctx.user_data["auth_matricule"] = text
        ctx.user_data["auth_step"] = "password"
        await render(update, t(lang, "ask_password"))
        return

    if step == "password":
        try:
            await update.message.delete()
        except Exception:
            pass
        await _do_password(update, ctx, lang, text)
        return

    if step == "mfa":
        await _do_mfa(update, ctx, lang, text)
        return

    if ctx.user_data.get("bc_step") == "text" and is_admin(uid):
        ctx.user_data["bc_text"] = text
        ctx.user_data["bc_step"] = "confirm"
        n = max((await asyncio.to_thread(store.count)) - 1, 0)
        await render(
            update,
            t(lang, "broadcast_preview", text=text, n=n),
            kb.broadcast_confirm_kb(lang),
        )
        return

    await show_main(update, uid)


# --------------------------------------------------------------------------- callbacks
async def on_callback(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    data = q.data or ""
    uid = update.effective_user.id
    store.touch(uid)
    lang = lang_of(uid)

    # --- navigation ---------------------------------------------------------
    if data == "m:menu":
        _clear_flow(ctx)
        await show_main(update, uid)
        return

    if data == "m:login":
        if sessions.get(uid):
            await show_main(update, uid)
        else:
            _clear_flow(ctx)
            ctx.user_data["auth_step"] = "matricule"
            await render(update, t(lang, "ask_matricule"))
        return

    if data == "m:logout":
        sessions.delete(uid)
        _clear_flow(ctx)
        await render(update, t(lang, "logout_ok") + "\n\n" + t(lang, "welcome_title"), kb.welcome_kb(lang))
        return

    if data == "m:set":
        await render(update, t(lang, "settings_title"), kb.lang_kb(lang))
        return

    if data.startswith("set:lang:"):
        code = data.split(":")[2]
        lang = store.set_lang(uid, code)
        await render(update, t(lang, "lang_set", lang=config.LANG_NAMES.get(lang, lang)), kb.lang_kb(lang))
        return

    if data == "m:about":
        await render(update, f"{t(lang, 'about_title')}\n\n{t(lang, 'about_body')}", kb.back_kb(lang))
        return

    if data == "m:broadcast":
        if not is_admin(uid):
            await render(update, t(lang, "admin_only"), _main_markup(uid))
            return
        ctx.user_data.pop("bc_text", None)
        ctx.user_data["bc_step"] = "text"
        await render(update, t(lang, "broadcast_prompt"))
        return

    # --- authenticated ------------------------------------------------------
    if not sessions.get(uid) and data.startswith(("m:book", "m:res", "m:rest", "b:", "r:")):
        await render(update, t(lang, "not_logged_in"), kb.welcome_kb(lang))
        return

    if data == "m:book":
        for k in ("bk_meal", "bk_date", "bk_depot"):
            ctx.user_data.pop(k, None)
        await render(update, t(lang, "choose_meal"), kb.meal_kb(lang))
        return

    if data.startswith("b:meal:"):
        ctx.user_data["bk_meal"] = int(data.split(":")[2])
        await render(update, t(lang, "choose_date"), kb.date_kb(lang, datetime.now(TZ).date()))
        return

    if data.startswith("b:date:"):
        date = data.split(":", 2)[2]
        ctx.user_data["bk_date"] = date
        meal = ctx.user_data.get("bk_meal", 2)
        sess = sessions.get(uid)
        try:
            depots = await asyncio.to_thread(onou.get_depots, sess)
        except Exception:
            await render(update, t(lang, "generic_error"), _main_markup(uid))
            return
        markup = kb.depot_kb(lang, depots, meal)
        if markup is None:
            await render(update, t(lang, "no_restaurants"), kb.meal_kb(lang))
            return
        await render(update, t(lang, "choose_restaurant"), markup)
        return

    if data.startswith("b:dep:"):
        ctx.user_data["bk_depot"] = int(data.split(":")[2])
        meal = ctx.user_data.get("bk_meal", 2)
        date = ctx.user_data.get("bk_date", today_iso())
        depot = ctx.user_data["bk_depot"]
        sess = sessions.get(uid)
        try:
            depots = await asyncio.to_thread(onou.get_depots, sess)
        except Exception:
            depots = []
        dname = next((kb.depot_name(d) for d in depots if int(d.get("id", -1)) == depot), f"#{depot}")
        bypass = t(lang, "bypass_tag") if date == today_iso() else ""
        await render(
            update,
            t(lang, "confirm_title") + "\n" + t(
                lang, "confirm_body",
                meal=esc(_meal_name(lang, meal)), date=esc(date), depot=esc(dname), bypass=bypass,
            ),
            kb.confirm_kb(lang),
        )
        return

    if data == "b:go":
        await _book_execute(update, ctx, uid, lang)
        return

    if data == "m:res":
        await _show_reservations(update, uid, lang)
        return

    if data == "m:rest":
        sess = sessions.get(uid)
        try:
            depots = await asyncio.to_thread(onou.get_depots, sess)
        except Exception:
            await render(update, t(lang, "generic_error"), _main_markup(uid))
            return
        lines = [t(lang, "rest_title"), ""]
        for d in depots:
            flags = "".join(
                e if kb.serves(d, m) else "·"
                for m, e in ((1, "🌅"), (2, "🍽"), (3, "🌙"))
            )
            lines.append(t(lang, "rest_line", flags=flags, id=d.get("id"), name=esc(kb.depot_name(d))))
        await render(update, "\n".join(lines), _main_markup(uid))
        return

    if data.startswith("r:can:"):
        rid = int(data.split(":")[2])
        sess = sessions.get(uid)
        try:
            st, resp = await asyncio.to_thread(onou.cancel, sess, rid)
        except Exception:
            await render(update, t(lang, "generic_error"), _main_markup(uid))
            return
        ok = st in (200, 201, 204) and not (
            isinstance(resp, str) and "can't delete" in resp.lower()
        )
        if ok:
            await render(update, t(lang, "cancel_ok", id=rid), _main_markup(uid))
        elif st == 400:
            await render(update, t(lang, "cancel_locked"), _main_markup(uid))
        else:
            await render(update, t(lang, "cancel_fail", id=rid), _main_markup(uid))
        return

    # --- broadcast ----------------------------------------------------------
    if data == "bc:go":
        if not is_admin(uid):
            await render(update, t(lang, "admin_only"), _main_markup(uid))
            return
        text = ctx.user_data.get("bc_text")
        if not text:
            ctx.user_data["bc_step"] = "text"
            await render(update, t(lang, "broadcast_prompt"))
            return
        ctx.user_data.pop("bc_step", None)
        ctx.user_data.pop("bc_text", None)
        await _broadcast(update, ctx, uid, lang, text)
        return

    if data == "bc:cancel":
        ctx.user_data.pop("bc_step", None)
        ctx.user_data.pop("bc_text", None)
        await render(update, t(lang, "broadcast_aborted"), _main_markup(uid))
        return

    await show_main(update, uid)


# --------------------------------------------------------------------------- main
async def _post_init(app: Application):
    cmds = [
        BotCommand("start", "القائمة الرئيسية / Main menu"),
        BotCommand("help", "المساعدة / Help"),
        BotCommand("settings", "الإعدادات واللغة / Settings"),
        BotCommand("about", "حول والخصوصية / About"),
        BotCommand("login", "تسجيل الدخول / Log in"),
        BotCommand("logout", "تسجيل الخروج / Log out"),
    ]
    try:
        await app.bot.set_my_commands(cmds)
    except Exception:
        log.warning("could not set bot commands")


def main():
    if not config.BOT_TOKEN:
        raise SystemExit("BOT_TOKEN is not set. Put it in .env or the environment.")

    store.init()  # purges any legacy credential store, creates the minimal schema
    app = Application.builder().token(config.BOT_TOKEN).post_init(_post_init).build()

    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("help", cmd_help))
    app.add_handler(CommandHandler("about", cmd_about))
    app.add_handler(CommandHandler("settings", cmd_settings))
    app.add_handler(CommandHandler("login", cmd_login))
    app.add_handler(CommandHandler("logout", cmd_logout))
    app.add_handler(CommandHandler("cancel", cmd_cancel))
    app.add_handler(CommandHandler("broadcast", cmd_broadcast))
    app.add_handler(CallbackQueryHandler(on_callback))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))

    log.info("unimenu starting (tz=%s, admin=%s)", config.TZ, config.ADMIN_ID)
    app.run_polling(allowed_updates=Update.ALL_TYPES, drop_pending_updates=True)


if __name__ == "__main__":
    main()
