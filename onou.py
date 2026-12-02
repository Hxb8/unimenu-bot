#!/usr/bin/env python3
"""
ONOU / WebEtu API client for unimenu.

  WebEtu  https://api-webetu.mesrs.dz        login, student data
  ONOU    https://gs-api.onou.dz/api         restaurants, meal reservations

ONOU requests are HMAC-SHA256 signed:
    X-Timestamp = unix seconds
    X-Nonce     = uuid4
    X-Signature = hex(HMAC(key, f"{ts}|{nonce}|{body}"))
where body is the exact JSON string ("" for GET).
"""
import hashlib
import hmac
import json
import time
import urllib.parse
import uuid as uuidlib

import requests

import config

_session = requests.Session()
_session.headers.update({"User-Agent": config.USER_AGENT})


# --------------------------------------------------------------------------- errors
class ApiError(Exception):
    def __init__(self, status, data):
        self.status = status
        self.data = data
        super().__init__(f"HTTP {status}: {str(data)[:300]}")


class MfaRequired(Exception):
    """Credentials are valid but a two-factor code is needed."""


# --------------------------------------------------------------------------- helpers
def _read(resp):
    try:
        return resp.status_code, resp.json()
    except ValueError:
        return resp.status_code, resp.text


def _sign(ts, nonce, body):
    msg = f"{ts}|{nonce}|{body}".encode()
    return hmac.new(config.HMAC_KEY, msg, hashlib.sha256).hexdigest()


def onou_call(path, token, params=None, method="GET", body=None, auth=None):
    """Low-level ONOU request. Returns (status, decoded_json-ish)."""
    url = config.ONOU_BASE + path
    if params:
        url += "?" + urllib.parse.urlencode(params)

    body_str = "" if body is None else json.dumps(body, separators=(",", ":"), ensure_ascii=False)
    ts = str(int(time.time()))
    nonce = str(uuidlib.uuid4())
    headers = {
        "authorization": auth if auth is not None else ("Bearer " + token),
        "Accept": "application/json",
        "X-Timestamp": ts,
        "X-Nonce": nonce,
        "X-Signature": _sign(ts, nonce, body_str),
    }
    data = None
    if body is not None:  # axios sends a body for DELETE too
        headers["Content-Type"] = "application/json"
        data = body_str.encode("utf-8")

    resp = _session.request(method, url, data=data, headers=headers, timeout=config.TIMEOUT)
    return _read(resp)


# --------------------------------------------------------------------------- WebEtu
def webutu_login(username, password, mfa=None):
    payload = {"username": username, "password": password}
    if mfa:
        payload["mfaKey"] = mfa
    resp = _session.post(
        config.WEBETU_BASE + "/api/authentication/v1/",
        json=payload,
        headers={"Accept": "application/json", "Content-Type": "application/json"},
        timeout=config.TIMEOUT,
    )
    return _read(resp)


def webutu_get(path, token):
    resp = _session.get(
        config.WEBETU_BASE + path,
        headers={"authorization": token, "Accept": "application/json"},
        timeout=config.TIMEOUT,
    )
    return _read(resp)


def student_context(token, uuid):
    """Return (dia, wilaya, residence) for the current academic year."""
    st, annee = webutu_get("/api/infos/AnneeAcademiqueEncours", token)
    if st != 200 or not isinstance(annee, dict):
        raise ApiError(st, annee)

    st, dias = webutu_get(f"/api/infos/bac/{uuid}/dias", token)
    if st != 200 or not isinstance(dias, list) or not dias:
        raise ApiError(st, dias)

    year_id = str(annee.get("id"))
    dia = next((d for d in dias if str(d.get("anneeAcademiqueId")) == year_id), dias[0])

    st, wil = webutu_get(f"/api/infos/wilayaInscription/{dia['id']}", token)
    if st != 200:
        raise ApiError(st, wil)
    wilaya = wil if isinstance(wil, str) else str(wil)

    residence = dia.get("idResidance")
    return dia, wilaya, residence


# --------------------------------------------------------------------------- session
def connect(sess):
    """Establish the ONOU session for a WebEtu token (POST /loginpwebetu)."""
    body = {
        "uuid": sess["uuid"],
        "wilaya": sess["wilaya"],
        "residence": sess.get("residence"),
        "token": sess["token"],
    }
    st, data = 0, None
    for auth in (sess["token"], "Bearer " + sess["token"]):
        st, data = onou_call("/loginpwebetu", sess["token"], method="POST", body=body, auth=auth)
        if st in (200, 201):
            break
    if st not in (200, 201):
        raise ApiError(st, data)

    # Adopt a returned token if the server hands one back.
    if isinstance(data, dict):
        d = data.get("data")
        if isinstance(d, dict) and d.get("token"):
            sess["token"] = d["token"]
    return sess


def login(username, password, mfa=None):
    """Full login: WebEtu -> context -> ONOU exchange. Returns a session dict."""
    st, data = webutu_login(username, password, mfa)
    if st != 200 or not isinstance(data, dict):
        raise ApiError(st, data)
    if data.get("mfaEnable") and not mfa:
        raise MfaRequired()
    token = data.get("token")
    if not token:
        raise ApiError(st, data)

    uuid = data.get("uuid")
    _dia, wilaya, residence = student_context(token, uuid)
    sess = {
        "token": token,
        "uuid": uuid,
        "wilaya": wilaya,
        "residence": residence,
        "expires_at": data.get("expirationDate"),
    }
    connect(sess)
    return sess


# --------------------------------------------------------------------------- ONOU data
def _common_params(sess):
    return {"uuid": sess["uuid"], "wilaya": sess["wilaya"], "token": sess["token"]}


def get_depots(sess):
    st, data = onou_call("/getdepotres", sess["token"], params=_common_params(sess))
    if st != 200:
        raise ApiError(st, data)
    if isinstance(data, dict):
        return data.get("depots", [])
    return data or []


def list_reservations(sess):
    st, data = onou_call("/meal-reservations/student", sess["token"], params=_common_params(sess))
    if st != 200:
        raise ApiError(st, data)
    if isinstance(data, dict):
        return data.get("data", []) or []
    return data or []


def _book_once(sess, date_value, meal_type, depot_id):
    detail = json.dumps(
        {"date_reserve": date_value, "menu_type": int(meal_type), "idDepot": int(depot_id)},
        separators=(",", ":"),
    )
    body = {
        "uuid": sess["uuid"],
        "wilaya": sess["wilaya"],
        "token": sess["token"],
        "details": [detail],
    }
    return onou_call("/reservemeal", sess["token"], method="POST", body=body)


def _items(data):
    if isinstance(data, dict):
        v = data.get("data")
        return v if isinstance(v, list) else []
    return data if isinstance(data, list) else []


def is_accepted(data):
    return any(isinstance(i, dict) and i.get("status") is True for i in _items(data))


def book(sess, date_iso, meal_type, depot_id, today_iso=None):
    """
    Book a meal. If date_iso is today, use the same-day bypass encodings.
    Returns dict: {ok, encoding, status, data, bypassed}
    """
    today_iso = today_iso or time.strftime("%Y-%m-%d")
    if date_iso == today_iso:
        encodings = config.same_day_encodings(date_iso)
        bypassed = True
    else:
        encodings = [date_iso]
        bypassed = False

    last = (0, None, date_iso)
    for enc in encodings:
        st, data = _book_once(sess, enc, meal_type, depot_id)
        last = (st, data, enc)
        if st in (200, 201) and is_accepted(data):
            return {"ok": True, "encoding": enc, "status": st, "data": data, "bypassed": bypassed}
        if st not in (200, 201):
            break

    st, data, enc = last
    return {"ok": False, "encoding": enc, "status": st, "data": data, "bypassed": bypassed}


def cancel(sess, reservation_id):
    body = {
        "data": {
            "uuid": sess["uuid"],
            "wilaya": sess["wilaya"],
            "residence": sess.get("residence"),
            "token": sess["token"],
        }
    }
    return onou_call(f"/reservemeal/{int(reservation_id)}", sess["token"], method="DELETE", body=body)
