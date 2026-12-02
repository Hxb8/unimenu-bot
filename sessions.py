#!/usr/bin/env python3
"""
In-memory session store. NOTHING here is ever written to disk.

A session holds the WebEtu/ONOU token and the student identifiers needed to call
the API. It is created at login and destroyed on logout or process restart, so
credentials never persist and cannot be recovered from the host.

This is the core of the "we do not store your credentials" promise.
"""
import threading

_LOCK = threading.Lock()
_SESSIONS: dict[int, dict] = {}


def get(tg_id):
    with _LOCK:
        s = _SESSIONS.get(int(tg_id))
        return dict(s) if s else None


def put(tg_id, sess: dict):
    with _LOCK:
        sess = dict(sess)
        sess.pop("password", None)  # never keep a password
        _SESSIONS[int(tg_id)] = sess


def update(tg_id, **fields):
    with _LOCK:
        s = _SESSIONS.get(int(tg_id))
        if s is not None:
            s.update(fields)


def delete(tg_id):
    with _LOCK:
        _SESSIONS.pop(int(tg_id), None)


def clear():
    with _LOCK:
        _SESSIONS.clear()


def count():
    with _LOCK:
        return len(_SESSIONS)
