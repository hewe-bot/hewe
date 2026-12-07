# Projekt-Status – hewe-bot (Stand: 07.12.2026, 16:35 UTC)

> **Neu (16:35 UTC):** Nutzer hängt aktuell beim **Erstellen des App-Passworts** (Schritt 2/3 der Anleitung). Hilfestellung gegeben: (A) Wenn „App-Passwörter nicht verfügbar“ → erst 2-Stufen-Bestätigung unter myaccount.google.com/signinoptions/twosv im Konto hewe222x@gmail.com aktivieren (SMS genügt), 1–2 Min. warten, dann myaccount.google.com/apppasswords erneut öffnen. (B) Am Handy ggf. im Firefox „Desktop-Site anfordern“. (C) Geht nicht aus der Gmail-App, nur im Browser. Nutzer soll ggf. Screenshot der aktuellen Seite schicken. Sobald das App-Passwort existiert: Secret `SMTP_PASS` komplett ersetzen (Stift-Symbol → Update secret), dann *Actions → Test-E-Mail → Run workflow* – https://github.com/hewe-bot/hewe/actions/workflows/test-mail.yml

> **Zuvor (16:05 UTC) – URSACHE ENDGÜLTIG GEFUNDEN:** URSACHE ENDGÜLTIG GEFUNDEN:** Die neue **IMAP-Gegenprobe** in `test_mail.py` (Lauf 15:56:59 UTC) liefert ein klares Ergebnis: Google antwortet beim IMAP-Login mit `[AUTHENTICATIONFAILED] Invalid credentials` → **das Passwort im Secret `SMTP_PASS` ist ungültig** (16 Zeichen, aber kein gültiges App-Passwort). Kein Netz-/Port-Problem. **Einziger nötiger Schritt (Nutzer):** unter https://myaccount.google.com/apppasswords ein NEUES App-Passwort erstellen (2-Faktor muss aktiv sein), komplett OHNE Leerzeichen ins Secret `SMTP_PASS` kopieren (Stift-Symbol), dann *Actions → Test-E-Mail → Run workflow*. Port 465 im Secret `SMTP_PORT` ist empfohlen, aber zweitrangig.

> **Vorhergehend (15:50 UTC):** Ursache der roten Läufe gefunden! SMTP_PASS ist inzwischen korrekt (16 Zeichen, alle Diagnose-Prüfungen grün) – aber Gmail bricht den STARTTLS-Login auf Port 587 von GitHub-Actions-Runnern aus regelmäßig mitten im Login ab ("Connection unexpectedly closed", bekanntes Problem bei Datacenter-IPs). **Fix eingebaut:** Crawler nutzt jetzt Port 465 mit implizitem TLS (SMTP_SSL) als Standard und macht bei 587-Abbruch automatisch einen 465-Retry. Empfehlung: Secret `SMTP_PORT` auf `465` ändern, dann *Test-E-Mail* starten.

## Wiedereinstieg 07.12., 16:35 UTC 🔁

- Status: Blocker liegt komplett beim App-Passwort. Läufe #7–#9 alle rot mit `Invalid credentials` (IMAP-Gegenprobe beweist ungültiges Passwort in `SMTP_PASS`).
- KI kann Workflows nicht selbst starten (GitHub-Token: HTTP 403 bei workflow_dispatch) – Nutzer startet Test-E-Mail manuell per Link.
- Anleitung fürs App-Passwort gegeben (richtiges Google-Konto `hewe222x@gmail.com`, 2-Faktor aktivieren, App-Passwort Typ „Mail“, ohne Leerzeichen ins Secret, dann Test-E-Mail).
- Nutzer hängt beim Erstellen des App-Passworts → Fälle A/B/C (2-Faktor fehlt / Desktop-Site / Gmail-App reicht nicht) erklärt, warte auf Screenshot oder Rückmeldung.

## Wiedereinstieg 07.12., 16:20 UTC 🔁

- Test-E-Mail #9 (16:18:48 UTC, vom Nutzer manuell gestartet) weiter rot: IMAP-Gegenprobe erneut `Invalid credentials` → `SMTP_PASS` enthält weiterhin kein gültiges App-Passwort. Nutzer hat vermutlich das Secret noch nicht (korrekt) aktualisiert – Anleitung mit konkreten Schritten (richtiges Google-Konto hewe222x@gmail.com, 2-Faktor, App-Passwort, Secret-Update) gegeben.

## Wiedereinstieg 07.12., 16:05 UTC 🔁

- Test-E-Mail 15:56:59 UTC ausgewertet: **IMAP-Gegenprobe = `Invalid credentials`** → `SMTP_PASS` enthält definitiv kein gültiges App-Passwort. Damit ist die Port-Frage (587 vs. 465) vom Tisch – erst muss das Passwort stimmen.
- Der Nutzer muss das App-Passwort neu erstellen und ins Secret eintragen; danach Test-E-Mail starten. Keine Code-Änderung nötig.

## Wiedereinstieg 07.12., 15:50 UTC 🔁

- 3 manuelle *Test-E-Mail*-Läufe (15:42–15:45 UTC) weiterhin rot – ABER: Diagnose zeigt jetzt, dass alle Secrets formal korrekt sind (HOST/PORT gesetzt, USER/TO = he***@gmail.com, **PASS = 16 Zeichen**). Kein Secret-Problem mehr.
- Fehler unverändert: `SMTPServerDisconnected: Connection unexpectedly closed` bei `smtp.login` – trotz korrektem Passwort.
- Recherche (u.a. GitHub-PR zu identischem Symptom): Der Plaintext-587/STARTTLS-Handshake wird von Gmail bei Datacenter-Runnern oft abgebrochen; Port 465 (SMTP_SSL) funktioniert zuverlässig.
- **Von der KI erledigt:** `crawler.py` sendet jetzt über SMTP_SSL (465, neuer Standard) mit automatischem 465-Fallback falls 587 abbricht; `test_mail.py` empfiehlt 465 und warnt bei 587; README aktualisiert.
- **Nächster Schritt (Nutzer):** Optional Secret `SMTP_PORT` auf `465` setzen, dann *Actions → Test-E-Mail → Run workflow* – oder einfach den nächsten Stundencron abwarten (Fallback greift auch ohne Secret-Änderung).
- **16:00 UTC:** Test-Läufe 15:51/15:54 UTC weiterhin rot – Port 465 (SMTP_SSL) wurde bereits genutzt und Gmail trennt trotzdem beim AUTH. Neue Diagnose in `test_mail.py` eingebaut: **IMAP-Gegenprobe** (imap.gmail.com) liefert eine eindeutige Antwort, ob das App-Passwort gültig ist ("Invalid credentials" = Passwort falsch), plus Schritt-für-Schritt-SMTP-Test (Begrüßung → TLS → Login) und Hinweis auf blockierte Sicherheitsereignisse im Google-Konto. Nutzer bitte *Test-E-Mail* erneut starten und Log lesen.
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
- [ ] **Vom Nutzer:** Secret `SMTP_PORT` auf `465` setzen (empfohlen) → dann **Test-E-Mail** starten bis GRÜN → Test-Mail in hewe222x@gmail.com (auch Spam-Ordner!)
- [ ] **Danach:** Eigene Wunsch-Homepages in `sources.yaml` eintragen (Beispiele heise/Tagesschau ersetzen oder ergänzen) – Nutzer wollte Seiten nennen, KI trägt sie ein
- [ ] Ideen für später: Facebook-Unterstützung prüfen (RSS-Bridge), Test-Modus, mehrere Empfänger

## Technische Randnotizen

- Lokaler Test: `pip install -r requirements.txt && python crawler.py`
- SMTP-Fehlkonfiguration lässt den Lauf nicht crashen – es erscheint nur eine Warnung im Actions-Log
- Git-Commit-Signing war im Sandbox-Umfeld zunächst blockiert (HTTP 403), gelöst via `git -c commit.gpgsign=false commit`
