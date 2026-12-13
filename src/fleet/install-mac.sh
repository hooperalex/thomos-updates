#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
umask 077
command -v gh >/dev/null
gh auth status >/dev/null
root="$HOME/Library/Application Support/ThomOS/Fleet"
label=local.thomos.fleet
plist="$HOME/Library/LaunchAgents/$label.plist"
mkdir -p "$root" "$HOME/Library/LaunchAgents"
cp server.py dashboard.html ../cities.gz "$root/"
python3 - "$root" "$label" "$plist" <<'PY'
import os,plistlib,sys
root,label,plist=sys.argv[1:]
with open(plist,'wb') as f:
    plistlib.dump(dict(Label=label,ProgramArguments=[sys.executable,'-B',root+'/server.py'],WorkingDirectory=root,EnvironmentVariables=dict(PATH='/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin',HOME=os.path.expanduser('~')),KeepAlive=True,RunAtLoad=True,StandardErrorPath=root+'/status.log',StandardOutPath=root+'/status.log',ThrottleInterval=30),f)
PY
launchctl bootout "gui/$(id -u)/$label" 2>/dev/null || true
launchctl bootstrap "gui/$(id -u)" "$plist"
