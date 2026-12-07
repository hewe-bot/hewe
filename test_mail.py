#!/usr/bin/env python3
"""Sendet eine Test-E-Mail und prüft vorher die SMTP-Einstellungen."""

import logging
import os
import sys

from crawler import send_email

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
log = logging.getLogger("test-mail")


def mask_address(addr):
    if "@" not in addr:
        return f"<unbekanntes Format, {len(addr)} Zeichen>"
    name, domain = addr.split("@", 1)
    shown = name[:2] + "***" if len(name) > 2 else name + "***"
    return f"{shown}@{domain}"


def main():
    host = os.environ.get("SMTP_HOST", "").strip()
    port = os.environ.get("SMTP_PORT", "587").strip()
    user = os.environ.get("SMTP_USER", "").strip()
    password = "".join(os.environ.get("SMTP_PASS", "").split())
    to = os.environ.get("MAIL_TO", "").strip()

    log.info("Diagnose (keine Geheimnisse im Log):")
    log.info("  SMTP_HOST = %s", host or "<leer!>")
    log.info("  SMTP_PORT = %s", port or "<leer!>")
    log.info("  SMTP_USER = %s", mask_address(user) if user else "<leer!>")
    log.info("  SMTP_PASS = %d Zeichen (ein Gmail-App-Passwort hat genau 16)", len(password))
    log.info("  MAIL_TO   = %s", mask_address(to) if to else "<leer!>")

    problems = []
    if host != "smtp.gmail.com":
        problems.append("SMTP_HOST sollte für Gmail genau 'smtp.gmail.com' sein.")
    if port not in ("465", "587"):
        problems.append("SMTP_PORT sollte für Gmail '465' sein (oder '587').")
    if port == "587":
        log.warning(
            "SMTP_PORT = 587 (STARTTLS) wird von GitHub-Actions-Runnern her oft von Gmail "
            "abgebrochen – empfohlen ist SMTP_PORT = 465 (SMTP_SSL)."
        )
    if user != to:
        problems.append("SMTP_USER und MAIL_TO sollten bei Gmail beide deine Adresse sein.")
    if len(password) != 16:
        problems.append(
            "SMTP_PASS hat nicht 16 Zeichen – es muss das 16-stellige APP-Passwort sein "
            "(myaccount.google.com/apppasswords), nicht das normale Gmail-Passwort."
        )
    for problem in problems:
        log.error("Prüfe: %s", problem)
    if problems:
        return 1

    ok = send_email(
        "[hewe-bot] Test-E-Mail",
        "Hurra! Deine E-Mail-Zugangsdaten funktionieren.\n\n"
        "Ab jetzt bekommst du hier deine neuen News vom hewe-bot.",
    )
    if ok:
        log.info("Test-E-Mail erfolgreich gesendet an %s – auch im Spam-Ordner nachsehen!", mask_address(to))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
