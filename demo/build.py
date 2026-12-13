"""Rebuild the standalone preview after changing src/home.html or the demo."""
from pathlib import Path
import base64
root=Path(__file__).resolve().parents[1]
html=(root/'src/home.html').read_bytes()
template=(root/'demo/template.html').read_text(encoding='utf8')
assert template.count('HOME_BASE64')==1
(root/'Open display demo.html').write_text(template.replace('HOME_BASE64',base64.b64encode(html).decode()),encoding='utf8')
