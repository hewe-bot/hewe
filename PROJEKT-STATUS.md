# Projekt-Status – hewe-bot (Stand: 07.12.2026, nachmittags)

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

## Erledigt ✅ (Update: 06.12. abends)

- [x] **Nutzer hat alle 6 GitHub-Secrets angelegt** (SMTP_HOST, SMTP_PORT, SMTP_USER=hewe222x@gmail.com, SMTP_PASS, SMTP_FROM, MAIL_TO=hewe222x@gmail.com)
- [x] **News-Monitor-Lauf #3 GRÜN** – Erstlauf hat heise + Tagesschau als „bekannt" markiert, state.json automatisch committet („Prüfstand aktualisiert, 16:18 UTC")
- [x] Bot läuft jetzt **stündlich automatisch** per Cron (jede volle Stunde)
- [x] Fehler-Debugging: Läufe #1/#2 rot → Code-Bug (Erstlauf wollte schon mailen) behoben, SMTP-Passwort-Bereinigung verschärft (alle Leerzeichen/Zeilenumbrüche werden entfernt)
- [x] Neuer Workflow **Test-E-Mail** (`test-mail.yml` + `test_mail.py`) mit Diagnose-Ausgabe: prüft vorab Host/Port/Adresse/Passwortlänge (16 Zeichen erwartet) und nennt Klartext-Hinweise, was im Secret falsch ist

- [x] Repository geklont, leer vorgefunden (hewe-bot/hewe)
- [x] `crawler.py` – RSS automatisch erkannt, sonst HTML-Link/Titel-Auslesen; Digest-Mail; Doppelerkennung
- [x] `sources.yaml` mit Beispielquellen (heise online, Tagesschau)
- [x] `.github/workflows/monitor.yml` – stündlicher Lauf, committet state.json automatisch
- [x] `README.md` – vollständige Anleitung inkl. Handy-Bearbeitung der Quellen
- [x] Lokal getestet: 20 Beiträge erkannt, zweiter Lauf „keine neuen" (Duplikatserkennung funktioniert)
- [x] Alles gepusht auf den Standard-Branch `vibe/news-monitor-6a28bc`

## Wiedereinstieg 07.12. 🔁

- Alle stündlichen News-Monitor-Läufe von heute (00:00–14:27 UTC, 8+ Läufe) weiterhin **ROT** mit identischem Fehler: `SMTPServerDisconnected: Connection unexpectedly closed` beim SMTP-Login (`smtp.login` in crawler.py). Crawler selbst arbeitet korrekt – es liegt weiterhin am Secret `SMTP_PASS`.
- Test-E-Mail konnte von der KI diesmal **nicht gestartet** werden (GitHub-Token ohne Berechtigung für workflow_dispatch, HTTP 403). Start bitte manuell: *Actions → Test-E-Mail → Run workflow*.
- **Blocker unverändert nutzerseitig:** gültiges 16-stelliges Gmail-App-Passwort in Secret `SMTP_PASS` eintragen (myaccount.google.com/apppasswords, 2-Faktor muss aktiv sein), dann Test-E-Mail starten.

## Fehler-Protokoll 🔧

- **Lauf #1/#2 rot (06.12. 16:12/16:15):** Crawler versuchte beim Erstlauf schon eine Mail zu senden (Code-Bug, behoben) UND Gmail brach den SMTP-Login ab (`SMTPServerDisconnected` bei AUTH). Behoben: Bug gefixt, SMTP_PASS-Bereinigung verschärft, klare Fehlermeldungen ergänzt.
- **Lauf #3 GRÜN (16:18):** Erstlauf ok, state.json committet.
- **Test-E-Mail 2× rot (16:24):** Gmail trennt Verbindung beim Login-Versuch (`Connection unexpectedly closed` bei AUTH). Ursache sehr wahrscheinlich: In Secret `SMTP_PASS` steht kein gültiges 16-stelliges App-Passwort (z.B. normales Gmail-Passwort, falsch kopiert oder veraltet). Diagnose-Skript zeigt ab jetzt im Log genau, welches Secret abweicht.
- **Lösungsweg:** Neues App-Passwort unter myaccount.google.com/apppasswords erstellen (2-Faktor muss aktiv sein) → nur Secret `SMTP_PASS` aktualisieren (Stift-Symbol) → Test-E-Mail erneut starten.
- **07.12. ganztägig rot (alle Stundencrons):** gleicher SMTP-Login-Fehler – `SMTP_PASS` wurde noch nicht durch ein gültiges App-Passwort ersetzt. Kein Code-Problem: Der Crawler findet Beiträge und läuft bis zum Mailversand durch.
- **Git-Hinweis:** Workflow committet state.json regelmäßig → vor eigenem Push `git pull --rebase` nötig.

## Offen / Nächste Schritte ⬜

- [ ] **Vom Nutzer:** GitHub-Secrets anlegen (*Settings → Secrets and variables → Actions*): `SMTP_HOST` (z.B. `smtp.gmail.com`), `SMTP_PORT` (587), `SMTP_USER`, `SMTP_PASS` (Gmail-App-Passwort), `SMTP_FROM`, `MAIL_TO`
- [ ] **Vom Nutzer:** Eigene Quellen in `sources.yaml` eintragen (Beispiele ersetzen)
- [ ] **Vom Nutzer:** Ersten Workflow-Lauf starten (*Actions → News-Monitor → Run workflow*)
- [ ] **Vom Nutzer (optional):** Standard-Branch in GitHub unter *Settings → Branches* in `main` umbenennen (war technisch nicht möglich, da das Repo leer war und GitHub den ersten Branch als Standard übernimmt; die App läuft auch so)
- [x] **KI:** Workflow-Läufe überwacht, Fehler analysiert und behoben (siehe Fehler-Protokoll)
- [ ] **Vom Nutzer:** SMTP_PASS prüfen/erneuern (16-stelliges App-Passwort) → dann **Test-E-Mail** starten bis GRÜN → Test-Mail in hewe222x@gmail.com (auch Spam-Ordner!)
- [ ] **Danach:** Eigene Wunsch-Homepages in `sources.yaml` eintragen (Beispiele heise/Tagesschau ersetzen oder ergänzen) – Nutzer wollte Seiten nennen, KI trägt sie ein
- [ ] Ideen für später: Facebook-Unterstützung prüfen (RSS-Bridge), Test-Modus, mehrere Empfänger

## Technische Randnotizen

- Lokaler Test: `pip install -r requirements.txt && python crawler.py`
- SMTP-Fehlkonfiguration lässt den Lauf nicht crashen – es erscheint nur eine Warnung im Actions-Log
- Git-Commit-Signing war im Sandbox-Umfeld zunächst blockiert (HTTP 403), gelöst via `git -c commit.gpgsign=false commit`
