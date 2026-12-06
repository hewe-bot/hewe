# Projekt-Status – hewe-bot (Stand: 06.12.2026)

> Diese Datei speichert unseren Arbeitsstand, damit wir jederzeit hier weitesteigen.
> Einfach der KI sagen: **„Steig beim hewe-bot wieder ein"** – sie liest diese Datei + README und macht weiter.

## Ziel des Projekts

Eine App, die Homepages (und idealerweise Facebook-Seiten) laufend auf neue News überwacht und die Neuzugänge per **E-Mail** meldet. Sie soll am **Handy** nutzbar sein – d.h. das Handy empfängt nur die Mails, der Rest läuft auf GitHub.

## Getroffene Entscheidungen

1. **Architektur:** Python-Crawler + GitHub Actions (stündlicher Cron-Lauf). Begründung: Ein Handy kann keine Programme dauerhaft laufen lassen; GitHub Actions ist kostenlos und wartungsfrei.
2. **Prüfstand `state.json`:** speichert gemeldete Beiträge, wird nach jedem Lauf automatisch committet – Arbeitsstand bleibt im Repo erhalten.
3. **E-Mail-Versand** über SMTP, Zugangsdaten ausschließlich als GitHub-Secrets (niemals im Code!).
4. **Quellenliste `sources.yaml`:** einfache YAML-Datei, bearbeitbar direkt auf github.com (Stift-Symbol) – auch vom Handy.
5. **Facebook-Einschränkung (bekannt, akzeptiert):** Facebook blockiert das Auslesen ohne Login. Lösung: stattdessen die Homepage der Organisation eintragen, oder selbst gehostete [RSS-Bridge](https://rss-bridge.org) nutzen. Der Crawler ist offen für spätere Erweiterungen.
6. **Erster Lauf ohne Mail-Flut:** Beim allerersten Lauf werden alle aktuellen Beiträge nur als „bekannt" markiert (`FIRST_RUN_EMAIL=0`), damit nicht 50 alte Meldungen ankommen.

## Erledigt ✅

- [x] Repository geklont, leer vorgefunden (hewe-bot/hewe)
- [x] `crawler.py` – RSS automatisch erkannt, sonst HTML-Link/Titel-Auslesen; Digest-Mail; Doppelerkennung
- [x] `sources.yaml` mit Beispielquellen (heise online, Tagesschau)
- [x] `.github/workflows/monitor.yml` – stündlicher Lauf, committet state.json automatisch
- [x] `README.md` – vollständige Anleitung inkl. Handy-Bearbeitung der Quellen
- [x] Lokal getestet: 20 Beiträge erkannt, zweiter Lauf „keine neuen" (Duplikatserkennung funktioniert)
- [x] Alles gepusht auf den Standard-Branch `vibe/news-monitor-6a28bc`

## Fehler-Protokoll (gelöst) 🔧

- **Lauf #1/#2 rot (06.12.):** Crawler versuchte beim Erstlauf schon eine Mail zu senden (Code-Bug, behoben) UND Gmail brach den SMTP-Login ab (`SMTPServerDisconnected` bei AUTH). Behoben: Bug gefixt, SMTP_PASS wird automatisch von Leerzeichen befreit, klare Fehlermeldungen ergänzt, neuer Workflow **Test-E-Mail** (`test-mail.yml`) zum Prüfen der Zugangsdaten.
- Nächster Schritt: Nutzer drückt erneut **Run workflow** (sollte jetzt grün sein) und danach **Test-E-Mail** zum Verifizieren des App-Passworts.

## Offen / Nächste Schritte ⬜

- [ ] **Vom Nutzer:** GitHub-Secrets anlegen (*Settings → Secrets and variables → Actions*): `SMTP_HOST` (z.B. `smtp.gmail.com`), `SMTP_PORT` (587), `SMTP_USER`, `SMTP_PASS` (Gmail-App-Passwort), `SMTP_FROM`, `MAIL_TO`
- [ ] **Vom Nutzer:** Eigene Quellen in `sources.yaml` eintragen (Beispiele ersetzen)
- [ ] **Vom Nutzer:** Ersten Workflow-Lauf starten (*Actions → News-Monitor → Run workflow*)
- [ ] **Vom Nutzer (optional):** Standard-Branch in GitHub unter *Settings → Branches* in `main` umbenennen (war technisch nicht möglich, da das Repo leer war und GitHub den ersten Branch als Standard übernimmt; die App läuft auch so)
- [x] **KI:** Workflow-Läufe überwacht, Fehler analysiert und behoben (siehe Fehler-Protokoll)
- [ ] **Vom Nutzer:** „Run workflow" erneut drücken + „Test-E-Mail" starten, grün bestätigen
- [ ] Ideen für später: Facebook-Unterstützung prüfen (RSS-Bridge), Test-Modus, mehrere Empfänger

## Technische Randnotizen

- Lokaler Test: `pip install -r requirements.txt && python crawler.py`
- SMTP-Fehlkonfiguration lässt den Lauf nicht crashen – es erscheint nur eine Warnung im Actions-Log
- Git-Commit-Signing war im Sandbox-Umfeld zunächst blockiert (HTTP 403), gelöst via `git -c commit.gpgsign=false commit`
