import re, subprocess, base64
from pathlib import Path
import sys
root=Path('.')
out=Path(sys.argv[1])
tag=sys.argv[2]
base='https://github.com/hooperalex/thomos-updates/blob/'+tag+'/'
files=['USB-START.md','TEMPLATES.md','guide/README.md','guide/VERIFY.md','guide/FILES.md','CONTRIBUTING.md','guide/Releases.md']
names=['Portable USB','Templates & MCP','Architecture','Testing','File reference','Contributing','Publishing docs']
def link(m):
 path=m[1]
 if path.startswith('https://raw.githubusercontent.com/hooperalex/thomos-updates/main/guide/'):
  path='guide/'+path.split('/')[-1]
 if path.startswith(('https:','http:','#')):return m[0]
 import posixpath
 path=posixpath.normpath(str(Path(f).parent/path)) if not path.startswith('guide/') or not f.startswith('guide/') else path
 if path in files:return '](#page'+str(files.index(path))+')'
 if path.endswith('.png'):
  return '](data:image/png;base64,'+base64.b64encode((root/path).read_bytes()).decode()+')'
 return ']('+base+path+')'
book='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ThomOS '''+tag+''' handbook</title><style>
body{background:#061019;color:#e7f1fa;font:17px/1.6 system-ui;max-width:850px;margin:auto;padding:4vw;overflow-wrap:anywhere}a{color:#70efdc}nav{display:flex;gap:14px;flex-wrap:wrap}h1,h2,h3{line-height:1.2;letter-spacing:-.03em}h2{margin-top:2em}section{border-top:1px solid #466377;margin-top:36px;padding-top:15px}img{max-width:100%;border-radius:15px}table{border-collapse:collapse}td,th{border:1px solid #375264;padding:8px;text-align:left}pre{padding:14px;border-radius:10px;background:#122734;white-space:pre-wrap}code{font-size:.9em}summary{cursor:pointer}strong{color:#fff} @media print{body,a,strong{background:white;color:black}section{break-before:page}pre{background:#eee}}
</style><header id="top"><b>ThomOS · '''+tag+''' handbook</b><p>Keep this file open while you set up your PC. Instructions and pictures work offline. Downloads, source links and live voice need internet.</p><nav>'''
for i,name in enumerate(names):book+=f'<a href="#page{i}">{name}</a>'
book+='</nav></header>'
for i,f in enumerate(files):
 text=(root/f).read_text()
 text=re.sub(r'\]\(([^)]+)\)',link,text)
 text=re.sub(r'```mermaid.*?```','[View the system diagram on GitHub]('+base+'guide/README.md#system-boundaries)',text,flags=re.S)
 html=subprocess.check_output(['pandoc','-f','gfm','-t','html5','--wrap=none'],input=text.encode()).decode()
 book+=f'<section id="page{i}"><a href="#top">↑ Contents</a>'+html+'</section>'
assert book.count('data:image/png')>=3
(out/f'ThomOS-{tag}-Handbook.html').write_text(book+'</html>')
