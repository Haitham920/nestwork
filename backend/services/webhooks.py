"""HMAC-signed webhooks: X-Nestwork-Signature = sha256=HMAC(secret, timestamp + '.' + body)."""
import hashlib
import hmac
import json
import threading
import time

import requests
from flask import current_app

from models import Webhook

EVENTS = ("member.verified", "opportunity.created", "event.created", "ping")


def sign(secret: str, timestamp: str, body: str) -> str:
    mac = hmac.new(secret.encode(), f"{timestamp}.{body}".encode(), hashlib.sha256)
    return "sha256=" + mac.hexdigest()


def _post(url, secret, event, payload):
    body = json.dumps({"event": event, "data": payload}, separators=(",", ":"), default=str)
    ts = str(int(time.time()))
    headers = {"Content-Type": "application/json", "X-Nestwork-Event": event, "X-Nestwork-Timestamp": ts,
               "X-Nestwork-Signature": sign(secret, ts, body)}
    try:
        r = requests.post(url, data=body, headers=headers, timeout=5)
        return r.status_code
    except Exception as exc:   # delivery problems must never break the API call that triggered them
        return str(exc)


def deliver_test(webhook):
    return _post(webhook.url, webhook.secret, "ping", {"message": "Nestwork test event"})


def dispatch(community_id: int, event: str, payload: dict) -> None:
    hooks = [(w.url, w.secret) for w in Webhook.query.filter_by(community_id=community_id, active=True)
             if event in w.events.split(",")]
    if not hooks:
        return

    def run():
        for url, secret in hooks:
            _post(url, secret, event, payload)

    if current_app.config.get("WEBHOOKS_ASYNC"):
        threading.Thread(target=run, daemon=True).start()
    else:
        run()
