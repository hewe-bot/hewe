#!/usr/bin/env python3
"""Sendet eine Test-E-Mail und prüft vorher SMTP- und IMAP-Zugang genau."""

import imaplib
import logging
import os
import smtplib
import sys
import time

from crawler import send_email

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
log = logging.getLogger("test-mail")


def mask_address(addr):
    if "@" not in addr:
        return f"<unbekanntes Format, {len(addr)} Zeichen>"
    name, domain = addr.split("@", 1)
    shown = name[:2] + "***" if len(name) > 2 else name + "***"
    return f"{shown}@{domain}"


def check_imap(user, password):
    """Gegenprobe über IMAP: zeigt eindeutig, ob das Passwort selbst gültig ist."""
    log.info("Gegenprobe: IMAP-Login bei imap.gmail.com (zeigt, ob das Passwort gültig ist) ...")
    try:
        conn = imaplib.IMAP4_SSL("imap.gmail.com", 993)
        conn.login(user, password)
        conn.logout()
    except imaplib.IMAP4.error as exc:
        message = str(exc)
        if "AUTHENTICATIONFAILED" in message or "Invalid credentials" in message:
            log.error(
                "  ERGEBNIS: Passwort UNGÜLTIG. Google sagt beim IMAP-Login: %s",
                message[:200],
            )
            log.error(
                "  → SMTP_PASS ist kein gültiges App-Passwort: unter "
                "myaccount.google.com/apppasswords ein NEUES App-Passwort erstellen "
                "(Typ 'Mail'), komplett ohne Leerzeichen ins Secret kopieren."
            )
            return False
        log.warning("  IMAP-Antwort: %s", message[:200])
        return None
    except Exception as exc:
        log.warning("  IMAP nicht erreichbar (%s) – überspringe Gegenprobe.", exc)
        return None
    log.info("  ERGEBNIS: Passwort ist GÜLTIG (IMAP-Login erfolgreich).")
    return True


def check_smtp(host, port, user, password, use_ssl):
    label = "SMTP_SSL (implizites TLS)" if use_ssl else "STARTTLS"
    log.info("SMTP-Test: %s:%d (%s) ...", host, port, label)
    try:
        if use_ssl:
            smtp = smtplib.SMTP_SSL(host, port, timeout=30)
        else:
            smtp = smtplib.SMTP(host, port, timeout=30)
    except Exception as exc:
        log.error("  Verbindungsaufbau fehlgeschlagen: %s", exc)
        return False
    with smtp:
        try:
            code, _ = smtp.noop()
            log.info("  Server-Begrüßung OK (%s)", code)
            if not use_ssl:
                code, _ = smtp.starttls()
                smtp.ehlo()
                log.info("  STARTTLS OK (%s)", code)
            code, _ = smtp.noop()
            log.info("  Verschlüsselte Verbindung steht (NOOP %s)", code)
            smtp.login(user, password)
        except smtplib.SMTPAuthenticationError as exc:
            log.error(
                "  Google hat die Zugangsdaten ABGELEHNT: (%s) %s",
                exc.smtp_code,
                exc.smtp_error.decode("utf-8", errors="replace")[:200],
            )
            return False
        except smtplib.SMTPServerDisconnected:
            log.error(
                "  Google hat die Verbindung beim Login GESCHLOSSEN (ohne Fehlermeldung). "
                "Das passiert, wenn Google Logins aus Rechenzentren (GitHub Actions) "
                "vorsorglich blockiert – kein Code- oder Passwort-Formatproblem."
            )
            return False
        except Exception as exc:
            log.error("  Fehlgeschlagen: %s", exc)
            return False
    log.info("  Login erfolgreich!")
    return True


def main():
    host = os.environ.get("SMTP_HOST", "").strip()
    port = os.environ.get("SMTP_PORT", "465").strip()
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

    imap_ok = check_imap(user, password)
    if imap_ok is False:
        return 1

    port_num = int(port)
    ok = check_smtp(host, port_num, user, password, use_ssl=(port_num == 465))
    if not ok and port_num != 465:
        log.info("Zweiter Versuch über Port 465 (SMTP_SSL) ...")
        time.sleep(2)
        ok = check_smtp(host, 465, user, password, use_ssl=True)
    if not ok and imap_ok is True:
        log.error(
            "Passwort ist korrekt, aber Google blockiert den SMTP-Login aus GitHub Actions. "
            "Prüfe unter myaccount.google.com → Sicherheit → 'Sicherheitsereignisse', "
            "ob Google Anmeldeversuche blockiert hat, und bestätige sie dort. "
            "Danach diesen Test erneut starten."
        )
        return 1
    if not ok:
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
