# aiMotive Career Notifier

Checks `https://aimotive.com/career` and alerts you on macOS when new jobs appear.

## 1) Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 2) Run manually

```bash
python scraper.py
```

Behavior:
- First run stores current openings and does **not** notify.
- Later runs compare with saved state and send a macOS notification if new jobs are found.

## 3) Run automatically (macOS `launchd`)

Create `~/Library/LaunchAgents/com.user.aimotive-career-notifier.plist` with your paths:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>com.user.aimotive-career-notifier</string>

  <key>ProgramArguments</key>
  <array>
    <string>/Users/YOUR_USER/work/Carreer-side-notifier/.venv/bin/python</string>
    <string>/Users/YOUR_USER/work/Carreer-side-notifier/scraper.py</string>
  </array>

  <key>WorkingDirectory</key>
  <string>/Users/YOUR_USER/work/Carreer-side-notifier</string>

  <key>StartInterval</key>
  <integer>1800</integer>

  <key>StandardOutPath</key>
  <string>/tmp/aimotive-career-notifier.out</string>

  <key>StandardErrorPath</key>
  <string>/tmp/aimotive-career-notifier.err</string>

  <key>RunAtLoad</key>
  <true/>
</dict>
</plist>
```

Load it:

```bash
launchctl load ~/Library/LaunchAgents/com.user.aimotive-career-notifier.plist
```

Reload after edits:

```bash
launchctl unload ~/Library/LaunchAgents/com.user.aimotive-career-notifier.plist
launchctl load ~/Library/LaunchAgents/com.user.aimotive-career-notifier.plist
```
