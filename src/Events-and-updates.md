# Local notifications and signed updates

## Trying notifications

Ask “What can you access?”, “Remind me in ten minutes to check the garden”, “What reminders are coming up?” or “What happened while I was away?”. The local_events tool supports recent notices, upcoming reminders, cancellation by ID and notification preferences.

Reply, update, task and reminder notices are normally visual. System errors are urgent by default. Ask for quiet hours such as 21:30 to 07:00, or set a category to quiet, normal or urgent. Quiet notices stay in the local inbox. Only urgent notices bypass quiet hours. Say “Wake me when a new email arrives”, “Just display email alerts”, “Wake me for reminders” or “Keep task alerts quiet”. Wake mode announces a category during a pause in an active session. If listening for a wake phrase it can start a paid call outside quiet hours. Only email defaults to wake. Normal and urgent alerts supply silent context in a call. Muting the assistant disables automatic calls. The inbox still works. Automatic event wakes are spaced at least 90 seconds apart while running. Old notices remain visual only. The kiosk needs to be running. The timer does not power on a suspended laptop. Missed reminders surface after the app restarts.

Reminders use Australia/Sydney by default. To change the clock, set VOICE_TIMEZONE to an IANA time zone for the agent process. Guest files under ~/.jarvis-events hold notification text, preferences and deduplication identifiers. Keep secrets out of reminders. Asking for recent notices can send their contents to the assistant. The tool checks local permissions, executable presence, local listeners, PipeWire defaults and camera device access. An available device does not guarantee a successful capture.

## Connecting event sources

Run a local adapter in the Linux guest as the kiosk user. It can submit a single JSON object per invocation on standard input. Give every event a unique, stable string ID for deduplication. Accepted categories are email, custom, reminder, task, reply, update and error. Title and detail are optional. For example, an email sync completion hook can run the following with a stable message ID supplied by its provider.

```sh
printf '%s\n' '{"kind":"email","id":"mailbox-A-123"}' | python3 /opt/voice/events.py
```

This example can start a real call when armed. Run the command once per new message. The result is queued or duplicate. The same inbox feeds the visual notice, active voice session and passive wake detector. No external server port is required. Speak “Wake me for custom events” to connect other sources to the same wake path.

A local Maildir is supported directly. Sync to ~/Maildir/new or set VOICE_MAILDIR to the guest Maildir parent directory containing new. The watcher checks filenames every five seconds while running, ignores existing mail at startup, and groups arrivals per scan. It never opens messages. A message moved away between checks may be missed, so use the hook for reliable delivery. No cloud email account is connected by default. Only a controlled category and event number enter automatic voice prompts. Avoid secrets in event titles and details as they are displayed or retained in the local journal and available by request.

## Automatic maintenance

The root-owned voice-release.timer checks its local inbox and fetches signed ThomOS updates on configured, installed standalone systems. See [pilot setup](Swarm.md) for the channel, boot menu and private proposals. Firmware and Debian packages have a separate timer.

An administrator controls trust. Keep the private signing key off the guest. Install only the public PEM file, root-owned and not writable by other users. Verify the key fingerprint out of band. Keep package versions positive and strictly increasing, including across rollback attempts.

On the signing machine with the reviewed application files in outputs, choose an unused version and a new empty staging directory. For example, with version 42 and an existing private key referenced by SIGNING_KEY, run

```sh
python3 outputs/release.py pack 42 outputs release.json
openssl dgst -sha256 -sign "$SIGNING_KEY" -out release.sig release.json
```

Use an authenticated administrator transfer to place the pair in the root-only inbox. Stage both files before renaming into place. Replace the previous signature first while the old JSON is absent, then move the matching JSON into place. The first timer pass validates the signature and announces availability. A later pass requires an idle status, a fresh agent heartbeat and one minute without recent activity. Release eligibility is checked again after backup.

Only allowlisted application files can be replaced. The updater, its trust configuration, operating system, browser profile and project directory are outside that list. Signed app code still runs with the normal voice user's permissions, so review payloads before signing. Updates may restart the kiosk and close open pages on a standard tty deployment. A rollback restores the previous application files and does not restore or migrate user data. A pending transaction is recovered on the next timer invocation after interruption.

The health check looks for a new agent heartbeat and four consecutive successful checks of local voice state, visuals, Chromium and the board. If it fails, the previous files are restored and checked. The latest result is mirrored to /run/voice-release.json. Card 26 receives the update report and can hold an approval-gated admin draft. Sending still requires an approved destination and explicit approval. Inspect the timer via `systemctl status voice-release.timer` and its log via `journalctl -u voice-release.service`.

## Validation limits

The automated fixtures use temporary homes, generated test-only keys and sample packages. They exercise reminder timing, quiet hours, urgent priority, duplicate suppression, malformed or incorrectly signed releases, idle deferral, simulated restart and rollback. No real administrator address, production credentials or release signer is bundled. Test a signed maintenance cycle and recovery on a disposable VM before rolling out to a dedicated laptop.
