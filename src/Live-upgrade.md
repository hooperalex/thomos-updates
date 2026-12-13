# Call history and live scenes

## Finding a moment

Try “Find when we talked about building a garden app. What happened before and after, including what you did?” Then try “Give me ten turns either side” or “Go back through that whole call.”

Keyword and semantic searches return five spoken turns on either side of each result by default. Jarvis can request up to twenty each way. Page changes, reminders, tool activity and task outcomes in that window come along in order. They never use up the spoken turn count. Context stops at the call boundary. The transcript and event timeline can be read in batches of 40 records. Older calls can contain only actions if speech capture was off.

The guest retains both sides of captured speech as text, events and local MiniLM embeddings indefinitely in `~/.jarvis-history/events.sqlite`. The database is unencrypted and grows with use. Protect the drive. From v15, call audio defaults on. Local FLAC files under ~/.jarvis-history/calls contain microphone and generated assistant streams with an arrival timeline. This includes generated audio that may not have played. No recording is uploaded by support. Local private spelling stays separate. Anything spoken during regular cloud voice can appear in the transcript, including personal details. The guest generates embeddings in the background. Previous-call excerpts can go to the cloud voice model at wake, and retrieved records can go to the assistant when answering questions. Speech recognition can make mistakes. A transcript is evidence of speech, not confirmation that a task succeeded.

## Talking through a scene

Try “Take me from Earth to the Moon and then Saturn.” Scenes follow spoken cues. The browser animates the scene between cues so Jarvis can pause, change course or revisit it. Say “Hold that” or “Go back one slide” whenever useful. The orb can change colour with mood. A tickle sends a pulse of light through it.

## Floating windows

Try “Show my project and the developer feedback page side by side. Add a terminal showing uptime. Focus on feedback and scroll down as you explain.” Jarvis can arrange up to four panels, zoom, swap positions or expand a website. Panels refresh from background pages at intervals. Use voice to interact with a panel or expand a page for full-screen access. Terminal panels show snapshots of project files, disk space, uptime, memory, location or version history. Say “Close windows” to clear the stage.

## Verification

Isolated tests in the Linux guest covered persistence across restart, transcript opt-out, backfill, keyword and semantic retrieval, variable context, event ordering, browser movement and slide changes. Speech detection and audio timing were tested with synthetic input. Real room acoustics, echo and network delay can change the result. The restart applied the new CPU and memory settings.

## Discovering controls

Say “Show me what you can do” and then “Next page”. The guide uses the same 25 registered tools as the worker. On each wake the voice model gets the tool names and an availability summary. “What can you access?” checks current devices and services. A configured tool can still fail on a particular site.

| Say this | What it does |
|---|---|
| “Compare Earth, Mars and Mercury in a table” | One Markdown request becomes an animated local table. “Highlight row two” calls attention to one item. |
| “Add pack the telescope to my to-do list” | Saves a local task. Say “Show my to-do list”, “Check off item one”, “Uncheck item one” or “Dismiss the list”. |
| “Display a temporary checklist” | Markdown checkboxes are temporary. Only explicit task requests update the local checklist. |
| “Plot January 20, February 35 and March 27 as a bar chart in dollars” | Uses the supplied values. Say “Make it a line chart”. Pie, doughnut, area and scatter plots are also available. |
| “Show one wide window above two smaller ones” | Reflows the workspace. Say “Move window two to the top right” or “Bring window three to the front”. |
| “Follow the Night flowers link in panel one” | Operates the real background page while other windows stay visible. The display periodically refreshes. Private fields and submissions are disabled in this tool. |
| “Zoom window two to 300 percent” | Web pages start at 200%. Narrow previews have a minimum layout width to keep the site usable. |
| “Fly around as you talk” | Changes the orb’s motion. “Stay still” and “Return to the centre” are available. Reduced motion takes precedence. |
| “Show an animated forest background” | Chooses a local image or GIF for the call. “Clear the background” removes it. |
| “Find an online butterfly icon and put it on the right” | Searches Iconify by generic keywords and caches selected artwork with credits on this guest. |

The local catalogue includes 3,972 emoji and 58,190 vector entries including variants. See [artwork credits](assets/LICENSES.txt) and [the 26 backgrounds](Backdrops.jpg). A task display is stored on this guest and is independent of external productivity accounts. Chart data and active displays clear on hang-up. Their spoken contents can remain in the transcript.

## Speech emojis

Say “Show emoji options” to see all four modes. The choice lasts for the current call.

| Say | Result |
| --- | --- |
| “Turn on emojis” | Spoken words and chosen illustrations together, the default. A chosen illustration takes priority. |
| “Use automatic emojis only” | Local cues follow words in Jarvis’s speech, including “stormy” ⛈️ and “ice cream” 🍦. |
| “Use chosen emojis only” | Only deliberate speech illustrations from Jarvis. |
| “Turn off emojis” | No speech illustrations. You can still ask for a scene, app or animation. |

Speech cues run locally as your transcript arrives and follow the playback clock for Jarvis’s voice. The current vocabulary covers 4,320 word keys and 32 two-word phrases, including variants. Timing depends on transcript delivery. The orb becomes a [blue-green liquid shape](Word-shapes.mp4). Waves travel along the subject’s own perimeter. Light follows the movement inside the shape. Short phrases can keep the same subject across actions, as in “The sleepy dog wakes up. It runs.” Subject tracking uses local rules and can miss ambiguous references. Unmatched words hold the previous shape briefly. A [checklist](Checklist.png), email, calendar, contact or note view supplies its own outline when there is no spoken cue. Presentations, windows and explicit [orb animations](Morph.mp4) take priority. The preview uses a scripted sequence and simulated voice levels.

## Saved items and reusable views

Jarvis chooses a view from the type of each saved item. “Show widget templates” lists the available views. “Show templates for email” narrows the catalogue. The catalogue describes what the OS can display even if the database is empty.

| Try saying | What happens |
| --- | --- |
| “Save a note called Packing with orange socks and a hat” | Saves the note locally and opens it. |
| “What was in my packing note?” | Looks up the saved note. |
| “Search saved items for garden” | Searches across local tasks, notes, email excerpts, events and contacts. A single match opens directly. |
| “Show my tasks”, “Open the second one”, “Mark this done”, “Go back” | Updates the original checklist and restores the page. |
| “Find saved emails from Kim” | Looks for local excerpts. No mailbox is connected. |
| “Next page”, “Read this”, “Go back” | Moves through results or longer items and restores the selection. |
| “Split into two blue hearts over a starry lake” | Plays the orb animation with the packaged lake background. |

Search matches all supplied words across fields, ignoring case and accents. The results view shows up to 100 matches, five per page. The existing checklist shows six per page. Each visible number resolves to a stable ID. Preview [a results list](Saved-items.png), [a single task](Task.png) or [a saved email](Email.png) with fictional data.

Saved items live in the guest’s unencrypted ~/.jarvis-history/todos.sqlite alongside the existing checklist. They persist across calls. Saving an event here creates no alarm or calendar entry. Saving an email excerpt does not send anything. The voice worker can receive visible results and opened text as context. Avoid saving secrets.

## Personal defaults

A saved weather city passes to both the voice session and the worker. “Set my weather city to Melbourne” changes it. “Forget my weather city” clears that preference. Asking about another place once keeps the existing default. These are named local memories in ~/.jarvis.sqlite. Deleting a preference leaves earlier call transcripts intact. Jarvis is instructed to look up current forecasts and display them directly, subject to connectivity and tool availability.

## Voice and recovery

The voice session uses GPT-Live over WebSockets with separate capture, network receive, playback and logging tasks. Jarvis discards the queued speech when local voice detection triggers. It cannot retract sound already in the hardware. To catch up, it trims quiet stretches and can raise tempo by up to 9% with pitch preservation. Timing logs measure the local playback queue. They exclude user thinking time, cloud latency and tool work.

The VM now runs with four CPUs, 5 GiB of memory and a 2 GiB compressed swap device. Returning home activates an existing window and verifies its visibility. A pending return marker survives a service restart. The update installer ships the media catalogue separately from signed code-only releases.

## Optional MCP Apps host

The standalone stdio adapter runs with `python3 /absolute/path/to/outputs/orb_mcp.py`. Keep forms.py and home.html alongside it. A compatible host gets the display-only Markdown tool, a sandboxed interface and structured results. It has no microphone or task database integration. This adapter is optional and has not been registered globally. The kiosk uses the local rendering path directly.

## What changed on 13 December

On waking, Jarvis gets a short digest of up to three useful prior calls. She can start with a brief acknowledgement and skip it if you speak first. Saved defaults include a weather city. A weather preference does not track your current location.

- “Make the text bigger”, “Give me more space” and “Reset layout” adjust the current type of view. Layout corrections persist in `~/.jarvis-history/layout.sqlite`. A fit check warns about clipping or overlap. “Reset window preferences” clears remembered placement and zoom for a selected site. Site keys in `windows.sqlite` are hashed.
- “Show me the space slides” starts a continuous story. The exhaust close-up follows the moving rocket, then narration about the whole rocket brings the wider scene back. “Pause the story”, “resume”, “zoom in on the exhaust”, “zoom out”, “rewind” and “start over” are local controls. Ask for a plot change to have the worker rewrite the remaining scenes.
- Recurring characters retain the same art within a story. The browser checks visible bounds, overlaps and image loading. It can move an obscured actor or replace unavailable artwork with a flagged placeholder. This cannot verify the meaning of every image. The small liquid orb still responds to spoken words.
- “Show a photo of a giraffe”, “use the second one as my wallpaper”, “put an illustration of a lake behind the scene” and “reset my wallpaper” use the stock library. Search can send generic subject terms to Openverse and fetch selected images from the service, Wikimedia or Flickr. Results include credits. Local art and the most recent 24 selections are available offline, along with the pinned wallpaper. Temporary images clear on hang-up.
- One liquid orb remains on the screen while Jarvis works. During long quiet tasks she can give a brief spoken progress update. The [current preview](Word-shapes.mp4) supersedes earlier motion studies, including Loading.mp4.

The interruption detector requires sustained speech. The output path rounds loud peaks and drains the tempo buffer during pauses. This protects against dropped word endings. Room echo and speaker distortion still need a physical listening check.

## Choosing a speaking voice

Say “Show voices”, “next page”, “use voice number eight” or “change your voice to Willow”. Ask “What voice are you using?” to distinguish the active voice from a saved change. “Reset your voice” selects Marin. The [OpenAI Live session reference](https://developers.openai.com/api/reference/resources/live/methods/create) sets the voice at startup. The current call stays open. The selected voice starts on the next wake.

## Arrival and the pointer

Move the pointer near the sleeping orb for a playful dodge. Clicks and keys never start calls. Native browser cursors preserve correct hotspots. The setup wizard appears automatically.

A Linux-visible camera can start a paid call when one face remains stable. The local OpenCV detector waits for three matching samples. On the first clear solo visit, the opening can be “Wait, who’s this?” During a call, a new face can prompt a single introduction at a quiet pause under the stricter v19 checks below. Recent unnamed visitors are distinguished in memory for ten minutes after their last clear sighting, up to sixteen at once. Restarting the agent clears that temporary memory. A camera dropout invalidates any pending name association. A clear spoken introduction, including a name that answers that question, can associate the name with the face without a separate save command. The same person must stay in view. A group introduction never automatically assigns a spoken name to a face. A returning visitor needs a period of absence before another automatic wake.

The VM saves names and numeric face profiles locally under `~/.jarvis-faces/profiles.json`, with owner-only permissions and no stored face photos. The file is unencrypted. The conversation receives a presence hint and possible name. Camera-based visual requests can still send a still frame to the assistant. Treat recognition as a greeting cue. It does not establish identity, authorize actions, or separate users’ histories. The temporary live USB session loses face profiles on shutdown. Tell visitors about recognition and recording before using this in a shared room.

Say “Face recognition status”, “Turn off face wake”, “Disable face recognition”, “Forget my face” or “Forget Alex’s face”. Disabling detection leaves existing profiles intact. Mute to turn off the microphone and camera together.

### Local awareness in v16

From v17, queued work starts on return to idle or completion of another task. Every 30 minutes, when idle, the local heartbeat checks recent unresolved work and prepares a local handoff for the next conversation. It does not automatically repeat commands or place a call. Say “Where did we leave off?” to review it.

The existing face detector checks roughly once a second. Face wake still requires three matching samples. Automatic face greetings have a two-minute cooldown. Say “Turn off face wake” to keep local recognition without arrival calls.

With recognition enabled and the device idle, the first run fetches the 3.8 MB NanoDet model from [OpenCV Zoo](https://github.com/opencv/opencv_zoo/tree/main/models/object_detection_nanodet) and checks its SHA-256 digest before loading. Frames stay local for this check. Current object labels can be included in cloud voice context. Object sightings never start voice. Estimates can be wrong and are not identity or safety checks.

Object checks normally run every six seconds at rest and four seconds while listening, with a two-second recheck after a change. Repeated detections are required. The detector yields to speech playback, active jobs and system pressure. Say “Object detection status”, “What objects can you see?” or “Turn off object detection”. To stop idle camera use, disable face recognition.

### Quiet awareness in v17

Ask “What woke you up?” during a call to check whether the wake phrase, a notification or a face arrival started it. Say “Wake word only” to silence automatic calls or “Restore automatic wake” to use your previous settings. An automatic face greeting cannot start for two minutes after a call. A supported personal wake phrase disables the separate Hey Jarvis detector.

The local [OpenCV Zoo facial expression model](https://github.com/opencv/opencv_zoo/tree/main/models/facial_expression_recognition) downloads once with a SHA-256 check. When a single face is visible during a call, a consistent expression can give the voice model a tentative cue about pacing or tone. Inferences can be wrong. There is no separate mood log. Anything spoken about a cue may appear in the saved conversation. Say “Turn off expression cues” or “Enable expression cues”. A camera change by itself never triggers a spoken mood check. New camera cues wait for a user turn and are grouped at most once a minute.

### Joining an active call in v19

A change from a known name to an unknown label is insufficient. The camera must see one additional clear face, with everyone already present still matched. The new face must stay below 0.18 cosine similarity to saved profiles and the call baseline across five consistent observations spanning at least four seconds. This is a similarity score, not a probability. The local detector waits for a three-second speaking gap with no pending reply, playback, active task or pending confirmation. A candidate expires after 30 seconds. At most one newcomer prompt is allowed per call. Matching can still be wrong.

## v20 shared camera and local maintenance

Say “Take a selfie” or “Let me see myself”. The next fresh JPEG appears on the home screen. “Retake it” replaces the picture, “save that photo” writes a private JPEG in ~/Pictures/ThomOS and “close the photo” dismisses it. Hang-up clears the preview. The camera publishes one JPEG per second after warm-up. Local recognition and requested camera analysis share it. Explicit visual questions can send a frame to Codex. There is no automatic camera upload loop. The setup screen uses its own preview while normal capture is suspended.

“Fix the camera” rechecks the webcam driver and device rules. A missing or stalled camera triggers one automatic recheck on demand, at most once per minute. Audio pressure can pause capture. “Repair audio”, “repair Wi-Fi”, “check for updates” and “update Debian” use existing maintenance actions.

“Check admin status” reports availability. “Open Codex admin” ends the call on the designated installation. At the physical console, enter one task in English and type the displayed challenge within two minutes. Blank Enter cancels. Anyone with physical keyboard access can approve. The challenge confirms intent, not identity. Codex gets full root and network access for up to ten minutes. Changes can persist. Task text and tool results can reach OpenAI. Never enter secrets. Return with Enter. No voice task, approval or password goes to the privileged helper.

The fleet worker field shows the last result. A temporary rate error pauses new voice Codex submissions and probes for 30 seconds. Local shortcuts continue. A generic 429 without a cause is reported separately from an explicit temporary limit or credits restriction.

## v21 camera processing and API usage

OpenCV processes frames locally. A stable arrival may still wake a paid Realtime session. Say “wake word only” to suppress automatic greetings and notifications. No automatic Codex startup check runs. Say “check Codex” to run one. Unanswered sessions and sessions whose only tasks were local camera commands retain local history and skip remote post-call reviews. Normal conversations can still receive a review. A detected Codex limit pauses remote reviews for 15 minutes in the running process. Individual review retries also retain their existing per-call delay.

## v22 silent camera context

This replaces previous camera wake and newcomer behaviour. Camera observations never start a voice session or send mid-call hints. A call you start receives one opening text snapshot of local face and object status, which may include suggested names. Notification calls omit that snapshot. Later changes are recorded in a 16-entry in-memory log without names, frames or face vectors. The log is excluded from the journal, remote reviews and telemetry. A restart clears it. Ask “Who is here?” to refresh local matches, or “Take a selfie” for a local preview. An explicit question requiring image interpretation can still send a frame for analysis. Configured notification wake remains independent.

## v23 cost control and wake recovery

Live voice stays on GPT-Live 1.1. Local shortcuts still run first. A local rule picks Mini for straightforward Codex work and Astra for development, difficult or ambiguous tasks. A stable thread sends changed view sections and retrieves history on relevant turns. Less common tools are discoverable in the thomos namespace. Codex requires an eligible API organization. Subscription credit restrictions can block the CLI even with a positive API balance. No benefit or billing setting is changed.

Nano summarises and classifies queued background requests before execution. The original request remains authoritative. The summary never authorises work. Post-call analysis starts on Nano. A missed correction, failure, misunderstood request or multiple operation failures can escalate to Mini. Repeated task failures with a missed correction can escalate to Astra. A missing Nano model falls back to Mini. Usage limits defer reviews. No extra planning request blocks the live voice path.

The Mac dashboard reports estimated USD per device and across devices today UTC or since upgrade. Standard token prices are in reflection.py. Voice uses session seconds at $0.05/minute, with elapsed estimates during calls and when a final receipt is missing. The ledger uses cumulative token differences and short cache writes. Individual tool charges, long cache retention, missing events and pricing changes can affect estimates. Image counts are listed separately without a dollar estimate. Standalone admin console work is excluded. Daily entries settle on the UTC day the usage event is received. There is no historical backfill.

The local meter stores aggregate numbers in ~/.jarvis-history/meter23.json. Devices with private fleet reporting send only those aggregate day and lifetime counters plus wake microphone state with existing check-ins. No prompts, audio, photos, keys or task details are in these counters. The dashboard does not query billing or purchase credits.

The offline detector accepts an exact initial wake phrase followed by a command. A persistently zero PCM stream is checked for a changed input or mute after eight seconds. After thirty seconds it reopens a silent unmuted stream. Mute is respected. Camera activity still cannot start a voice session.

## v24 · Sign into Codex and check for updates every five minutes

From Home while idle, select **Connect Codex**, then **Get code**. Scan the QR with your phone or open https://auth.openai.com/codex/device and enter the one-time code shown on your own screen. Approve the sign-in with your ChatGPT account. If necessary enable device code authorization in ChatGPT Settings under Security. The QR encodes only the fixed OpenAI URL. Pairing pauses wake detection. Close the dialog to cancel a pending code. After connecting, ask “Hey Jill, check Codex” or “Hey Jack, check Codex” to verify a tool round trip.

The saved ChatGPT login in the voice user's private ~/.thomos-codex directory is shared by regular Codex work on that device. Never copy that directory to other devices. Select **Codex · ChatGPT** and **Sign out** before sharing. After signing out, Codex returns to API-key mode, which can be blocked by the monthly credits benefit. Voice, summaries, planning and other API calls retain the configured key. The separate local administrator console still requires an eligible API key. Signed-in Codex usage is subject to the ChatGPT plan and excluded from the API meter.

Installed devices check the signed app feed after 40 seconds, then every 300 seconds while idle. Active work delays checks. The existing service verifies and applies queued releases when idle on its own roughly two-minute cycle. Older installations still use their existing timer to receive v24. Debian package schedules are unchanged.

## v25 · Wake after a pause and tap to start

Say the wake phrase on Home or tap that same label once while idle. The label starts the normal call path, including the usual ready chime. It cannot start another call during setup, ChatGPT pairing, or an active call. Tap checks the default microphone mute state and leaves mute intact. On an audio fault, F8 → A restarts audio and voice.

The offline detector now ends stale speech after a short quiet gap, allowing a fresh wake phrase after background speech. A longer pause is allowed after “Hey”. Name matching and confidence thresholds remain unchanged. Background noise can still mask speech.

## v26 · Microphone check

The wake and call paths adjust quiet sound locally up to 4× while limiting peaks. The filter reduces rumble and attenuates steady background sound between phrases. Strong wake input bypasses processing. During playback the call path avoids extra amplification. The home orb gently responds to speech-like input. The source selector skips playback monitors, retains a working default, and can move to another available, unmuted microphone after 30 seconds of digital silence. If the default is muted, it leaves it muted.

The private fleet monitor reports up to 60 seconds of scalar measurements per check-in, separately for wake and calls. Each row shows raw and processed 85th-percentile speech-like RMS in dBFS, the 20th-percentile ambient level, their raw difference, raw peak and the count of 20 ms frames at or near full scale. Playback is excluded from speech and noise estimates. The display requires half a second of speech-like frames and shows an earlier speech sample for up to 15 minutes if available. Speech detection can include a television or someone else. No identity, transcripts, recordings or individual frame data are included in these diagnostics. Local call archives remain unchanged.

## v27 · Wake capture matches call capture

Both modes open the same 24 kHz mono input, including the echo-cancelled microphone when available. The local wake detector converts each 80 ms block to 16 kHz and preserves filter history between blocks. Diagnostics measure the input before conversion. Jack and Jill match the configured wake phrase without any face or speaker identity check. Tap the phrase on Home to start manually.

## v28 · Reusable screens for agents

Installed devices receive native template discovery and composition through app_view. Try asking for a temporary packing card with the towel checked and the water bottle unchecked. Existing drafts, saved records and the v27 microphone path remain in place.

For local agents run `python3 -B /opt/voice/widgets.py --mcp` as the regular user over stdio. Clients can list templates, show a card or render Markdown. This server does not start a network listener. The public image also includes the standalone MCP launcher and template setup helper. See the [template guide](https://github.com/hooperalex/thomos-updates/blob/main/TEMPLATES.md) for setup and the hosted editor.

An installed system using the public signed feed can update in place while idle. USB-only sessions use the app shipped on the stick. To upgrade a stick, save anything you need first and flash the v28 image. Flashing erases the selected USB.
