# ThomOS

**A desktop that takes the shape of your words.**

![A liquid heart becomes 26, a beach checklist updates and a train timetable appears](demo/thomos.gif)

*The v27 display running with sample data.*

Say **“Hey Jill”** and wait for the chime. **“What’s the temperature? Make me a packing list for the beach.”** As you pack, say **“Tick off the water bottle.”** Then ask for train times. The desktop changes with the conversation.

ThomOS is a voice-first Linux desktop for 64-bit Intel and AMD PCs. Boot it from a spare USB, explore websites, draw charts or build a small app by talking.

**[Download the v27 USB image](https://github.com/hooperalex/thomos-updates/releases/download/v27/ThomOS-v27-x86_64-UEFI.img)** · **[Make a bootable USB](USB-START.md)** · [Release notes and checksum](https://github.com/hooperalex/thomos-updates/releases/tag/v27)

You’ll need a spare 4 GB or larger USB stick, 64-bit UEFI with Secure Boot off, internet and your own billed OpenAI API key for voice. Flashing erases the selected stick. To explore the visuals for free, start with the demo below.

## Try the display

[Download the standalone demo](https://raw.githubusercontent.com/hooperalex/thomos-updates/main/Open%20display%20demo.html) and open the saved HTML file in Chrome or Edge. If the link displays markup, use **Save As** with an `.html` extension. Alternatively, [download the repository](https://github.com/hooperalex/thomos-updates/archive/refs/heads/main.zip), extract it and open **Open display demo.html**.

Choose **Number** and change 26 to 42. Watch the `cards` field change alongside the liquid digits. Then try **Heart** and **Table** to see the same surface respond to two different kinds of message.

![The interactive ThomOS display lab with a liquid heart and its JSON message](demo/preview.png)

The demo uses the v27 home renderer with simulated inputs. It works offline without an account, microphone, camera or Linux installation. It shows the home surface only. Voice recognition, browser automation and operating system actions require the full runtime.

## Follow a spoken word to the screen

Suppose Jill says “It’s 26 degrees.” The audio can reach the computer well before the listener hears “26”. Drawing the number immediately would give away the answer. ThomOS uses the speaker playback position to decide when to release each cue.

1. **Queue the audio and words.** [The audio receiver](src/agent.py#L2465) passes PCM samples to `Visuals.audio` and transcript fragments to `Visuals.hear`. They can arrive separately.
2. **Wait for playback.** [The playback loop](src/agent.py#L2989) calls [`Visuals.advance`](src/companion.py#L399). It estimates when each word is due, dispatches the fragment and matches it against recent text. This is approximate synchronization, especially when a transcript has no timestamp.
3. **Choose a representation.** [Numeric cues](src/companion.py#L148) use a leading `#`. [The word callback](src/agent.py#L3222) also updates slides, camera framing, mood and window commands. A scene or an open widget can take priority over a single icon.
4. **Publish a snapshot.** [`visual_state()`](src/agent.py#L51) combines the current cue, audio level, form, scene and workspace. [The local service](src/agent.py#L384) exposes this as `GET /visual` on port 8090.
5. **Render between messages.** [`update()`](src/home.html#L1075) reads snapshots. [`draw()`](src/home.html#L1289) animates the liquid independently between reads. The [browser overlay](src/indicator.js#L670) reuses the home script for the smaller orb when a website fills the screen.

A minimal example of the message behind the number looks like this.

```json
{
  "state": "talk",
  "level": 0.58,
  "cards": [{ "icon": "#26" }],
  "orbMotion": "center"
}
```

## Where to make a change

| Goal | Start here |
| --- | --- |
| Adjust how a word becomes a shape | [Speech cues](src/companion.py#L288), [word vocabulary](src/word_shapes.py), [saved outlines](src/shape_dictionary.py) |
| Change the liquid movement | [144 surface points and their velocities](src/home.html#L1238), [interior lighting](src/home.html#L400), [motion paths](src/home.html#L1176) |
| Show digits or explicit shapes | [Digit tracing](src/home.html#L287), [timed shapes](src/home.html#L598), [media commands](src/media.py#L195) |
| Add a table, email view or task | [Forms and Markdown](src/forms.py), [record templates](src/widgets.py), [sheet renderer](src/home.html#L795) |
| Control a presentation or chart | [Slide deck and director](src/slides.py), [chart data](src/charts.py), [chart view](src/chart.html) |
| Position, zoom or scroll pages | [Window state](src/windows.py), [panel layout](src/indicator.js#L829), [browser actions](src/panel_browser.py) |
| Trace microphone activity | [Local wake detection](src/wake.py), [input processing](src/health.py#L255), [capture loop](src/agent.py#L1504) |
| Inspect the desktop and update process | [Kiosk launcher](src/kiosk), [signed updater](src/release.py), [fleet dashboard](src/fleet/dashboard.html) |

## Edit and test

Change [the original home page](src/home.html) or [the demo controls](demo/template.html), then rebuild the single-file preview from the repository root.

```sh
python3 demo/build.py
```

Reload the saved HTML. If a cue looks wrong, compare its JSON with the sample above. If it appears on Home but fails over a website, check the embedded branch in `draw()` and [the overlay bridge](src/indicator.js#L673). The bridge extracts the first script from the home page, so keep its boundaries intact.

## System source and builds

The [source directory](src/) includes the Python agent, browser renderer, application modules, offline assets, tests, Debian setup scripts and [live USB build scripts](src/live-build/). The [v27 release](https://github.com/hooperalex/thomos-updates/releases/tag/v27) includes the bootable USB image and a signed application update for installed devices. The repository snapshot includes additional files used to build and run the system.

To check the package manifest and produce an application archive without installing anything, use a clean checkout and a new output filename.

```sh
cd src
python3 -B pilot-check.py dry-run
bash pilot-install package voice-pilot.tar.gz
sha256sum voice-pilot.tar.gz > voice-pilot.tar.gz.sha256
```

The dry run also checks the host and can report a Debian requirement on other platforms. [The system installer](src/pilot-install) changes accounts and services. The [image builder](src/live-build/build) expects a disposable Debian 13 x86-64 build machine with root privileges. Read the scripts before using them. The offline preview needs neither step.

## Credentials and privacy

Use your own API key for live voice. Keep credentials, enrolled device images, account sessions, private signing keys, camera data and call history out of Git. The bundled [public verification key](src/voice-release.pem) verifies signed releases. It cannot sign an update. Independent deployments should configure their own release URL, verification key and private reporting destinations before enrollment.

On a configured device the runtime can retain calls and local history. The v27 camera does not gate the wake phrase. Older setup notes under `src/` describe earlier pilot behavior. See [the release notes](src/Live-upgrade.md) for the changes and [third-party asset notices](src/assets/LICENSES.txt) for bundled artwork and libraries.
