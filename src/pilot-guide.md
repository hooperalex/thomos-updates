# Jarvis second-device pilot

Use a dedicated Debian machine or separate test VM. This is an application package for an installed OS. It does not partition disks or copy the first device. It does change how the target boots.

## Choose a target

| Component | Pilot target |
|---|---|
| Operating system | Fresh Debian 13 with systemd, no desktop display manager, Python 3, Bash, ca-certificates and an administrator with sudo. Keep an independent administrator login. |
| Processor | 64-bit ARM or x86-64 with AVX2. Budget four logical cores for the kiosk, local wake detection and indexing. |
| Memory and disk | The reference VM allocates 5 GiB RAM. Aim for 8 GiB, a 20 GiB disk and at least 8 GiB free before setup. Leave room for browser and history growth. |
| Graphics | Linux DRM/KMS display with a connected screen. Aim for 1280×720 or larger. Cage uses Pixman and Chromium uses software rendering. A dedicated GPU is optional. |
| Audio | Working Linux input and output with simultaneous capture and playback. Use an onboard or USB microphone and speakers or headphones. PipeWire supplies 16 kHz mono wake capture and 24 kHz mono speech. |
| Connectivity | Working Ethernet or Wi-Fi with firmware, DNS, correct clock, HTTPS and outbound secure WebSockets. Package sources and models download during setup. |
| Optional equipment | A Linux-visible V4L2 camera enables vision. Keyboard or SSH access is needed for administration. |

The CPU count, RAM and display size are sizing targets based on the reference setup. Physical performance still needs measurement. The bundled openWakeWord wake model is CC BY-NC-SA 4.0. Check suitability before commercial deployment.

## Package and install

On the source computer, run this from the application folder. Choose a new archive name each time. The packager includes installer inputs and packaged artwork only.

```sh
bash pilot-install package ../voice-pilot.tar.gz
```

Copy the archive to the second device. Compare the printed SHA-256 with the result of the first command below. Continue only if they match and the original came from a trusted source. Use SSH or an administrator console on tty2. Installation replaces the tty1 login with the voice kiosk, restarts tty1, enables NetworkManager and installs the local signed-update timer. Keep an independent recovery console or VM snapshot. A wired connection is simplest during setup.

```sh
sha256sum voice-pilot.tar.gz
tar -xzf voice-pilot.tar.gz
cd voice-pilot
bash pilot-install dry-run
sudo bash pilot-install install
```

The dry run checks the bundle, OS, processor, resources and a TLS connection to the OpenAI API. It makes no authenticated call. For an explicitly enrolled pilot, replace the install line with `sudo bash pilot-install install --pilot-id lab-two`. Use a unique lowercase identifier and reuse it on repeat installs. Provision update trust separately. Installation reuses the normal packages, wake, dictation, embedding and kiosk scripts. Run it again from the extracted folder between calls to recover from an interrupted install. An unrelated existing voice account stops installation.

## Verify before arming

Run as the administrator. SSH works well because switching away from the kiosk can suspend its audio devices.

```sh
sudo voice-pilot check
sudo voice-pilot exercise
sudo voice-pilot arm
```

- **Check** inspects the local kiosk and display connector, real default audio routes, mute state and volume. It runs a wake-model inference against silence and checks TLS. Startup runs these same checks automatically. Inspect `sudo journalctl -u voice-pilot-check.service -b` after each boot. The diagnostics do not change volume or capture the microphone.
- **Exercise** plays the real two-note chime. Confirm you heard it, then say “Hey Jarvis” within eight seconds. The local test keeps microphone samples in memory only. It requires voice to be off. No API key is used.
- **Arm** prompts privately for a key each boot and waits for local listening. The key goes into a temporary file owned by the kiosk user. The camera may activate if available. A real wake starts a billed session. Say “Hey Jarvis”, verify the greeting and ask for a simple page. Speak over the answer to test interruption. Say “Hang up” and confirm the main screen returns. Test a cold reboot and reconnect Wi-Fi once before recording acceptance.
- **Stop** by hanging up, then run `sudo voice-pilot mute` to remove the key. Use `sudo systemctl poweroff` before unplugging a portable drive. For network repair use `sudo /opt/voice/wifi-setup` from a local console. A successful TLS check alone does not establish billing, API access or an audible reply.

## Optional preferences

Skip this section for a clean start. On a device with the pilot helper installed, explicitly export only layout scales, spacing, brief mode, alert preferences and quiet hours.

```sh
umask 077
sudo voice-pilot export > pilot-preferences.json
```

On an older installation, run the matching package helper alongside the source files as the voice user with `python3 -B pilot-settings.py export > pilot-preferences.json`. Inspect the JSON locally and transfer just that file. To apply it on the new target between calls, run the following commands. The import replaces the listed preferences and keeps other per-view settings. Reboot to refresh cached layouts.

```sh
sudo voice-pilot import < pilot-preferences.json
sudo systemctl reboot
```

This transfer excludes credentials, recording flags, history, personal records, reminders, browser profiles, Wi-Fi credentials, tickets, device identity and signing keys. The installer never exports settings automatically.
