# hewe-bot – News-Monitor mit E-Mail

Überwacht Homepages und News-Feeds laufend auf neue Beiträge und schickt dir die Neuzugänge als E-Mail. Läuft komplett auf GitHub – dein Handy braucht nur die Mails zu empfangen.

## So funktioniert es

- `crawler.py` prüft alle Quellen aus `sources.yaml` (RSS-Feeds werden automatisch erkannt, sonst werden Webseiten-Links/Titel ausgelesen).
- Neue Beiträge werden per E-Mail verschickt (SMTP).
- Der Prüfstand `state.json` speichert, was schon gemeldet wurde. Er wird bei jedem Lauf automatisch im Repository gespeichert – dein Arbeitsstand bleibt also immer erhalten.
- Der GitHub-Actions-Workflow `.github/workflows/monitor.yml` führt den Check jede Stunde aus.

## Neue Quelle hinzufügen (auch vom Handy)

1. Auf github.com die Datei `sources.yaml` öffnen → Stift-Symbol.
2. Eintrag ergänzen:
   ```yaml
   - name: Meine Seite
     url: https://www.example.com
   ```
3. "Commit changes" klicken. Beim nächsten Lauf wird die Quelle geprüft.

Hinweis zu Facebook: Facebook-Seiten blockieren das automatische Auslesen ohne Login. Trage stattdessen die verlinkte Homepage der Organisation ein – oder RSS-Bridge (https://rss-bridge.org), die Facebook-/Instagram-Seiten in Feeds umwandeln kann, falls du sie selbst hostest.

## Einmalige Einrichtung: E-Mail-Zugang

Unter **Settings → Secrets and variables → Actions → New repository secret** diese Secrets anlegen (Beispiel Gmail):

| Secret | Wert (Beispiel) |
|---|---|
| `SMTP_HOST` | `smtp.gmail.com` |
| `SMTP_PORT` | `465` |
| `SMTP_USER` | `deinname@gmail.com` |
| `SMTP_PASS` | Gmail-**App-Passwort** (nicht das normale Passwort – anlegen unter myaccount.google.com → Sicherheit → App-Passwörter; 2-Faktor muss aktiv sein) |

Empfehlung: `SMTP_PORT = 465`. Der STARTTLS-Login auf Port 587 wird von GitHub-Actions-Runnern (Rechenzentren-IPs) von Gmail regelmäßig mitten im Login abgebrochen – auf 465 funktioniert er zuverlässig. Zur Sicherheit versucht der Crawler bei einem Abbruch auf 587 automatisch noch einmal Port 465.
| `SMTP_FROM` | `deinname@gmail.com` |
| `MAIL_TO` | `deinname@gmail.com` |

Ohne Secrets läuft der Check trotzdem, verschickt aber keine Mails (steht dann im Actions-Log).

## Lokal testen

```bash
pip install -r requirements.txt
python crawler.py
```

## Workflow manuell starten

GitHub → Tab **Actions** → **News-Monitor** → **Run workflow**.

## Dateien

| Datei | Zweck |
|---|---|
| `sources.yaml` | Deine Quellen (hier bearbeitest du!) |
| `crawler.py` | Der Monitor |
| `state.json` | Prüfstand (wird automatisch aktualisiert) |
| `.github/workflows/monitor.yml` | Stündlicher Lauf auf GitHub |
