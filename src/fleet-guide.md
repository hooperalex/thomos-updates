# Signed updates across VoiceLab devices

This guide covers the offline enrolled rollout. Enrollment disables the standalone public feed described in Swarm.md. The administrator transfers reviewed files over an existing trusted channel. The app timer checks a root-owned local inbox roughly every two minutes while the guest is awake. Interactive use defers installation.

## Enroll after cloning

Install the current `release.py` as root-owned `/usr/local/sbin/voice-release` and enable its existing timer with `voice-release install-timer`. Install only the trusted administrator's public PEM at `/etc/voice-release.pem`. Choose a unique short lowercase ID. On each machine, run just its own enrollment command as root.

```sh
voice-release enroll canary pilot
voice-release enroll blue stable
voice-release enroll green stable
```

Never clone an enrolled device. Each enrollment makes its own receipt-signing key under `/var/lib/voice-release`. Keep `device.key` on that device. Copy only `device.pub` to the operator's `keys/ID.pub` and verify fingerprints in person or via an independently authenticated channel. A machine without enrollment retains the standalone updater. Staged packages cannot run there. An enrolled machine rejects standalone bundles.

## Test the pilot first

Run the following on the admin machine in a fresh staging directory with the reviewed files available in `outputs`. Keep the signing key off the devices. Version 42 and the device IDs are examples.

```sh
python3 outputs/release.py pack 42 outputs candidate.json
python3 outputs/fleet-admin.py pilot candidate.json canary pilot.json
openssl dgst -sha256 -sign "$SIGNING_KEY" -out pilot.sig pilot.json
```

Transfer the pilot pair only to canary. Follow the atomic inbox replacement procedure in [Events and updates](Events-and-updates.md) using the final names `release.json` and `release.sig`. The first check announces readiness. Once idle, the pilot installs the app, checks the voice service, visuals, browser and board, then restores the previous files and repeats health checks. A later idle pass installs the same reviewed app and verifies it again. Failed checks trigger rollback. An unhealthy restoration requires operator intervention. Do not proceed after a failed check.

Check actual voice playback, microphone, Wi-Fi, saved tasks and project files on the pilot before widening the rollout. The automatic checks cannot verify speaker quality or personal content. The installer replaces only allowlisted app files and keeps a backup of those files. It does not migrate or back up personal data, install dependencies or replace the updater. Make a separate user-data backup before testing a release that might change storage formats.

## Verify reports and widen in batches

Collect `/var/lib/voice-release/receipt.json` into `receipts/ID.json` for each device. The inventory verifies signatures and lists each device's last reported version, state and Unix timestamp. A signed receipt is a snapshot. Check its age and collect a fresh copy after each stage. Card 26 also receives local status reports through the existing event worker. No external notifications are sent.

```sh
python3 outputs/fleet-admin.py inventory keys receipts
python3 outputs/fleet-admin.py promote pilot.json canary keys/canary.pub receipts/canary.json blue.json blue
openssl dgst -sha256 -sign "$SIGNING_KEY" -out blue.sig blue.json
```

Promotion requires a signed installed receipt for that pilot with successful recovery and the identical version and file digest. The admin signature binds the pilot's key, proof and selected target IDs. Each stable machine independently verifies the proof. Deliver the pair to blue only. Check its new receipt and user experience before repeating promotion with another output filename and the next IDs. Issue a higher version for any correction. Never lower the local version counter.

Run `python3 -B outputs/fleet-test.py` for isolated tests with generated temporary keys, simulated health results and disposable application directories. These tests do not verify a physical pilot.
