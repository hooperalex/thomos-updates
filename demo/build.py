"""Rebuild the standalone preview after changing src/home.html or the demo."""
from pathlib import Path
import base64
root=Path(__file__).resolve().parents[1]
html=(root/'src/home.html').read_bytes()
template=(root/'demo/template.html').read_text(encoding='utf8')
assert template.count('HOME_BASE64')==1
(root/'Open display demo.html').write_text(template.replace('HOME_BASE64',base64.b64encode(html).decode()),encoding='utf8')

# Publish only the guided preview in the GitHub Pages directory.
start=(root/'demo/start.html').read_text(encoding='utf8')
bridge=template[template.index('const original=new TextDecoder'):template.index('requestAnimationFrame(mount)\n</script>')]
(root/'docs').mkdir(exist_ok=True)
(root/'docs/index.html').write_text(start+bridge.replace('HOME_BASE64',base64.b64encode(html).decode())+'route()\n</script></html>\n',encoding='utf8')
