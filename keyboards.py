#!/usr/bin/env python3
"""Localized inline keyboards for unimenu."""
from datetime import timedelta

from telegram import InlineKeyboardButton as B
from telegram import InlineKeyboardMarkup as M

from i18n import t

MEAL_EMOJI = {1: "🌅", 2: "🍽", 3: "🌙"}


def _btn(text, cb):
    return B(text[:64], callback_data=cb)


def depot_name(d: dict) -> str:
    return (
        d.get("nameFR")
        or d.get("nameAR")
        or d.get("depot_fr")
        or d.get("depot_ar")
        or f"#{d.get('id')}"
    )


def serves(d: dict, meal: int) -> bool:
    key = {1: "breakfast", 2: "lunch", 3: "dinner"}[meal]
    v = d.get(key)
    try:
        return bool(int(v))
    except (TypeError, ValueError):
        return bool(v)


# --------------------------------------------------------------------------- menus
def welcome_kb(lang: str) -> M:
    return M(
        [
            [B(t(lang, "btn_login"), callback_data="m:login")],
            [
                _btn(t(lang, "btn_settings"), "m:set"),
                _btn(t(lang, "btn_about"), "m:about"),
            ],
        ]
    )


def main_menu(lang: str, logged_in: bool, is_admin: bool = False) -> M:
    rows = []
    if logged_in:
        rows.append([_btn(t(lang, "btn_book"), "m:book")])
        rows.append(
            [
                _btn(t(lang, "btn_res"), "m:res"),
                _btn(t(lang, "btn_rest"), "m:rest"),
            ]
        )
    else:
        rows.append([B(t(lang, "btn_login"), callback_data="m:login")])
    rows.append(
        [
            _btn(t(lang, "btn_settings"), "m:set"),
            _btn(t(lang, "btn_about"), "m:about"),
        ]
    )
    if logged_in:
        rows.append([_btn(t(lang, "btn_logout"), "m:logout")])
    if is_admin:
        rows.append([_btn(t(lang, "btn_broadcast"), "m:broadcast")])
    return M(rows)


def back_kb(lang: str, target: str = "m:menu") -> M:
    return M([[B(t(lang, "btn_back"), callback_data=target)]])


def lang_kb(lang: str) -> M:
    return M(
        [
            [B("العربية", callback_data="set:lang:ar")],
            [B("English", callback_data="set:lang:en")],
            [B("Français", callback_data="set:lang:fr")],
            [B(t(lang, "btn_back"), callback_data="m:menu")],
        ]
    )


def meal_kb(lang: str) -> M:
    rows = [
        [B(f"{MEAL_EMOJI[m]} {t(lang, f'meal_{m}')}", callback_data=f"b:meal:{m}")]
        for m in (1, 2, 3)
    ]
    rows.append([B(t(lang, "btn_back"), callback_data="m:menu")])
    return M(rows)


def date_kb(lang: str, base_date) -> M:
    opts = [
        (t(lang, "date_today"), 0),
        (t(lang, "date_tomorrow"), 1),
        (t(lang, "date_plus2"), 2),
        (t(lang, "date_plus3"), 3),
    ]
    rows = []
    for label, off in opts:
        d = (base_date + timedelta(days=off)).isoformat()
        suffix = t(lang, "today_tag") if off == 0 else ""
        rows.append([B(f"{label}{suffix}", callback_data=f"b:date:{d}")])
    rows.append([B(t(lang, "btn_back"), callback_data="m:book")])
    return M(rows)


def depot_kb(lang: str, depots, meal: int) -> M | None:
    rows = []
    for d in depots:
        if not serves(d, meal):
            continue
        label = f"{depot_name(d)} · #{d.get('id')}"
        rows.append([B(label[:60], callback_data=f"b:dep:{d.get('id')}")])
    if not rows:
        return None
    rows.append([B(t(lang, "btn_back"), callback_data="m:book")])
    return M(rows)


def confirm_kb(lang: str) -> M:
    return M(
        [
            [B(t(lang, "confirm_yes"), callback_data="b:go")],
            [B(t(lang, "btn_cancel"), callback_data="m:menu")],
        ]
    )


def reservations_kb(lang: str, rows) -> M:
    buttons = []
    for r in rows:
        if r.get("candelete"):
            rid = r.get("id")
            buttons.append([B(t(lang, "cancel_btn", id=rid)[:60], callback_data=f"r:can:{rid}")])
    buttons.append([B(t(lang, "btn_back"), callback_data="m:menu")])
    return M(buttons)


def broadcast_confirm_kb(lang: str) -> M:
    return M(
        [
            [B(t(lang, "broadcast_send"), callback_data="bc:go")],
            [B(t(lang, "broadcast_cancel"), callback_data="bc:cancel")],
        ]
    )
