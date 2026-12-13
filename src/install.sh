#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
python3 focus.py
if ! id voice >/dev/null 2>&1; then
  useradd -m -g users -s /bin/bash voice
  touch /home/voice/.hushlogin
elif ! test -f /opt/voice/.installed; then
  echo "The voice account already exists. Use a fresh guest." >&2
  exit 1
fi
mkdir -p /opt/voice
install -Dm644 90-voice-vm.conf /etc/wireplumber/wireplumber.conf.d/90-voice-vm.conf
touch /opt/voice/.installed
install -m755 screen /usr/local/bin/voice-screen
install -m644 thomos-wifi.socket thomos-wifi@.service /etc/systemd/system/
install -d /etc/polkit-1/rules.d
install -m644 49-thomos-power.rules /etc/polkit-1/rules.d/
install -d /etc/NetworkManager/dispatcher.d /etc/NetworkManager/conf.d
install -m755 90-thomos-online /etc/NetworkManager/dispatcher.d/
install -m644 thomos-wlan.conf /etc/NetworkManager/conf.d/
install -m644 thomos-wlan.service thomos-updates.service thomos-updates.timer /etc/systemd/system/
systemctl enable thomos-wifi.socket thomos-wlan.service thomos-updates.timer
install -m755 agent.py kiosk wifi-setup /opt/voice/
install -m644 thomos-start hotkeys.py /opt/voice/
install -m644 thomos-start.service thomos-keys.service /etc/systemd/system/
systemctl enable thomos-start.service thomos-keys.service
install -m644 reflection.py home.html wifi_drivers.py health.py wake.py companion.py dictation.py indicator.js board.py board.html board-cards.md events.py lab.py faces.py onboarding.py setup.html boot.html cities.gz boot.png wifi_bridge.py brands.py brands.gz artwork.py vault.py test_key.py stock.py slides.py windows.py panel_browser.py online_icons.py records.py widgets.py orb_mcp.py template_setup.py word_shapes.py shape_dictionary.py layout_memory.py forms.py media.py charts.py chart.html journal.py /opt/voice/
install -d -m755 /opt/voice/assets /opt/voice/backdrops
install -m644 assets/* /opt/voice/assets/
install -m644 backdrops/* /opt/voice/backdrops/
install -Dm644 assets/NotoColorEmoji.ttf /usr/local/share/fonts/jarvis/NotoColorEmoji.ttf
fc-cache /usr/local/share/fonts/jarvis
install -m644 voice-release.pem thomos-release-url thomos-hosts /etc/
install -m755 release.py /usr/local/sbin/voice-release
/usr/local/sbin/voice-release install-timer
install -d -o voice -g users /home/voice/project /home/voice/project/site
install -d -m755 /etc/systemd/system/getty@tty1.service.d
cat >/etc/systemd/system/getty@tty1.service.d/voice.conf <<'UNIT'
[Service]
ExecStart=
ExecStart=-/sbin/agetty --autologin voice --noclear %I $TERM
RestartSec=3
UNIT
cat >/home/voice/.bash_profile <<'PROFILE'
if [ "$(tty)" = /dev/tty1 ]; then
  exec /opt/voice/kiosk
fi
PROFILE
# Compressed memory gives Chromium room during bursts without paging to USB.
if systemd-detect-virt --vm --quiet && ! test -e /etc/systemd/system/voice-zram.service; then
cat >/etc/systemd/system/voice-zram.service <<'UNIT'
[Unit]
Description=Jarvis VM compressed memory
ConditionVirtualization=vm
After=systemd-modules-load.service
Before=getty@tty1.service
[Service]
Type=oneshot
RemainAfterExit=yes
ExecStart=/bin/bash -ec 'modprobe zram; if [ "$(cat /sys/block/zram0/disksize)" = 0 ]; then echo 2048M >/sys/block/zram0/disksize; mkswap /dev/zram0; swapon -p 100 /dev/zram0; fi'
[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable --now voice-zram.service
fi
systemctl enable --now NetworkManager
systemctl daemon-reload
systemctl enable getty@tty1.service
systemctl restart getty@tty1.service
