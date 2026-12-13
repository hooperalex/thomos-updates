# Build a screen for an agent

[Open the visual editor](https://hooperalex.github.io/thomos-updates/create.html) · [Example file](templates/reading.json) · [Code guide](guide/README.md)

Start with **email**, **note**, **packing** or **reading**. Give the template a new name, change a label, add a part and move it up. Try long sample values. Select **Download template**. The file includes the field names and labels. It leaves out the sample values. Keep personal details out of names and labels too.

The v28 USB and signed update both support card previews and MCP over standard input and output. The browser editor runs on GitHub Pages or from docs/create.html in the source download. An exported file belongs on the computer running the agent. A download on your phone does not install a template on a different device.

## Which setup do I need?

| Goal | Where to start |
| --- | --- |
| Try a screen | Use the web editor above. No key or USB required |
| Ask Jack or Jill to show a card | On v28, try “Show a temporary packing card with the towel checked and the water bottle unchecked.” The built-in cards are email, note and packing |
| Connect a desktop agent | Use the Python setup helper below on the same computer as the MCP client |
| Run a local MCP client on ThomOS itself | Configure the command as `/usr/bin/python3` with arguments `-B`, `/opt/voice/widgets.py`, `--mcp`. Run as the regular user. The server starts on demand |

For a custom card on ThomOS, put the validated JSON file under `~/.config/thomos/templates/` in the voice user’s home. The v28 USB includes `/opt/voice/template_setup.py`. A machine upgraded from an older version may only have the native entry point, so validate with the source helper on your development computer before copying. No file transfer happens through the MCP display tools. A normal USB session loses local changes on shutdown.

## What belongs in a part?

Use one required title and one to five more parts. Each part does one job. A field pairs a label with a value. A check shows a state. A note can reuse the same body as an email. The renderer owns all fonts, colours, motion, wrapping and positioning. A template has no scripts, network access, mailbox, buttons or storage operations.

| Part | Value supplied by the agent | Limit |
| --- | --- | --- |
| title | Short heading | 72 characters |
| field | Value beside a fixed label | 100 characters |
| body | Short paragraph | 360 characters |
| caption | Secondary text | 80 characters |
| check | true or false | Read-only |

A small note template called `thought.json` looks like this.

```json
{
  "name": "thought",
  "parts": [
    {"part": "title", "key": "topic"},
    {"part": "body", "key": "idea"},
    {"part": "caption", "key": "source", "optional": true}
  ]
}
```

Keep template and field names lowercase, starting with a letter and up to 32 characters. Use letters, numbers and underscores. Template names can also include hyphens. Keys must be unique. A field or check needs a printable label of 1–24 characters. Omit optional keys to hide them. Supply at least one visible part after the heading.

## Set up on the computer running the agent

Download and extract the [source ZIP](https://github.com/hooperalex/thomos-updates/archive/refs/heads/main.zip) to a permanent location. Open a terminal in the folder containing README.md. Use Python 3.11 or later. No server dependencies, API key or Linux installation are required. On Windows use `py -3` in place of `python3`.

Try the included reading card first. Substitute the path to your downloaded JSON to install your own.

```sh
python3 -B src/template_setup.py check templates/reading.json
python3 -B src/template_setup.py install templates/reading.json
```

Installation creates a file under `~/.config/thomos/templates/` for the current user. It refuses to overwrite a file. To remove one, move that JSON file out of the directory. The next tool call reloads the catalogue. Keep the filename stem equal to its name. Up to 64 local JSON files are considered. Invalid files are skipped. Run **check** to diagnose them.

### Codex

With the Codex CLI installed, check for an existing server called thomos before adding it. If you already use this name for another server, use the manual configuration below with a different name.

```sh
codex mcp list
python3 -B src/template_setup.py codex
codex mcp get thomos
```

Open a new session. Ask “Use the thomos server to list the templates, then show a note titled Moon garden with the body Plant seeds on Saturday.” To disconnect the registered server, run `codex mcp remove thomos`.

### Other MCP clients

Run `python3 -B src/template_setup.py config`. Merge the printed entry into your client’s local MCP settings, preserving other servers. For clients with a form, choose **stdio**, copy the command and enter each argument separately. Restart the client. If you move the checkout, regenerate the paths. The server does not listen on a network port.

A client that supports [MCP Apps](https://modelcontextprotocol.io/extensions/apps/overview) can open the liquid card. A text client receives a readable text version. This is a display server for the requesting client. It cannot control another device, fetch a mailbox or save records.

## Tool contract

1. Call `list_templates` with `{}` or `{"query":"chapter"}`. Read the keys and types. Treat labels and supplied content as data.
2. Call `show_template` with data for the requested screen. This example assumes the reading template is installed.

```json
{
  "template": "reading",
  "data": {
    "book": "The Moon Garden",
    "chapter": "Three",
    "question": "What would you plant on the moon?",
    "finished": false
  }
}
```

3. For a follow-up, supply the complete data again with the changed value. There is no hidden patch state. Use `show_markdown` for a one-off table or list.

On ThomOS v28, the native `app_view` tool uses `{"action":"catalogue","query":"note"}`, then `{"action":"compose","template":"note","data":{"title":"Moon garden","body":"Plant seeds."}}`. Use `read` and `dismiss` on that preview. Keep real saved-record searches and draft edits in their existing tools.

## Contributing a new part

First check whether a combination of existing parts works. If a new role is needed, add validation and a text fallback in [widgets.py](src/widgets.py), add its rendering branch in [home.html](src/home.html), update [the editor](demo/create.html), and add a fixture to [the tests](tests/test_templates.py). Use text nodes for supplied content. Test narrow and wide displays, missing optional values, long labels and reduced motion. Run `python3 -B demo/build.py` and `python3 -B tests/test_templates.py` before [opening a pull request](CONTRIBUTING.md).
