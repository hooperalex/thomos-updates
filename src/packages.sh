#!/bin/bash
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get -o Acquire::Retries=3 update
apt-get -o Acquire::Retries=3 install -y --no-install-recommends \
  cage polkitd adwaita-icon-theme chromium chromium-sandbox fonts-quicksand fonts-dejavu-core fonts-liberation fonts-noto-color-emoji \
  libgl1-mesa-dri libseat1 dbus-user-session pipewire-audio pulseaudio-utils \
  python3-cryptography python3-websockets curl ca-certificates network-manager wpasupplicant rfkill wireless-regdb iw \
  alsa-utils libsonic0 espeak-ng ffmpeg openssl nodejs git openssh-client ripgrep bubblewrap pciutils usbutils
arch=$(dpkg --print-architecture)
case "$arch" in
  arm64) platform=arm64 ;;
  amd64) platform=x64 ;;
  *) exit 1 ;;
esac
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cd "$tmp"
curl --retry 3 -fsSL "https://registry.npmjs.org/@openai/codex/-/codex-0.177.3-linux-$platform.tgz" -o codex.tgz
tar xzf codex.tgz
install -m755 package/vendor/*/bin/codex package/vendor/*/bin/codex-code-mode-host /usr/local/bin/
mkdir -p /opt/voice/playwright
curl -fsSL --retry 3 https://registry.npmjs.org/playwright-core/-/playwright-core-1.66.0.tgz | tar xz -C /opt/voice/playwright --strip-components=1
codex --version
apt-get clean
