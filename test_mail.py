#!/usr/bin/env python3
"""Sendet eine Test-E-Mail, um SMTP-Zugangsdaten zu prüfen."""

import logging
import os
import sys

from crawler import send_email

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
log = logging.getLogger("test-mail")


def main():
    to = os.environ.get("MAIL_TO", "").strip()
    if not to:
        log.error("MAIL_TO ist nicht gesetzt – Secret prüfen.")
        return 1
    ok = send_email(
        "[hewe-bot] Test-E-Mail",
        "Hurra! Deine E-Mail-Zugangsdaten funktionieren.\n\n"
        "Ab jetzt bekommst du hier deine neuen News vom hewe-bot.",
    )
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
