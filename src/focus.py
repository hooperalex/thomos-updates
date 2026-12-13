"""Keep Playwright from making hidden Chromium pages report themselves visible."""
from pathlib import Path

bundle = Path('/opt/voice/playwright/lib/coreBundle.js')
source = bundle.read_text()
old = 'if (this._isMainFrame())\n            promises2.push(this._client.send("Emulation.setFocusEmulationEnabled", { enabled: true }));'
new = old.replace('if (this.', 'if (!skipDefaultOverrides && this.')
if old in source:
    assert source.count(old) == 1
    bundle.write_text(source.replace(old,new))
elif new not in source:
    raise RuntimeError('Check focus handling in this Playwright version.')
