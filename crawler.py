#!/usr/bin/env python3
"""News-Monitor: prüft Quellen auf neue Beiträge und sendet eine E-Mail."""

import hashlib
import json
import logging
import os
import smtplib
import sys
from email.message import EmailMessage
from email.utils import formatdate
from pathlib import Path

import feedparser
import requests
import yaml
from bs4 import BeautifulSoup

BASE_DIR = Path(__file__).resolve().parent
SOURCES_FILE = BASE_DIR / "sources.yaml"
STATE_FILE = BASE_DIR / "state.json"

MAX_SEEN_PER_SOURCE = 2000
REQUEST_TIMEOUT = 20
MAX_ITEMS_PER_SOURCE = 10

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
log = logging.getLogger("news-monitor")

USER_AGENT = "hewe-bot/1.0 (+news monitor)"


def load_sources():
    if not SOURCES_FILE.exists():
        log.warning("Keine sources.yaml gefunden – nichts zu tun.")
        return []
    with SOURCES_FILE.open(encoding="utf-8") as fh:
        data = yaml.safe_load(fh) or []
    sources = []
    for entry in data:
        if not isinstance(entry, dict) or not entry.get("url"):
            log.warning("Ungültiger Quellen-Eintrag übersprungen: %r", entry)
            continue
        sources.append(
            {
                "name": entry.get("name") or entry["url"],
                "url": entry["url"],
                "type": (entry.get("type") or "auto").lower(),
            }
        )
    return sources


def load_state():
    if STATE_FILE.exists():
        try:
            with STATE_FILE.open(encoding="utf-8") as fh:
                return json.load(fh)
        except (json.JSONDecodeError, OSError) as exc:
            log.error("state.json unlesbar (%s) – starte mit leerem Stand.", exc)
    return {"sources": {}}


def save_state(state):
    with STATE_FILE.open("w", encoding="utf-8") as fh:
        json.dump(state, fh, ensure_ascii=False, indent=2, sort_keys=True)


def item_id(link, title):
    raw = (link or title or "").strip().lower()
    return hashlib.sha1(raw.encode("utf-8")).hexdigest()


def fetch(url):
    resp = requests.get(
        url,
        timeout=REQUEST_TIMEOUT,
        headers={"User-Agent": USER_AGENT},
    )
    resp.raise_for_status()
    return resp


def looks_like_feed(resp):
    ctype = resp.headers.get("Content-Type", "").lower()
    body = resp.text[:2000].lstrip().lower()
    return "xml" in ctype or body.startswith("<?xml") or "<feed" in body or "<rss" in body


def parse_rss(content):
    parsed = feedparser.parse(content)
    items = []
    for entry in parsed.entries:
        title = (entry.get("title") or "").strip()
        link = (entry.get("link") or "").strip()
        if not title and not link:
            continue
        items.append({"title": title or link, "link": link, "summary": clean_summary(entry.get("summary") or "")})
    return items


def clean_summary(text):
    if not text:
        return ""
    stripped = BeautifulSoup(text, "html.parser").get_text(" ", strip=True)
    return stripped[:300]


def parse_html(html):
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header", "aside", "form"]):
        tag.decompose()
    items = []
    seen = set()
    for anchor in soup.find_all("a", href=True):
        title = anchor.get_text(" ", strip=True)
        if len(title) < 25 or title in seen:
            continue
        seen.add(title)
        items.append({"title": title, "link": anchor["href"], "summary": ""})
    return items[:50]


def check_source(source, state_entry, allow_all_new):
    url = source["url"]
    src_type = source["type"]
    try:
        resp = fetch(url)
    except Exception as exc:
        log.warning("Quelle nicht erreichbar: %s (%s)", url, exc)
        return []

    if src_type == "auto" and looks_like_feed(resp):
        src_type = "rss"
    elif src_type == "auto":
        src_type = "html"

    if src_type == "rss":
        items = parse_rss(resp.text)
    else:
        items = parse_html(resp.text)

    seen = state_entry.setdefault("seen", [])
    seen_set = set(seen)
    first_run = len(seen) == 0
    fresh = []
    for item in items:
        iid = item_id(item["link"], item["title"])
        if iid in seen_set:
            continue
        item["id"] = iid
        fresh.append(item)

    if fresh:
        for item in fresh:
            seen_set.add(item["id"])
        seen[:] = (seen + [i["id"] for i in fresh])[-MAX_SEEN_PER_SOURCE:]
        if first_run and not allow_all_new:
            return []

    return fresh[:MAX_ITEMS_PER_SOURCE]


def _smtp_send(host, port, user, password, msg):
    if port == 465:
        with smtplib.SMTP_SSL(host, port, timeout=30) as smtp:
            smtp.login(user, password)
            smtp.send_message(msg)
    else:
        with smtplib.SMTP(host, port, timeout=30) as smtp:
            smtp.starttls()
            smtp.login(user, password)
            smtp.send_message(msg)


def send_email(subject, text):
    host = os.environ.get("SMTP_HOST", "").strip()
    user = os.environ.get("SMTP_USER", "").strip()
    password = "".join(os.environ.get("SMTP_PASS", "").split())
    mail_from = os.environ.get("SMTP_FROM", "").strip() or user
    mail_to = os.environ.get("MAIL_TO", "").strip()

    if not all([host, user, password, mail_to]):
        log.warning(
            "SMTP-Zugangsdaten fehlen (SMTP_HOST, SMTP_USER, SMTP_PASS, MAIL_TO) – "
            "E-Mail wird übersprungen. Neue Beiträge: %s",
            text,
        )
        return False

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = mail_from
    msg["To"] = mail_to
    msg["Date"] = formatdate(localtime=True)
    msg.set_content(text)

    port = int(os.environ.get("SMTP_PORT", "465"))
    try:
        try:
            _smtp_send(host, port, user, password, msg)
        except smtplib.SMTPServerDisconnected as exc:
            if port == 465:
                raise
            log.warning(
                "STARTTLS auf Port %d wurde abgebrochen (%s) – "
                "zweiter Versuch über Port 465 (SMTP_SSL).",
                port,
                exc,
            )
            _smtp_send(host, 465, user, password, msg)
    except smtplib.SMTPAuthenticationError as exc:
        log.error(
            "Gmail hat den Login abgelehnt: Prüfe SMTP_USER und SMTP_PASS – "
            "es muss ein App-Passwort sein (16 Zeichen, nicht das normale Gmail-Passwort). (%s)",
            exc,
        )
        raise
    except smtplib.SMTPServerDisconnected as exc:
        log.error(
            "Verbindung beim Login unerwartet getrennt (Port 465): "
            "Prüfe SMTP_PASS (App-Passwort ohne Leerzeichen) und SMTP_USER. (%s)",
            exc,
        )
        raise
    log.info("E-Mail gesendet an %s", mail_to)
    return True


def build_digest(new_items):
    if not new_items:
        return None, None
    count = sum(len(items) for _, items in new_items)
    subject = f"[hewe-bot] {count} neue News"
    lines = [f"Es gibt {count} neue Beitrag(s):", ""]
    for source_name, items in new_items:
        lines.append(f"=== {source_name} ===")
        for item in items:
            lines.append(f"- {item['title']}")
            if item.get("link"):
                lines.append(f"  {item['link']}")
            if item.get("summary"):
                lines.append(f"  {item['summary']}")
            lines.append("")
    return subject, "\n".join(lines)


def main():
    sources = load_sources()
    if not sources:
        return 0

    state = load_state()
    allow_all_new = os.environ.get("FIRST_RUN_EMAIL", "0") == "1"
    new_items = []

    for source in sources:
        key = hashlib.sha1(source["url"].encode("utf-8")).hexdigest()[:12]
        state_entry = state["sources"].setdefault(key, {"name": source["name"], "seen": []})
        state_entry["name"] = source["name"]
        state_entry["last_run"] = formatdate(localtime=True)
        fresh = check_source(source, state_entry, allow_all_new and len(state_entry["seen"]) == 0)
        if fresh:
            log.info("%s: %d neue Beitrag(s)", source["name"], len(fresh))
            new_items.append((source["name"], fresh))

    save_state(state)

    if new_items:
        subject, text = build_digest(new_items)
        send_email(subject, text)
    else:
        log.info("Keine neuen Beiträge.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
