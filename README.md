# ThomOS

**I wanted my two sons to have a computer that takes the shape of their words.**

**[Try ThomOS in your browser](https://hooperalex.github.io/thomos-updates/)** · **[Set up live voice on a PC](https://hooperalex.github.io/thomos-updates/#setup)** · **[ThomOS Wiki](https://github.com/hooperalex/thomos-updates/wiki)**

The free preview uses sample answers. Tap a question on a phone or computer. No download, microphone or account needed. Talking to Jack or Jill requires the USB setup and paid API access.

I work in AI at a big tech company. With a few weeks of paternity leave, I wanted to put those skills to work on something for my boys. What would their first experience of AI look like if they could talk to the computer, watch it change shape and play with the answer?

I kept coming back to *Flubber*. Give the screen a little of that blue-green bounce, add a hint of [Weebo](https://d23.com/a-to-z/flubber-film/), the flying robot with a personality of her own, and see how much of the usual desktop I could take away.

![ThomOS changes from a liquid heart to 26, checks off a beach packing list and brings up train times](demo/thomos.gif)

*Ten seconds with the real v28 display and sample data.*

[Join in](#join-in) · [USB downloads](#boot-from-usb) · [Offline display lab](#try-the-display)

## Build with ThomOS

[Make your own screen](https://hooperalex.github.io/thomos-updates/create.html) · [Connect an MCP client](TEMPLATES.md) · [Explore the code](https://hooperalex.github.io/thomos-updates/code.html) · [Read the developer guide](guide/README.md)

<!-- release:start -->
**[Latest app · v28](https://github.com/hooperalex/thomos-updates/releases/tag/v28)** · **[USB · v28](https://github.com/hooperalex/thomos-updates/releases/tag/v28)**

- Build a layout by combining a title, fields, text, captions and read-only checkboxes. ThomOS handles the colour, movement and spacing.
- Start with an email, note, packing list or reading card in the editor. Download just the layout, without your sample values.
- Ask an agent to find and display a template. The same screen works through the native app and a local MCP server. Text-only clients get a readable fallback.

On an installed PC, save your work and ask Jack or Jill to check for updates. Leave the computer online and idle. After the restart, look for **v28** beside ThomOS.
<!-- release:end -->

## One surface, many shapes

Imagine getting ready for the beach. You say **“Hey Jill”**, wait for the chime and ask **“How warm is it?”** The little blob becomes **26**. Ask what to pack and it becomes a checklist. **“We’ve got the water bottle.”** A tick appears. Ask when the train leaves and the same space fills with a timetable.

That’s the design idea behind ThomOS. Jack and Jill have a small kit of reusable parts, including shapes, lists, tables and charts. The assistant sends the data and picks a layout. The computer draws it locally. That keeps the screen simple and cuts the work needed to show an answer while the conversation is still going.

## The swarm

My enterprise brain kicked in here. If one computer struggles with its camera and finds a fix, why should every other family have to discover it again?

I want every installation to be able to teach the others. I call that the **swarm**. The first piece is working in the private pilot. An enrolled machine can spot a recurring problem, try a limited local adjustment and send a proposed change back for review. Once a maintainer reproduces the problem and tests the fix, a signed app update can carry it to other machines.

Today, releases still come from one place. The public USB can receive signed app updates once installed. It comes without the private pilot credentials, so sharing an improvement starts here on GitHub.

## Join in

What would make a kid light up the first time they talk to a computer? [Pitch a new interaction](https://github.com/hooperalex/thomos-updates/issues/new?template=idea.md), [report something that went wrong](https://github.com/hooperalex/thomos-updates/issues/new?template=bug.md) or [build a small change](CONTRIBUTING.md). You can try the display and contribute without an API key or a spare PC.

## Boot from USB

**[Follow the illustrated USB guide](USB-START.md)**. To try it without installing, choose **Run from USB**. Your session is temporary. Keep the stick plugged in until shutdown.

ThomOS is an experimental voice-first Linux desktop for 64-bit Intel and AMD PCs.


**[Download the v28 USB image](https://github.com/hooperalex/thomos-updates/releases/download/v28/ThomOS-v28-x86_64-UEFI.img)** · **[Make a bootable USB](USB-START.md)** · [Release notes and checksum](https://github.com/hooperalex/thomos-updates/releases/tag/v28)

You’ll need a spare 4 GB or larger USB stick, 64-bit UEFI with Secure Boot off, internet and your own billed OpenAI API key for voice. Flashing erases the selected stick. For family testing, use it with an adult. Live voice sends audio to OpenAI, and the system can save calls locally. The offline demo uses sample data.

## Try the display

[Download the standalone demo](https://raw.githubusercontent.com/hooperalex/thomos-updates/main/Open%20display%20demo.html) and open the saved HTML file in Chrome or Edge. If the link displays markup, use **Save As** with an `.html` extension. Alternatively, [download the repository](https://github.com/hooperalex/thomos-updates/archive/refs/heads/main.zip), extract it and open **Open display demo.html**.

Choose **Number** and change 26 to 42. Watch the `cards` field change alongside the liquid digits. Then try **Heart** and **Table** to see the same surface respond to two different kinds of message.

![The interactive ThomOS display lab with a liquid heart and its JSON message](demo/preview.png)

The demo uses the shared home renderer with simulated inputs. It works offline without an account, microphone, camera or Linux installation. It shows the home surface only. Voice recognition, browser automation and operating system actions require the full runtime.

## Follow a spoken word to the screen

Suppose Jill says “It’s 26 degrees.” The audio can reach the computer well before the listener hears “26”. Drawing the number immediately would give away the answer. ThomOS uses the speaker playback position to decide when to release each cue.

1. **Queue the audio and words.** [The audio receiver](src/agent.py#L2465) passes PCM samples to `Visuals.audio` and transcript fragments to `Visuals.hear`. They can arrive separately.
2. **Wait for playback.** [The playback loop](src/agent.py#L2989) calls [`Visuals.advance`](src/companion.py#L399). It estimates when each word is due, dispatches the fragment and matches it against recent text. This is approximate synchronization, especially when a transcript has no timestamp.
3. **Choose a representation.** [Numeric cues](src/companion.py#L148) use a leading `#`. [The word callback](src/agent.py#L3222) also updates slides, camera framing, mood and window commands. A scene or an open widget can take priority over a single icon.
4. **Publish a snapshot.** [`visual_state()`](src/agent.py#L51) combines the current cue, audio level, form, scene and workspace. [The local service](src/agent.py#L384) exposes this as `GET /visual` on port 8090.
5. **Render between messages.** [`update()`](src/home.html#L1107) reads snapshots. [`draw()`](src/home.html#L1321) animates the liquid independently between reads. The [browser overlay](src/indicator.js#L670) reuses the home script for the smaller orb when a website fills the screen.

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
| Change the liquid movement | [144 surface points and their velocities](src/home.html#L1270), [interior lighting](src/home.html#L405), [motion paths](src/home.html#L1208) |
| Show digits or explicit shapes | [Digit tracing](src/home.html#L292), [timed shapes](src/home.html#L603), [media commands](src/media.py#L195) |
| Add a table, email view or task | [Forms and Markdown](src/forms.py), [record templates](src/widgets.py), [sheet renderer](src/home.html#L827) |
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

The [source directory](src/) includes the Python agent, browser renderer, application modules, offline assets, tests, Debian setup scripts and [live USB build scripts](src/live-build/). See the [release history](https://github.com/hooperalex/thomos-updates/releases) for signed app updates and bootable images. The repository snapshot includes additional files used to build and run the system.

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

On a configured device the runtime can retain calls and local history. The camera does not gate the wake phrase. Older setup notes under `src/` describe earlier pilot behavior. See [the release notes](src/Live-upgrade.md) for the changes and [third-party asset notices](src/assets/LICENSES.txt) for bundled artwork and libraries.
