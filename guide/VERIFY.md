# Verify the public download and source

[USB walkthrough](../USB-START.md) · [Developer guide](README.md) · [Template setup](../TEMPLATES.md)

## What was checked

The [v28 image](https://github.com/hooperalex/thomos-updates/releases/tag/v28) is **1,626,341,376 bytes**. The SHA-256 of the tested image is given below.

```text
afd198c035d2a7d9132d90473b49a5f989673d8ea858e674e66056d27f0c81b1
```

The v28 release image was attached as USB mass storage to an x86-64 QEMU machine with UEFI, 3,584 MiB RAM, four virtual CPUs, a temporary write overlay and no internal disk. Both trials used the default live session.

| Trial | Observed result |
| --- | --- |
| No network adapter | [Startup choices](start.png), then [Wi-Fi setup with Ethernet fallback](wifi.png) |
| Virtual Ethernet | [Connect OpenAI](connect.png) with an empty key field |
| Browser preview | Four sample interactions and the six-step setup flow in Chromium at phone and desktop widths |
| Screen builder | Four layouts, edit, reorder, export and validate a downloaded file |
| MCP | Local stdio handshake, tool discovery, structured card result and rendered email in a browser test host |

This check stopped before entering a paid key. It did not flash a physical drive, modify an internal disk, test a real microphone or complete a billed voice call. Virtual Ethernet does not establish support for a particular Wi-Fi card. The MCP protocol and editor tests used the matching source checkout. The MCP launcher extracted from the finished USB filesystem also returned a packing card with the expected checked and unchecked rows. The editor is hosted separately.

### Updating an installed system

The v27 verifier was run against the v28 release in a disposable Debian environment. The v27 public key verified the exact release bytes. A modified payload failed verification. A simulated failure restored v27 and its files. A simulated healthy restart committed v28. The upgraded widgets module then listed the MCP tools. Restart and health responses were simulated, so this exercise cannot confirm a specific computer received the release.

An installed computer on the public signed feed can request an update through Jack or Jill. Save browser work before restarting. The app waits for idle time. Confirm **v28** in the lower-right corner. A USB-only session needs a newly flashed image to start at v28 each time.

## Physical USB acceptance checklist

Use a spare USB, a compatible PC and the [illustrated instructions](../USB-START.md). Never write an image to the disk holding your usual OS.

- [ ] Etcher finishes validation and the PC lists the USB as a UEFI target.
- [ ] Enter starts the temporary session without asking for an internal disk.
- [ ] The network connects and the empty key form appears.
- [ ] An adult provides a valid billed key privately and completes the assistant, name, city and optional camera steps.
- [ ] The selected wake phrase chimes. A spoken question produces audible speech and a visible card. Hang up returns home.
- [ ] Shutdown completes. With the stick removed the usual system starts. With the stick reinserted a new live session starts.

If a step fails, include the PC model, release, step and error wording in a [bug report](https://github.com/hooperalex/thomos-updates/issues/new?template=bug.md). Omit keys, personal images and recordings.

## Developer checks

From the root of a clean source checkout with Python 3.11 or newer, run the following. No paid account is needed.

```sh
python3 -B demo/build.py
python3 -B guide/build_reference.py
python3 -B tests/test_templates.py
python3 -B tests/check_docs.py
python3 -B src/template_setup.py check templates/reading.json
cd src
python3 -B worker-test.py
python3 -B draft-test.py
python3 -B update-test.py
```

The synthetic wake test also requires NumPy and a WebRTC VAD binding. With uv installed, from src run `uv run --python 3.13 --with numpy --with webrtcvad-wheels python -B wake27-test.py`. This checks signal handling rather than microphone hardware.

To test the site locally, return to the repository root and run `python3 -m http.server 8000 --bind 127.0.0.1 --directory docs`. Open [the demo](http://127.0.0.1:8000/), [the editor](http://127.0.0.1:8000/create.html) and [the map](http://127.0.0.1:8000/code.html). Stop the server with Ctrl+C. Use sample values only.
