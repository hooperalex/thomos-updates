# Source file reference

[Search symbols and dependencies](https://hooperalex.github.io/thomos-updates/code.html) · [Architecture](README.md)

This generated index links to the analysed revision. Test links indicate related code. They do not certify coverage.

## Guides and Contributions

Introduces the family project, USB instructions, issue reporting and review process.

### [.github/ISSUE_TEMPLATE/bug.md](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/.github/ISSUE_TEMPLATE/bug.md)

Collects reproduction steps and expected versus observed behavior without private logs.

### [.github/ISSUE_TEMPLATE/idea.md](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/.github/ISSUE_TEMPLATE/idea.md)

Asks contributors to describe a spoken request and the visual response they expect.

### [.github/pull_request_template.md](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/.github/pull_request_template.md)

Prompts maintainers for test coverage, demo rebuilds and a privacy check.

### [CONTRIBUTING.md](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/CONTRIBUTING.md)

Walks a contributor from a sample change through preview regeneration and pull request review.

### [README.md](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/README.md)

Introduces the family use case and the liquid display, then links setup, internals and contributions.

### [USB-START.md](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/USB-START.md)

Guides a first boot from removable media, the optional internal installation and common recovery paths.

### [src/README.md](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/README.md)

Preserves original developer instructions for running the experimental Linux appliance.

## Boot and Installation

Builds live USB media, manages temporary settings and prepares Debian for installed or virtual use.

### [src/live-build/grub.cfg](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/live-build/grub.cfg)

Finds the live volume, configures graphics and loads the Linux kernel and initial RAM filesystem.

### [src/voice.yaml](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/voice.yaml)

Defines the Linux guest used for macOS development and testing.

### [src/Live-upgrade.md](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/Live-upgrade.md)

Release notes through v28, including microphone routing, templates and local MCP setup.

### [src/pilot-guide.md](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/pilot-guide.md)

Records historical instructions for provisioning an extra pilot machine.

### [src/90-voice-vm.conf](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/90-voice-vm.conf)

Tunes the WirePlumber audio path for delayed virtual sound interrupts.

### [src/boot-art.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/boot-art.py)

Generate the original ThomOS boot screen. Only the standard library is needed.

### [src/boot.html](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/boot.html)

Shows the boot animation before the voice surface becomes available.

### [src/install.sh](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/install.sh)

Configures the voice account, copies application files and installs kiosk startup and service integration.

### [src/internal-install.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/internal-install.py)

Install ThomOS from local USB. Only explicitly confirmed whole-disk mode formats.

Related tests — [src/internal-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/internal-test.py), [src/wireless-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/wireless-test.py)

### [src/live-build/build](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/live-build/build)

Constructs the Debian root filesystem used by the removable media build.

### [src/live-build/configure](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/live-build/configure)

Configures the guest root, application package and boot environment for a live image.

### [src/live-build/pack](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/live-build/pack)

Packages the prepared system filesystem and EFI boot files into a disk image.

### [src/live-console](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/live-console)

Provides physical recovery actions for audio, networking, installation and hardware diagnosis.

### [src/live-settings.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/live-settings.py)

Opt-in live USB preferences. Never discover a target by a global label lookup.

### [src/live-settings.service](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/live-settings.service)

Activates selected removable-media preferences on eligible live boots.

### [src/packages.sh](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/packages.sh)

Installs Debian packages for Chromium, the display compositor, sound and system services.

### [src/pilot-check.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/pilot-check.py)

Build a clean pilot bundle or check a dedicated Debian kiosk without cloud audio.

### [src/pilot-install](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/pilot-install)

Provides explicit subcommands to package or check a dedicated Debian pilot installation.

### [src/pilot-settings.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/pilot-settings.py)

Optional JSON transfer of layout, notifications and assistant name and voice.

### [src/thomos-start](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/thomos-start)

Displays live USB startup choices and routes confirmed installation or repair requests to the installer.

### [src/thomos-start.service](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/thomos-start.service)

Shows the live boot menu before the first console login.

### [src/voice](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/voice)

Provides host-side Lima controls for the development guest.

## Device Setup and Recovery

Connects networking, onboarding, key validation, keyboard controls and local device management services.

### [src/49-thomos-power.rules](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/49-thomos-power.rules)

Grants the local voice account specific power-management actions through polkit.

### [src/90-thomos-online](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/90-thomos-online)

Starts maintenance when the network comes up or connectivity changes.

### [src/hotkeys.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/hotkeys.py)

Passive Linux media key listener. Filter keycodes in the kernel, never grab input.

Related tests — [src/swarm-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/swarm-test.py)

### [src/jarvis-setup.path](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/jarvis-setup.path)

Watches the user runtime directory for the local recovery signal.

### [src/jarvis-setup.service](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/jarvis-setup.service)

Changes the active terminal to the physical maintenance console.

### [src/onboarding.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/onboarding.py)

Local first-run flow. No values are echoed to the screen monitor or logs.

Related tests — [src/camera-volume-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/camera-volume-test.py), [src/fleet/test-city.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/fleet/test-city.py), [src/wireless-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/wireless-test.py)

### [src/setup.html](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/setup.html)

Shows the network, API connection and assistant setup steps on first boot.

### [src/test_key.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/test_key.py)

Offline test-key handoff. Never log values or send network requests.

Related tests — [src/wireless-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/wireless-test.py)

### [src/thomos-keys.service](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/thomos-keys.service)

Runs the local hardware key handler and restarts it after failure.

### [src/thomos-wifi.socket](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/thomos-wifi.socket)

Accepts a bounded number of local Wi-Fi requests from the voice account.

### [src/thomos-wifi@.service](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/thomos-wifi@.service)

Starts a sandboxed request handler for one Wi-Fi control connection.

### [src/thomos-wlan.conf](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/thomos-wlan.conf)

Sets the NetworkManager Wi-Fi power saving policy.

### [src/thomos-wlan.service](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/thomos-wlan.service)

Runs local wireless and sound preparation at boot.

### [src/wifi-setup](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/wifi-setup)

Runs the administrator network setup flow on the target Linux device.

### [src/wifi_bridge.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/wifi_bridge.py)

One local Wi-Fi request per systemd socket connection.

Related tests — [src/admin20-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/admin20-test.py), [src/audio-stream-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/audio-stream-test.py), [src/cost23-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/cost23-test.py), [src/fit-speed-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/fit-speed-test.py), [src/fleet/test-city.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/fleet/test-city.py), [src/fleet12-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/fleet12-test.py), [src/jitter-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/jitter-test.py), [src/mic26-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/mic26-test.py), [src/recovery-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/recovery-test.py), [src/review-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/review-test.py), [src/speaker-timeout-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/speaker-timeout-test.py), [src/update-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/update-test.py), [src/worker-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/worker-test.py)

### [src/wifi_drivers.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/wifi_drivers.py)

Fixed local hardware probes and idle Debian maintenance. No device data is uploaded.

Related tests — [src/wireless-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/wireless-test.py)

## Voice and Perception

Runs the kiosk agent, dispatches tools and combines local wake detection, microphone health, dictation and camera observations.

### [src/agent.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/agent.py)

Owns the realtime voice loop, tool dispatch, worker jobs and the local HTTP state consumed by the kiosk.

Related tests — [src/admin20-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/admin20-test.py), [src/audio-stream-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/audio-stream-test.py), [src/auth24-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/auth24-test.py), [src/camera21-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/camera21-test.py), [src/cost23-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/cost23-test.py), [src/director-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/director-test.py), [src/fit-speed-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/fit-speed-test.py), [src/fleet-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/fleet-test.py), [src/heartbeat17-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/heartbeat17-test.py), [src/interruption-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/interruption-test.py), [src/jitter-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/jitter-test.py), [src/join19-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/join19-test.py), [src/power-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/power-test.py), [src/recognition-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/recognition-test.py), [src/silent22-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/silent22-test.py), [src/speaker-timeout-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/speaker-timeout-test.py), [src/update-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/update-test.py), [src/visitor18-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/visitor18-test.py), [src/voice-pace-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/voice-pace-test.py), [src/voice-replay-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/voice-replay-test.py), [src/wake25-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/wake25-test.py), [src/wake27-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/wake27-test.py), [src/worker-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/worker-test.py)

### [src/dictation-install.sh](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/dictation-install.sh)

Installs the Vosk dependency and local spelling model.

### [src/dictation.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/dictation.py)

Offline spelling for a single focused field. No transcript logging.

### [src/face-install.sh](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/face-install.sh)

Sets up OpenCV and its local models for the camera processing path.

### [src/faces.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/faces.py)

Camera-local recognition hints. Never use as authentication or authorization.

Related tests — [src/fit-speed-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/fit-speed-test.py), [src/heartbeat17-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/heartbeat17-test.py), [src/join19-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/join19-test.py), [src/recognition-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/recognition-test.py), [src/scene16-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/scene16-test.py), [src/visitor18-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/visitor18-test.py)

### [src/health.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/health.py)

Local workload and audio recovery. No process arguments from page content.

Related tests — [src/audio-stream-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/audio-stream-test.py), [src/camera-volume-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/camera-volume-test.py), [src/duck-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/duck-test.py), [src/jitter-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/jitter-test.py), [src/mic26-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/mic26-test.py), [src/recovery-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/recovery-test.py), [src/speaker-timeout-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/speaker-timeout-test.py), [src/wake27-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/wake27-test.py)

### [src/kiosk](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/kiosk)

Serves the local project site and starts the voice agent in the kiosk session.

### [src/wake-install.sh](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/wake-install.sh)

Installs the Python environment and recognition dependencies for local activation.

### [src/wake.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/wake.py)

Offline named wake, with the original wake model as a fallback.

Related tests — [src/heartbeat17-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/heartbeat17-test.py), [src/voice-pace-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/voice-pace-test.py), [src/voice-replay-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/voice-replay-test.py)

## Liquid Display and Media

Turns speech cues into liquid shapes, illustrated scenes, charts and slides on the home surface.

### [src/artwork.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/artwork.py)

Generate original PNGs and reopen them independently of the stock image cache.

### [src/brands.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/brands.py)

Local brand paths and Chromium's already cached, decoded favicons.

### [src/build-brands.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/build-brands.py)

Pass the extracted simple-icons 16.40.0 package as the first argument.

### [src/chart.html](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/chart.html)

Renders chart data in the browser and maintains layout as the screen changes.

### [src/charts.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/charts.py)

Independent in-memory charts for the current conversation. The browser receives only data.

Related tests — [src/ticket-regression.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/ticket-regression.py)

### [src/companion.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/companion.py)

Local voice cues, topic illustrations and explicitly saved personal context.

Related tests — [src/director-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/director-test.py), [src/fit-speed-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/fit-speed-test.py)

### [src/home.html](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/home.html)

Draws the animated surface and fits forms to the viewport using the current visual model.

Related tests — [src/brand-test.cjs](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/brand-test.cjs)

### [src/layout_memory.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/layout_memory.py)

Per-view reading preferences. Only explicit corrections change the layout.

### [src/media.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/media.py)

Offline illustrations and scene backgrounds. Only packaged assets are accessible.

Related tests — [src/ticket-regression.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/ticket-regression.py)

### [src/online_icons.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/online_icons.py)

Opt-in Iconify lookups. Persist only selected, reconstructed vector artwork.

### [src/shape_dictionary.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/shape_dictionary.py)

Learned word and phrase artwork, backed by local assets and validated polygons.

### [src/slides.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/slides.py)

Spoken and explicit controls share one deck. Only an explicit cue changes slides.

Related tests — [src/director-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/director-test.py), [src/fit-speed-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/fit-speed-test.py), [src/review-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/review-test.py)

### [src/stock.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/stock.py)

Subject search and voice selection for local art and public-domain stock images.

### [src/word_shapes.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/word_shapes.py)

Build a speech vocabulary once from packaged outline artwork. No runtime lookups.

## Templates and MCP

Binds reusable parts to data for saved records, temporary forms, MCP clients and interactive previews.

### [templates/reading.json](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/templates/reading.json)

Defines the parts of a reusable family reading card using typed, named fields.

### [demo/build.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/demo/build.py)

Embeds the current home renderer into standalone examples and GitHub Pages output.

### [demo/create.html](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/demo/create.html)

Builds a template from named parts with a live preview and exports its JSON definition.

### [demo/start.html](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/demo/start.html)

Presents interactive examples with simulated input and step-by-step setup guidance.

Related tests — [tests/check_docs.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/tests/check_docs.py)

### [demo/template.html](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/demo/template.html)

Uses a sandboxed frame and sample data to preview the production home renderer without device access.

### [src/forms.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/forms.py)

Paginates display data and tracks local checklists, unsent email drafts, Markdown and mind maps.

Related tests — [src/draft-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/draft-test.py), [src/fleet12-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/fleet12-test.py), [src/ticket-regression.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/ticket-regression.py)

### [src/orb_mcp.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/orb_mcp.py)

Compatibility launcher for MCP clients configured to run orb_mcp.py. Delegates to the native widgets module.

Related tests — [tests/test_templates.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/tests/test_templates.py)

### [src/records.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/records.py)

Local app records. Email excerpts and events are user-saved copies only.

### [src/template_setup.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/template_setup.py)

Checks JSON templates, installs them under the user profile and produces local MCP client setup.

Related tests — [tests/test_templates.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/tests/test_templates.py)

### [src/widgets.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/widgets.py)

Validates templates, composes cards and navigates saved records. The --mcp entry point exposes the same renderer to stdio clients.

Related tests — [src/worker-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/worker-test.py), [tests/test_templates.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/tests/test_templates.py)

## Browser and App Workspace

Controls Chromium pages, viewport fitting, window overlays and the local app preview workspace.

### [src/focus.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/focus.py)

Keep Playwright from making hidden Chromium pages report themselves visible.

### [src/indicator.js](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/indicator.js)

Adapts the home renderer to a compact assistant overlay on browser pages.

Related tests — [src/brand-test.cjs](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/brand-test.cjs), [src/fit-browser-test.cjs](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/fit-browser-test.cjs)

### [src/lab.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/lab.py)

Rehearse a local site in a disposable, networkless Chromium instance.

Related tests — [src/director-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/director-test.py), [src/fleet12-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/fleet12-test.py)

### [src/panel_browser.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/panel_browser.py)

Label-based interaction with a single existing Chromium workspace target.

### [src/screen](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/screen)

Drives Chromium through Playwright and reports page state and actions over the browser command channel.

Related tests — [src/fit-browser-test.cjs](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/fit-browser-test.cjs)

### [src/windows.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/windows.py)

Hands-free workspace. Web views are backed by real background browser targets.

Related tests — [src/director-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/director-test.py), [src/fit-speed-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/fit-speed-test.py)

## Memory and Personal Data

Stores call history, queues follow-up work and events, and manages local credentials.

### [src/Vault.md](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/Vault.md)

Documents local credential storage and its boundary with agent tools.

### [src/embedding-install.sh](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/embedding-install.sh)

Fetches a pinned MiniLM encoder for CPU-based local text retrieval.

### [src/events.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/events.py)

Local notification inbox, wall-clock reminders, readiness checks and release receipts.

Related tests — [src/ticket-regression.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/ticket-regression.py)

### [src/journal.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/journal.py)

Local call and task receipts, durable transcripts and offline neural search.

Related tests — [src/camera21-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/camera21-test.py), [src/history15-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/history15-test.py), [src/review-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/review-test.py), [src/scene16-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/scene16-test.py)

### [src/vault.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/vault.py)

Local, single-account-per-origin vault. No credentials in agent messages.

Related tests — [src/vault-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/vault-test.py)

## Updates and Feedback

Connects post-call review, feedback reports, fleet monitoring and signed app distribution.

### [src/Events-and-updates.md](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/Events-and-updates.md)

Explains local event handling and signed release operations.

### [src/Swarm.md](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/Swarm.md)

Describes pilot-only feedback, proposed repairs and signed distribution across earlier releases.

### [src/board-cards.md](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/board-cards.md)

Describes the device feedback workflow and local review behavior.

### [src/fleet-guide.md](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/fleet-guide.md)

Explains staged release channels and the operator workflow for registered devices.

### [src/board.html](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/board.html)

Renders the local feedback board for reviewing reports.

### [src/board.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/board.py)

Loopback feedback board. Only an explicitly reviewed snapshot enters the outbox.

### [src/fleet-admin.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/fleet-admin.py)

Offline operator commands. Outputs are unsigned until reviewed and countersigned.

Related tests — [src/fleet-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/fleet-test.py)

### [src/fleet-review.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/fleet-review.py)

Operator-only. Read private categorical evidence. Never check out remote files.

### [src/fleet/dashboard.html](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/fleet/dashboard.html)

Presents device versions, activity and usage summaries to the operator.

### [src/fleet/install-mac.sh](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/fleet/install-mac.sh)

Installs the local dashboard under the operator account and creates its macOS launch agent.

### [src/fleet/server.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/fleet/server.py)

Read-only loopback dashboard. Only a change of receipt proves liveness.

Related tests — [src/cost23-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/cost23-test.py), [src/fleet/test-city.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/fleet/test-city.py), [src/fleet/test-monitor.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/fleet/test-monitor.py), [src/mic26-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/mic26-test.py)

### [src/reflection.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/reflection.py)

Bounded post-call learning. Private reviews and fixed-category maintenance reports.

Related tests — [src/review-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/review-test.py), [src/swarm-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/swarm-test.py)

### [src/release.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/release.py)

Offline signed VoiceLab app updates. This installer never runs payload scripts as root.

Related tests — [src/fleet-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/fleet-test.py), [src/swarm-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/swarm-test.py), [src/update-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/update-test.py)

### [src/thomos-hosts](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/thomos-hosts)

Pins the SSH host identity for GitHub transport used by the private reporting path.

### [src/thomos-release-url](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/thomos-release-url)

Selects the public feed for signed app file downloads.

### [src/thomos-updates.service](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/thomos-updates.service)

Runs the Debian and firmware maintenance check with reduced CPU and I/O priority.

### [src/thomos-updates.timer](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/thomos-updates.timer)

Schedules an early boot check and retries idle maintenance periodically.

## Regression Checks

Exercises voice, visual controls, history, hardware recovery and updates through fixtures and isolated guest tests.

### [src/admin20-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/admin20-test.py)

Simulates shared camera capture, retakes, explicit photo saving, resource pressure and administrative repair routing.

### [src/audio-stream-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/audio-stream-test.py)

Replays speech and a recoverable session error into an isolated PulseAudio sink and measures delivery against playback.

### [src/auth24-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/auth24-test.py)

Exercises Codex device pairing, local request checks, logout, key isolation, model fallback and update polling intervals.

### [src/brand-test.cjs](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/brand-test.cjs)

Checks the name and version position on Home and browser overlays at three viewport sizes in Chromium.

### [src/camera-volume-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/camera-volume-test.py)

Checks camera preview readiness with generated video and volume controls with simulated PipeWire.

### [src/camera21-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/camera21-test.py)

Verifies repeated local camera observations avoid external requests and that only eligible calls enter review.

### [src/cost23-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/cost23-test.py)

Tests cost routing, review escalation, wake recovery, deduplication and private usage reporting.

### [src/director-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/director-test.py)

Exercises playback cues, story scenes, camera timing, slide control, browser zoom and task feedback.

### [src/draft-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/draft-test.py)

Replays spoken email edits, rejects stale patches and confirms the local draft cannot send mail.

### [src/duck-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/duck-test.py)

Checks that browser playback dips and recovers around speech without overriding later manual volume changes.

### [src/fit-browser-test.cjs](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/fit-browser-test.cjs)

Exercises native page fitting, zoom reset, pointer reactions and window drawing in an isolated Chromium session.

### [src/fit-speed-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/fit-speed-test.py)

Checks latency and zoom handling for hands-free commands and on-demand diagnostic reports.

### [src/fleet-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/fleet-test.py)

Simulates staged fleet releases, failure handling and recovery without enrolling real devices.

### [src/fleet/test-city.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/fleet/test-city.py)

Tests saved city changes, accented names, invalid input and removal across onboarding and fleet reporting.

### [src/fleet/test-monitor.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/fleet/test-monitor.py)

Exercises heartbeat freshness, clock skew, offline transitions, malformed payloads and recovery.

### [src/fleet12-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/fleet12-test.py)

Tests anonymous reporting, mind map bounds and preservation of existing app themes.

### [src/heartbeat17-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/heartbeat17-test.py)

Tests idle work scheduling, facial cues and wake gating across pauses and new utterances.

### [src/history15-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/history15-test.py)

Checks lossless call audio, restart persistence, transcript retrieval, contextual search and work queue recovery.

### [src/internal-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/internal-test.py)

Checks installation prerequisites, overwrite protection and dry runs with simulated disks.

### [src/interruption-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/interruption-test.py)

Replays short and sustained interruptions and checks audio discard accounting and visual cue cancellation.

### [src/jitter-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/jitter-test.py)

Measures playback continuity and underruns under uneven delivery using an isolated audio sink.

### [src/join19-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/join19-test.py)

Checks that losing a familiar face label does not trigger a new participant event.

### [src/mic26-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/mic26-test.py)

Checks microphone selection, clipping, mute and signal reporting through the fleet dashboard.

### [src/power-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/power-test.py)

Exercises power command handling in the asynchronous agent.

### [src/recognition-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/recognition-test.py)

Uses synthetic face descriptors to test group matching, ambiguity and call context.

### [src/recovery-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/recovery-test.py)

Checks stalled playback, capture recovery and power routing without hardware access.

### [src/review-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/review-test.py)

Verifies post-call lessons, private feedback aggregation and temporary visual suggestions.

### [src/scene16-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/scene16-test.py)

Tests object stability, optional detector inference and idle follow-up handoff.

### [src/silent22-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/silent22-test.py)

Verifies silent observation ticks, bounded camera logs and explicit wake events without unsolicited camera prompts.

### [src/speaker-timeout-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/speaker-timeout-test.py)

Simulates playback in a disposable guest with an optional frozen player to exercise timeout handling.

### [src/swarm-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/swarm-test.py)

Checks repeated-fault proposals, source constraints, private transport and keyboard controls.

### [src/ticket-regression.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/ticket-regression.py)

Combines event delivery, draft editing and independent chart regression checks.

### [src/update-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/update-test.py)

Verifies voice update routing, signature checks, stale feeds, offline retries and update contention.

### [src/vault-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/vault-test.py)

Tests sealed credentials, scope restrictions and the asynchronous credential workflow.

### [src/visitor18-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/visitor18-test.py)

Simulates visitor recognition, cooldowns, temporary occlusion, enrollment and group transitions.

### [src/voice-pace-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/voice-pace-test.py)

Checks voice instructions and display routing in the installed voice environment.

### [src/voice-replay-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/voice-replay-test.py)

Replays a spoken assistant switch and checks saved name and voice without starting a worker.

### [src/wake25-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/wake25-test.py)

Exercises the home tap endpoint, origin checks, mute state and duplicate wake suppression.

### [src/wake27-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/wake27-test.py)

Tests shared input capture, independent meters and resampling continuity, passband and alias rejection.

### [src/wireless-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/wireless-test.py)

Checks offline wireless detection, onboarding, credential transfer and busy-state handling.

### [src/worker-test.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/src/worker-test.py)

Checks Codex availability messages, worker routing, private reporting and template lookup.

### [tests/check_docs.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/tests/check_docs.py)

Checks graph links, symbol ranges and guide download targets.

### [tests/test_templates.py](https://github.com/hooperalex/thomos-updates/blob/f02313717ca60c16553fdba428f349b6c3e51506/tests/test_templates.py)

Tests native cards, local template installation, validation, and both MCP entry points.
