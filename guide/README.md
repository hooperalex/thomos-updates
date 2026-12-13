# How ThomOS works

[Start from USB](../USB-START.md) · [Interactive code explorer](https://hooperalex.github.io/thomos-updates/code.html) · [File reference](FILES.md) · [Build a template](../TEMPLATES.md) · [Verification](VERIFY.md)

ThomOS gives an agent a dedicated Linux computer. Jack or Jill receives audio, coordinates local tools and background work, and controls a shared display. The desktop is a kiosk browser. The assistant, storage, hardware bridges and updater run outside it.

## Which version am I reading?

<!-- release:start -->
**[Latest app · v28](https://github.com/hooperalex/thomos-updates/releases/tag/v28)** · **[USB · v28](https://github.com/hooperalex/thomos-updates/releases/tag/v28)** · [Offline handbook](https://github.com/hooperalex/thomos-updates/releases/download/v28/ThomOS-v28-Handbook.html)

On an installed PC, save your work and ask Jack or Jill to check for updates. Leave the computer online and idle. After the restart, look for **v28** beside ThomOS.

USB SHA-256

`afd198c035d2a7d9132d90473b49a5f989673d8ea858e674e66056d27f0c81b1`
<!-- release:end -->

| Surface | What it runs |
| --- | --- |
| [Public USB](https://github.com/hooperalex/thomos-updates/releases/tag/v28) | The live image with the setup wizard, native template cards and stdio MCP server |
| [Free preview](https://hooperalex.github.io/thomos-updates/) | Browser renderer with simulated data. No live calls or device access |
| [Template editor](https://hooperalex.github.io/thomos-updates/create.html) and main branch | Browser-based layout editor, reusable parts and the source for v28 |
| Installed device | Its installed app version plus any approved, signed updates. A commit to main does not upgrade the device |

The source graph is pinned to [f023137](https://github.com/hooperalex/thomos-updates/tree/f02313717ca60c16553fdba428f349b6c3e51506). The v28 map includes the [template regression tests](../tests/test_templates.py) and the shared MCP server in widgets.py. The guides and generated files are maintained separately. Some paths retain the names Jarvis and VoiceLab for compatibility. Treat earlier pilot notes in src as historical where they differ from the public guide.

## System boundaries

```mermaid
flowchart TD
    USB[UEFI USB or installed Debian] --> K[Kiosk and local services]
    K --> H[Chromium home display]
    K --> A[Python agent]
    H -->|local requests| A
    A -->|visual state| H
    M[Microphone] --> W[Local wake detection]
    W --> A
    A <-->|call audio and events| R[OpenAI Realtime]
    A --> P[Speaker and playback clock]
    P --> V[Timed visual cues]
    V --> H
    A --> T[Native tools and Codex worker]
    T --> D[Local records and project files]
    T --> B[Browser windows and app preview]
    A --> J[Journal and post-call review]
    J -. enrolled devices .-> Q[Private proposal review]
    Q -. reviewed changes .-> S[Signed application release]
    S --> K
    C[MCP client] <-->|stdio| O[Standalone display server]
    O --> F[Shared card renderer]
    H --> F
```

## 1. From power-on to the first call

1. [GRUB](../src/live-build/grub.cfg) locates the JARVISLIVE volume and loads the kernel and initramfs. The normal USB session uses a temporary overlay. [thomos-start](../src/thomos-start) offers a short choice between running, installing and repairing. [internal-install.py](../src/internal-install.py) checks the boot medium, destination, disk layout and install mode before copying system files. It uses the immutable system image, so do not expect a configured live session to transfer automatically.
2. [kiosk](../src/kiosk) starts audio services, a site preview on loopback port 8080 and a supervised agent process. [agent.py](../src/agent.py) serves the home interface and controls on loopback port 8090. A page reload, agent restart and OS reboot affect different state.
3. [onboarding.py](../src/onboarding.py) checks connectivity and key status. [setup.html](../src/setup.html) presents Wi-Fi, API key, assistant, first name, city and optional camera prompts. [wifi_bridge.py](../src/wifi_bridge.py) and [wifi_drivers.py](../src/wifi_drivers.py) bridge network operations and hardware diagnosis. [live-console](../src/live-console) provides recovery even when speech is unavailable.
4. [wake.py](../src/wake.py) handles local detection. The audio path introduced in v27 captures at 24 kHz and converts for the wake detector. A recognised face is not required. A tap on the wake phrase gives a second entry point. Follow `run → call → conversation → live_session` in [agent.py](../src/agent.py) for the session lifecycle.

## 2. From a sentence to pixels

Follow [live_session](../src/agent.py#L2271) for the concurrent audio, event and tool paths. Output audio can arrive before playback. [PlaybackClock and BargeIn](../src/agent.py#L2116) track progress and interruption. [Visuals](../src/companion.py) queues speech cues and advances them against playback. For a timing problem compare the received audio, playback position, cue and displayed snapshot separately.

[visual_state](../src/agent.py#L51) combines the current form, cards, workspace, scene and activity. The browser reads `/visual`. [update](../src/home.html#L1107) applies snapshots, [present](../src/home.html#L799) builds the current sheet, [sizeForm](../src/home.html#L911) fits it, and [draw](../src/home.html#L1321) animates between updates. The embedded view uses [indicator.js](../src/indicator.js). Test both views. A successful tool call can still leave a badly fitted card.

| Goal | Code path |
| --- | --- |
| Change how a word looks | [Vocabulary](../src/word_shapes.py) → [shape dictionary](../src/shape_dictionary.py) → [home renderer](../src/home.html) |
| Display saved records | [records.py](../src/records.py) → [widgets.py](../src/widgets.py) → app_display → confirm_form |
| Edit a temporary email draft | [forms.py](../src/forms.py) → liquid_display. Draft edits preserve other fields. They do not send mail |
| Show a reusable screen | [widgets.compose](../src/widgets.py#L79) → form with typed rows → shared renderer. See [the template contract](../TEMPLATES.md) |
| Draw a chart or scene | [charts.py](../src/charts.py), [chart.html](../src/chart.html), [slides.py](../src/slides.py), [media.py](../src/media.py) |
| Adjust a crowded layout | [layout_memory.py](../src/layout_memory.py), fit feedback in confirm_form and the CSS in home.html |

## 3. Agent work, tools and context

[Codex](../src/agent.py#L1003) handles delegated jobs and the worker protocol. Tool descriptions, dispatch and spoken capability summaries must agree. Check the tool definition, backend registration, routing branch, execution result and visible receipt when adding a tool. Use [worker-test.py](../src/worker-test.py) to check routing assumptions.

[windows.py](../src/windows.py) manages visible windows. [panel_browser.py](../src/panel_browser.py) handles page interaction. [lab.py](../src/lab.py) and the preview endpoints surface app observations. The workspace under the voice user’s project directory is distinct from the signed application files. A generated site being written, a browser loading it and an agent receiving feedback are separate steps.

[events.py](../src/events.py) checks local inputs and due work. [agent.py](../src/agent.py) differentiates a live call from silent work. [reflection.py](../src/reflection.py) handles review, usage accounting and background planning. Worker sign-in and Realtime API access are separate. A local wake check or display redraw does not itself start a paid voice session.

## 4. State, privacy and capabilities

Paths below are relative to the runtime user unless absolute. Treat the user profile as private. Installed storage can persist across calls. The default live USB session is temporary.

| Data | Owner and location | Handling |
| --- | --- | --- |
| Call chronology and reviews | [journal.py](../src/journal.py), `~/.jarvis-history/events.sqlite` | Search by session, task or page. History, transcripts and recordings may contain personal material |
| Saved items and tasks | [records.py](../src/records.py), `~/.jarvis-history/todos.sqlite` | Stable IDs distinguish a record from its current row number |
| Inbox and notifications | [events.py](../src/events.py), `~/.jarvis-events/` | Local event sources can contain private content |
| Camera and profiles | [faces.py](../src/faces.py), `~/.jarvis-faces/profiles.json` | Camera access and identification depend on device and configuration. Treat face data as sensitive |
| Logins and API access | [vault.py](../src/vault.py), [test_key.py](../src/test_key.py) | The login vault and API-key files have different protections. Never publish a configured image |
| Layout definitions | [widgets.py](../src/widgets.py), `~/.config/thomos/templates/` | Local JSON files contain roles, keys and labels. Keep sample personal data out of the file |

Live conversations send audio to OpenAI. Camera or screen tools can provide images. Call reviews and workers may send context to external services. Local storage does not imply local-only processing. The public download has no bundled pilot reporting credential. Check which integrations are enabled before using personal data. Never include raw call logs, profile data, keys or a configured disk image in public issues.

## 5. Updates and feedback

[release.py](../src/release.py) creates the installed timer, checks eligibility, verifies the signed envelope and allowed files, applies the app update, checks health and handles recovery. Its timer tick and remote fetch interval are different. [thomos-updates.timer](../src/thomos-updates.timer) and [thomos-updates.service](../src/thomos-updates.service) handle separate system maintenance. Check the installed units and the version receipt on the actual device before diagnosing a delayed update.

Enrolled pilots can submit limited feedback to private infrastructure. [reflection.py](../src/reflection.py) generates candidates. [fleet-review.py](../src/fleet-review.py) and [fleet-admin.py](../src/fleet-admin.py) support review and deployment. The [fleet server](../src/fleet/server.py) and [dashboard](../src/fleet/dashboard.html) are operator tools. Public contributors can use [GitHub issues and pull requests](../CONTRIBUTING.md). A suggestion never gives a client permission to publish a signed change.

## 6. Make and verify a change

Start with [the offline checks](VERIFY.md). Use [the file reference](FILES.md) to find the owner and related tests. Run the smallest relevant test after reading it. Some scripts expect Debian, devices, model files or privileged access. Running every script in src on a personal computer risks changing the system.

For packaging, [pilot-check.py](../src/pilot-check.py) builds a manifest, [pilot-install](../src/pilot-install) packages it, [install.sh](../src/install.sh) installs the runtime, and [live-build](../src/live-build/) constructs Debian media. The builder expects a disposable x86-64 Debian 13 environment and root privileges. Paths under /srv and external package downloads are involved. The Mac [voice](../src/voice) helper assumes the original developer’s Lima and volume layout. Use the published image for ordinary setup. No bit-for-bit rebuild of the published USB is claimed.

## Maintaining this guide

The [UnderstandAnything map](../docs/knowledge-graph.json) contains a ten-step tour, layers, files and selected symbols. Imports and calls are inferred statically. Dynamic routing, generated code and hardware behavior need runtime checks. Refresh the graph after code changes, review the diff for sensitive data, then run `python3 -B guide/build_reference.py`. Keep the source revision in the guide aligned with the map. The editor and both previews are rebuilt separately with `python3 -B demo/build.py`.
