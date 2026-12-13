# ThomOS pilot 001

On the first USB screen press **K** to repair one existing installation. Press **I** for install options. Then **W** erases the selected drive after confirmation, or **I** uses an empty ext4 partition with an EFI partition. Enter runs the USB session. After a successful install or repair press P, wait for shutdown and remove the USB.

F6 lowers volume, F7 raises it and F8 opens Recovery. On the X131e hold Fn while pressing the key with the speaker symbol. In app release 2 the speaker icon on the home or setup screen also opens the volume controls. The page listens for F10 to mute, F11 to lower volume and F12 to raise it when Chromium passes the event through. The first launch raises a nonzero speaker level below 72% to 72% and keeps existing mute settings. From Recovery use H to see the most recent voice failure in this session, A to restart audio, and 6 to return. A failure label is a symptom, not a diagnosis.

## Updates

On installed, standalone systems the timer checks for idle time every two minutes. It requests the latest signature from https://github.com/hooperalex/thomos-updates/releases/latest/download every 30 minutes after successful checks. A new signed release waits for a later idle check. The kiosk restart may close open pages. Failure restores the previous app files. Review /run/voice-release.json and journalctl -u voice-release.service. Deleting /etc/thomos-release-url disables remote fetch. Enrolled machines use the separate [pilot and stable procedure](fleet-guide.md). Debian remains responsible for system package updates.

The public feed ships reviewed application files. Publish only a dedicated, inspected staging directory with the approved files, using release.py pack and the offline signing steps in Events-and-updates.md. Use gh release create with only release.json and release.sig as assets. The private signing key is on the operator Mac in ~/.config/thomos/signing.pem. Protect it and keep a separate secure backup. No signing or general GitHub account key belongs on a client.

## Learning

After two affected calls in one login, a matching source expression and parseable candidate enable temporary tuning for camera pressure and browser timeouts. Speaker stalls generate a review suggestion only. These rules are deterministic. No transcript is read. Queued flags in the runtime directory expire on logout. When idle, the pilot submits one expression diff per change to a review branch in https://github.com/hooperalex/thomos-proposals-001. Proposals are suggestions, not executable patches. Review and reproduce the fault, apply the expression to a clean source copy, test, then approve a signed release. A test_camera_pressure branch is synthetic.

The private pilot USB carries a readable test API key and a write credential scoped to this single private inbox. Keep it private. Never clone it for other devices. To disable proposals remove /etc/thomos-pilot-key and revoke the pilot deploy key on GitHub. Provision distinct restricted inboxes and keys before widening the pilot. UI, voice and reflection updates can use signed app releases. Boot, updater and service changes still require separate system maintenance.

## Voice support in version 3

The pilot uses GPT-Live-1.1 over WebSocket with 24 kHz PCM and delegates visual work to GPT-6.3 Astra. Visual questions start camera warm-up during transcription. The active request window lasts 15 seconds and can be extended by follow-ups. Under resource pressure camera processing can pause. Frame selection rejects stale images. The model never receives continuous video.

On this installed pilot only, the existing private deploy key can send audio support metrics through the local system bridge. A failed call, confirmed interruption, unexpected session closure or short reply followed by idle timeout can trigger a report. The last case can include a normally short greeting. Only one delivery runs at a time with two retries. Review support branches in the private proposal inbox. The version-zero report is a synthetic transport test. The report includes release, fixed fault and task labels, code line, protocol status, counts, durations and hardware state flags. It excludes arbitrary text, credentials, camera frames and recordings. Reports remain in the private repository until deleted. Revoking the pilot deploy key also stops future support uploads.

Run audio-stream-test.py on Debian with a dedicated PulseAudio auto_null sink and the packaged audio libraries. The test uses generated PCM, simulated voice detection, a recoverable API error and a closing transport. It cannot establish acoustic echo performance on physical speakers.

## In-call playback recovery in version 4

Open the speaker control on the home screen to check for v4. If the PulseAudio-compatible player exits, stops accepting writes or stops reporting playback, the active call switches to pw-cat on a physical PipeWire sink. A short in-memory window supplies pending speech. Played positions on the direct path use paced writes and are estimates. A little speech may repeat after a failure. After one second of direct playback subsequent calls in the same agent process prefer that route. A direct output error resets that preference.

Use FAIL_AUDIO=1 with speaker-timeout-test.py on the disposable, offline x86 audio VM only. It freezes its own test player during generated audio and then tests another call. No cloud connection is required.

## Version 5 playback

Click the speaker icon to check for v5. Both playback paths keep the original PCM speed and pauses. Startup and rebuffering waits are bounded at 75 ms or 185 ms depending on packet gaps, and finish early if enough samples arrive. A linear 0.92 gain leaves peak headroom. During significant network stalls playback can lag instead of accelerating to catch up.

Run jitter-test.py with a dedicated PulseAudio auto_null sink. The nine-second synthetic replay delays five packets by 168 ms each. Keep the same sink warmed with silent audio during comparisons. PulseAudio can report an underrun at the end of the sample. Counts depend on scheduling and do not directly measure sound quality.

## Version 6

Click the speaker icon to check for v6. Websites open at normal scale. Previously saved window placement still applies. Requested zoom lasts while that panel is open. Narrated close-ups return wide after 3.6 seconds.

Try “Why is the sky blue?” or “How do bees make honey?” on the home screen. Local scenes follow playback. More complex explanations can use a narrated deck. An unconfirmed frame still blocks the next transition.

During development, the voice session receives short progress events for edits, tests and the visible local preview. First paint alone cannot verify an interaction. New browser faults can steer the active coding turn up to three times using diagnostic categories. Turn completion ends steering. Private forms are excluded from preview reports.

Recognition can stay active during calls when enabled and load permits. The camera checks up to five faces from left to right, waiting for three consistent observations. A name is a hint only. Unknown or duplicate matches remain unnamed. Ask “Who can you see?” Personal introductions still require one clear face. Raw frames for recognition stay local.

The playback gate accepts a recognized interruption independently of local loudness and discards late audio while muted. Local speech can trigger a cut with a paired echo canceller. Run interruption-test.py alongside jitter-test.py on Debian with a PulseAudio null sink.

## Version 7

Say “zoom to fit” or “fit the page to the screen” to clear a manual close-up. Web pages and floating sites measure horizontal overflow automatically. Vertical scrolling is preserved. Very wide fixed layouts have minimum scales of 35% on screen and 30% in panels. Touching the orb produces a ripple. When idle it can give a brief giggle, at most once per 25 seconds.

Read-only shortcuts can dispatch after 200 to 340 milliseconds of stable text. This excludes network, recognition and playback. Dictation, approvals and destructive commands retain longer checks. On slow calls the private pilot report includes reply and dispatch timing maxima and counts, measured from the last input transcript fragment. No spoken text or audio is included.

## Version 8

Microphone activity alone no longer silences playback. A recognized word can cut an active response. The first five milliseconds of resumed audio fade in. Repeated transcript fragments cannot continuously extend the mute. The pilot automatically reports discarded playback or at least five audio underruns at call end, in addition to other detected faults. Say “send audio diagnostics” for a private snapshot during a call. A queued report still needs network delivery. This uses the existing private pilot channel and includes only fixed status, timing and count fields. It does not include raw logs, recordings, names, transcripts or camera frames.

## Version 9

The bottom-right wordmark shows the application version at home and over websites. The volume button moved to the lower left. Set thomos-version in home.html when packaging a new version. The overlay and volume indicator read that same label.

GPT-Live handles ordinary overlap and corrections. Brief acknowledgments leave audio queued. Say “stop talking” or “wait” to interrupt playback while keeping a development task running. Say “cancel the task” to interrupt the active worker. Natural conversational timing still depends on the model, microphone and speaker hardware.

Run interruption-test.py on the Debian null sink with SPOKEN set to “yeah”, “mm-hmm”, “Wait”, “Stop talking” and “no I meant Thursday”. Run node brand-test.cjs with playwright-core and Chrome to check the badge at three screen sizes.

## v10 post-call reviews

After hang-up, a persistent queue waits for idle time. The configured OpenAI key pays for the review. Codex runs read-only in a temporary folder. When the CLI rejects the project's billing arrangement, the Responses API handles the review. Events include the reviewer used. Only a fixed set of lessons enters future prompts. The private summary stays in local history. Transcription must be enabled for speech review. Sensitive calls use outcome and timing evidence only when detected. The filter can miss sensitive speech.

Installed pilots send issue counts in groups of at least three reviews, or a smaller final group on a version change. Audio fault reports and matching fixed-expression proposals remain separate. Pilot 002 has a separate private inbox and deploy key. Never share a pilot image beyond its intended recipient.

Run `python3 -B fleet-review.py --review` on the operator Mac to compare released versions and ask Codex for a read-only code review. Review the resulting change, run review-test.py, director-test.py and Debian audio replays, then sign the tested application files with the offline release key. Compare later reports by version. No device can approve or sign an update. App releases never include the installer, private reports or device keys.

## v11 worker checks and media

Installed devices run a short read-only Codex tool check when idle once per boot, billed to the configured key. “Check Codex” repeats the test on demand and reuses results for 30 seconds. The diagnostic thread has a single receipt tool, an empty working directory and no web search. Real delegated tasks use the separate normal worker. An active tool round trip, a completed turn and a successful display action are separate facts. The private worker report contains only release number, source (probe or task) and an allowlisted status. Identical reports are suppressed for the process lifetime. See fleet-review.py for counts by version.

The model gets a compact route list and current worker evidence at wake. The worker gets full schemas and the searchable view catalogue. Saved layout corrections stay in layout_memory. Use “show me templates” and “show me templates for charts” to explore. Browser media uses per-stream volume, preserving the voice output and manual changes.

## v12 private fleet monitor

Go to http://127.0.0.1:8764 on the operator Mac. The login service local.thomos.fleet runs from ~/Library/Application Support/ThomOS/Fleet. Run bash fleet/install-mac.sh from the source directory to reinstall after signing into gh. To stop and remove the login service run launchctl bootout gui/$(id -u)/local.thomos.fleet and remove ~/Library/LaunchAgents/local.thomos.fleet.plist. No public dashboard credentials or ports are used.

Each minute an installed pilot sends a fixed status to a replaceable presence ref in its private pilot inbox. The device ID is a one-way digest of its randomly generated installation volume UUID. Reinstalling creates a new identity. Cloning an already installed volume duplicates it. Trial USB sessions are excluded. Create /etc/thomos-no-presence on the device to disable the heartbeat. It remains off until the file is removed and the agent restarts. This setting does not change the separate diagnostic reports.

The monitor reads both private inboxes via gh every 30 seconds. A changed receipt establishes presence, irrespective of the device clock. Allow one full heartbeat when starting the dashboard. A device goes offline after 180 seconds without a change. Stale source data becomes unknown after 90 seconds. Counts refer to reporting installations, not accounts or people. Voice calls are sampled. A pending slot is not a device. Older reports are shown only as last-known evidence. Status is not a complete call or usage log. A new pilot needs a dedicated private inbox, a separately provisioned key and a matching dashboard entry. This implementation targets the two pilots. It is not a mass-distribution service.

## Native apps

Ask for a mind map with up to six branches and two short supporting ideas per branch. Use a numbered branch to focus, or ask for an edit. New app rehearsals include thomos-tide.css. Link the stylesheet, add class thomos to the body and use main, .grid and .panel. The CSS leaves unrelated pages and the original live site unchanged.

## v13 saved city

The dashboard shows the most recently reported city from the installation's saved weather location. Change it by saying “Set my weather city to Melbourne” or clear it with “Forget my weather city”. The heartbeat includes a catalogue reference for the city name alone. It is resolvable by anyone with the catalogue and is not a secret. Region, country, coordinates, account name and free-form location text are omitted. A city cannot be inferred from older receipts. The local fleet monitor uses the same cities.gz as setup. Create /etc/thomos-no-city to omit the field. Clearing the setting removes it from the current dashboard after the next successful report. Earlier Git objects may remain in the private inbox.
