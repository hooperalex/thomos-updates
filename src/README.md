# ThomOS

Choose Jack (Cedar) or Jill (Marin), enter a first name, then select a city or type your own. On camera-equipped systems an optional photo lets you confirm a face or label people one at a time. The app keeps local numeric profiles for labelled faces and discards the photo. Face matches can be wrong and do not unlock the [credential manager](Vault.md). History is shared on the device. See [inbox events and automatic wake](Events-and-updates.md).

Say “switch to Jill” or “switch back to Jack” to change both the name and voice. Say “Hey Jack” or “Hey Jill”, “voice options”, “use the Marin voice”, or “change your name to Sam”. The new wake phrase and voice apply after hang-up. Unsupported names use Hey Jarvis as a fallback. Mouse and key presses do not start a call. Voice, arrival and enabled events can wake the assistant. Say “turn off face wake” to suppress automatic camera greetings.

Try “Create a picture of a tiny glass city”, “list my generated images” or “show generated image two”. New images use the OpenAI Images API and cost API credit. The guest saves PNGs in ~/Pictures/ThomOS. Export them before shutting down a live USB.

Offline city suggestions use a subset of the [GeoNames database](https://www.geonames.org/) via geonamescache, grouped by region and country and sorted by population under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). No typed query is sent to a location provider. The saved city and name are included in cloud voice context.


For an Intel or AMD UEFI PC, see the [live USB guide](Live-USB.md). Use a separate blank drive and keep the Mac drive intact.

On an Apple Silicon Mac with Lima 2.3 installed, open **Start Voice.command**. The launcher boots Debian, starts the kiosk and arms local wake detection. For this test VM it restores the saved owner-only test key. A missing or rejected key opens a persistent setup screen with an OpenAI link. Replacement keys last for the current boot. Allow Lima microphone access if macOS asks. Use the green Mac window button for full screen.

Say **Hey Jack** or **Hey Jill**, wait for the green glow, then talk. Try “Make a page with a big button that changes colour and show it to me.” Say **hang up** or leave the conversation quiet for 30 seconds. The AI can also call hang_up when the conversation ends. There are no daily or call-length caps. Hanging up closes cloud voice. An active local build can finish in the background with separate Codex usage. Its completion appears in the local inbox. The orb returns after each call. Open pages remain in background tabs. Say “go back to the app” after waking Jarvis. Private dictation finishes before the screen returns home. Project files stay on the guest. Saved memories and bookmarks persist across calls in the guest’s ~/.jarvis.sqlite. Ask “Remember that I prefer short answers”, “What do you remember?”, “Forget my answer preference”, “Bookmark this as News”, or “Open my News bookmark”. Explicit preferences and recent task checkpoints can inform later calls.

Say **“shut down”** then **“confirm shutdown”**, or **“reboot”** then **“confirm reboot”** within 20 seconds. Say “cancel” to keep working. This affects the running ThomOS guest or booted PC. Save your work first. The kiosk uses 48 px cursors.

## Voice-only operation

Say **“Show me what you can do”** for a spoken tour. The [voice guide](Live-upgrade.md) covers layouts, zoom, charts, backgrounds and the liquid checklist. See the [ticket review](Ticket-checks.md) for verification and external dependencies.

Once the kiosk is running, say **Hey Jack** or **Hey Jill**. No pointer, keyboard or visible tabs are needed for the following controls.

- “Show me the space slides.” Pause with “hold that”, then “resume”, “next”, “previous slide”, “go to slide three”, “play that again” or “close slides”.
- “Teach me how a seed grows in three animated slides. Wait for me after each one.” Otherwise Jarvis follows narration automatically. A slide holds its final frame. In follow mode an assigned phrase unlocks the next slide, with no slide timer. On hang-up the presentation closes.
- “Open developer feedback.” “Draft ticket eight about the reply delay.” “Review ticket eight.” Only after reviewing the exact draft, “Approve and send ticket eight.” Say “Cancel ticket eight” to dismiss the pending approval. Remote delivery requires the configured admin service. See board-admin.md.
- “What can you access?” “What did I miss?” “Remind me in ten minutes to check the oven.” Notifications are visual and do not start a paid call. See Events-and-updates.md.
- “Remember how I like my news.” “Review the correction.” “Undo the change.” “Resume my last website task.” Routines and approved preferences persist separately from the permanent local journal.
- “Test the change in rehearsal.” “Replay the failed test.” “List the versions.” “Restore version …” Site tests run in a fresh browser with a read-only copy of the candidate and a separate network namespace. Replays cover local HTML pages, clicks, scrolling and content assertions. Publishing a candidate or restoring a Git snapshot replaces the local site tree after testing. Cloud-connected workflows and arbitrary external transactions are outside this replay facility.

The default notification timezone is Australia/Sydney. The Mac launcher, initial OS permission prompts, release trust configuration and admin provisioning remain operator tasks. A voice command is not proof of the speaker’s identity. Keep ticket delivery disconnected on shared devices until the account owner is comfortable with that limitation.

## Named routines

Say “Teach a routine called Morning News. Open ABC News, find the three main headlines and read them to me.” Later, say “Run Morning News.” You can also ask to save what she just did, list routines, edit one by name or forget it. The assistant saves instructions in the same local database as memories and follows them using the current page on each run. A routine runs when requested.

## Talking and browsing

A two-note chime signals a call. Ask “What woke you up?” to hear the trigger. Jarvis greets you first. The orb shifts to mint when listening and moves with her voice as she speaks. Jarvis can illustrate explanations, highlight text, zoom to a percentage, reset the view, inspect a page in the background and switch to it. A requested screenshot goes to ~/project/screen.png and masks standard form controls.

For hands-free sign-in, say “Enter my password” or “Enter my private email” separately and wait for the local spelling prompt before spelling. The cloud call closes first. Use Alpha through Zulu, “capital” before a letter, zero through nine, “at”, “dot”, “dash”, “underscore”, “bang”, “undo”, “clear”, “finish” or “cancel”. Finish fills the field. Wake Jarvis again and ask her to return to the previous tab and continue. Ordinary email requests use cloud voice. The local mode requires a visible matching field on a secure page. Recognition can make mistakes.

**Stop Voice.command** shuts down the guest and detaches its disk. Wait for it to finish before ejecting the USB drive. Keep the VoiceLab.sparsebundle and the launcher folder together. For a renamed drive, set VOICE_DISK to the full path of the bundle.

## Development

Run the following in the launcher folder on the Mac.

- `./voice boot` opens the display with the microphone off on a fresh boot.
- `./voice start` arms local wake detection. `./voice mute` removes the temporary key and stops capture.
- `./voice status` reports off, sleep, wait, listen, talk or error.
- `./voice update` deploys edited scripts and restarts the kiosk.
- `./voice build` provisions a fresh VM on a mounted VoiceLab image. The provided disk is already built. To create a new empty one on another drive, run `hdiutil create -size 16g -type SPARSEBUNDLE -fs APFS -volname VoiceLab /Volumes/Untitled/VoiceLab.sparsebundle` with the destination adjusted.
- `LIMA_HOME=/Volumes/VoiceLab/lima limactl shell voice` opens the guest. The project is in /home/voice/project and the site is in its site folder. The runtime log is /run/user/1000/kiosk.log on this VM.

The guest uses the Mac’s network, including Wi-Fi. This ARM64 VM is for Apple Silicon. For a dedicated x86-64 or ARM64 laptop, use a fresh Debian 13 installation with working Wi-Fi firmware and a separate administrator account. From this folder on the target run `sudo bash packages.sh`, `sudo bash wake-install.sh`, `sudo bash dictation-install.sh`, `sudo bash embedding-install.sh`, `sudo bash install.sh`. The last command sets up automatic kiosk login on tty1. Run `sudo bash wifi-setup` from the administrator console to choose a wireless network. To arm voice on bare metal, supply the API key to /run/user/$(id -u voice)/voice-key as the voice user with mode 0600 after login on each boot. Physical laptop hardware and startup are untested.

## Privacy and costs

During calls, changed summaries of the visible site (host, title, headings, button labels and alerts) go to the voice model and can accompany Codex requests. Page text can contain personal information. Standard password and payment pages are limited to the host when detected. Local previews also report script and network errors. Codex is asked to check builds with a masked preview image held in memory. There is no continuous screen video.

The named offline detector listens for the chosen phrase. The Hey Jarvis model is only used when that is the selected or fallback phrase. During calls the service streams microphone audio to OpenAI. Voice time and Codex usage are billed separately. When enabled, the assistant tries to read an available Linux camera and keeps the latest frame in memory locally. Visual requests can send a still image to Codex. The Mac microphone is passed through by Lima. The VM does not automatically inherit a Mac webcam. Use a Linux-visible camera for vision. The camera and local wake detector stay on after hang-up. Run `./voice mute` to disarm both. [Face wake and voice controls](Live-upgrade.md) explain local recognition, inferred introductions and how to turn them off.

The bundled openWakeWord pretrained models are licensed CC BY-NC-SA 4.0. Model attribution and source are available at https://github.com/dscripka/openWakeWord.

### Following along
Ask “What’s happening in the news?”, “Show me the lead story”, “Summarise this page”, “Scroll down” or “Find the ABC page I visited”. News defaults to ABC Australia. Live web search is enabled. History lookup searches Chromium titles and URLs on request and omits query strings and fragments. Browser activity gives the orb a ripple of light and sends a generic signal during calls. No key values or pointer coordinates are sent by that feature.

Speech illustrations wait for matching words at the speaker playback position. Unmatched labels can be skipped. The timing is approximate.

Recording defaults on from v15. Say “Turn off transcript recording” to stop future capture or “Turn on transcript recording” to resume. From v15, capture defaults on. Live calls save both audio streams locally as FLAC and keep transcribed words and events without expiry. The off command persists across restarts. Existing v11–14 installations have no way to distinguish a never-set flag from an earlier opt-out. The equivalent launcher commands are `./voice transcripts off` and `./voice transcripts on`. Turning capture off keeps saved history. Use `./voice history` to check recent activity. Chromium also keeps independent browsing history.

Ask “What did we discuss last call?” or “Find the conversation about the moon. What did I say before that and what did we open afterwards?” See [Call history and live scenes](Live-upgrade.md) for storage, privacy and voice examples.


### Moving illustrations
Try “Animate a rocket weaving around the moon with two butterflies following it”. The animate_scene tool accepts up to six independent emoji, each with a motion preset or up to ten percentage waypoints, a start delay and duration. Cue words can synchronise a scene to speech. On the main screen familiar topics also animate directly from the spoken transcript. Presentation scenes can stay in motion across utterances. Reduced motion keeps the symbols still. The player never intercepts clicks.

## Logos and site art

Use “Show the GitHub logo” or “Take the shape of the selected site's favicon”. Web panels use an exact-host match in Chromium's local favicon cache and fall back to local brand artwork or the globe. No external favicon lookup is needed. A favicon is decorative and does not authenticate a site.

The local collection adds 3,471 paths from [Simple Icons 16.40.0](https://github.com/simple-icons/simple-icons/tree/16.40.0), distributed as a CC0 compilation. Individual marks belong to their owners and may have usage restrictions. See the [disclaimer](https://github.com/simple-icons/simple-icons/blob/16.40.0/DISCLAIMER.md).

## Voice shortcuts

- “Draft an email.” “To Sam.” “Subject is Friday.” “Body should say let's meet at noon.” “Clear the subject.” “Discard this draft.” These edits affect the onscreen unsent draft. The draft closes on hang-up. Recorded speech may remain in the local history.
- “Show last call transcript.” “Next page.” “Close transcript.” Private or missing transcripts may be unavailable.
- “Show the weather here.” The forecast widget needs fresh source data. “Show wind and tide as separate charts.” Ask to update a particular window by number.
- For videos, ask to open the YouTube link in a floating player. Say “Pause the video”, “Play the video” or “Close the video”. Individual videos can disallow embedding.

See [ticket checks](Ticket-checks.md) for what was tested and what remains open.
