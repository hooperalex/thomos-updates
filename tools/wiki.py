import re,posixpath
from pathlib import Path
repo='https://github.com/hooperalex/thomos-updates'
wiki=repo+'/wiki/'
site='https://hooperalex.github.io/thomos-updates/'
import sys
docs=Path('.')
folder=Path(sys.argv[1])/'wiki'
folder.mkdir(exist_ok=True)
tag,usb,highlights=sys.argv[2:5]
mapping={'USB-START.md':'Portable-USB','TEMPLATES.md':'Templates-and-MCP','guide/README.md':'Architecture','guide/VERIFY.md':'Verification','guide/FILES.md':'Source-reference','CONTRIBUTING.md':'Contributing','guide/Releases.md':'Publishing-docs'}
def page(slug,text):
 (folder/(slug+'.md')).write_text(text.strip()+'\n')
def link(m):
 path=m[1]
 if path.startswith(('https://','http://','#')):return m[0]
 path=posixpath.normpath(str(Path(f).parent/path))
 if path in mapping:return ']('+wiki+mapping[path]+')'
 if path.endswith('.png'):return '](https://raw.githubusercontent.com/hooperalex/thomos-updates/'+tag+'/'+path+')'
 return ']('+repo+'/blob/'+tag+'/'+path+')'
for f,slug in mapping.items():
 text=re.sub(r'\]\(([^)]+)\)',link,(docs/f).read_text())
 if f=='guide/README.md':
  for i,title in [(2,'Liquid-display'),(4,'Privacy-and-memory'),(5,'Updates-and-feedback')]:
   body=text.split(f'## {i}. ')[1].split('\n## ')[0]
   page(title,body.partition('\n')[2])
 if f=='USB-START.md':
  page('Troubleshooting',text.split('## If something goes wrong')[1].split('## Optional permanent installation')[0]+'\n\n[Return to USB setup]('+wiki+'Portable-USB)')
 page(slug,text.partition('\n')[2])
page('Home',f"""## A computer for agents, built for two boys

ThomOS began as a paternity-leave project. Jack and Jill share a voice-first Linux desktop where a liquid shape can become a number, a checklist or a timetable as you talk.

**[Try the free preview]({site})** · **[Set up a PC]({wiki}Portable-USB)** · **[Get {tag}]({repo}/releases/tag/{tag})**

![ThomOS changing shape as a beach trip comes together](https://raw.githubusercontent.com/hooperalex/thomos-updates/{tag}/demo/thomos.gif)

## Latest app · {tag}

{highlights}

[USB image and instructions · {usb}]({wiki}Portable-USB) · [Full release notes]({repo}/releases/tag/{tag})

## Where would you like to start?

| I want to… | Open |
| --- | --- |
| Try the display on my phone | [Interactive preview]({site}) with sample answers |
| Talk to Jack or Jill | [Illustrated USB guide]({wiki}Portable-USB) or [guided setup]({site}#setup) |
| Fix a boot, sound or Wi-Fi problem | [Troubleshooting]({wiki}Troubleshooting) |
| Understand what ThomOS remembers | [Privacy and memory]({wiki}Privacy-and-memory) |
| Upgrade an existing computer | [Updates and feedback]({wiki}Updates-and-feedback) |
| Make a new screen | [Visual editor]({site}create.html) and [MCP instructions]({wiki}Templates-and-MCP) |
| Follow speech to the screen | [Liquid display]({wiki}Liquid-display) |
| Explore the software | [Architecture]({wiki}Architecture), [interactive map]({site}code.html) and [file reference]({wiki}Source-reference) |
| Test or improve ThomOS | [Verification]({wiki}Verification) and [contributing]({wiki}Contributing) |

The preview is free. For live voice you need a compatible PC, internet and your own billed API key. Normal USB sessions start fresh. [Save the illustrated handbook]({repo}/releases/download/{tag}/ThomOS-{tag}-Handbook.html) before restarting.
""")
page('_Sidebar','**[ThomOS · '+tag+']('+wiki+'Home)**\n\n'+'\n'.join('- ['+slug.replace('-',' ')+']('+wiki+slug+')' for slug in ['Portable-USB','Troubleshooting','Privacy-and-memory','Updates-and-feedback','Templates-and-MCP','Liquid-display','Architecture','Source-reference','Verification','Contributing','Publishing-docs']))
page('_Footer',f'[Try ThomOS]({site}) · [Latest release]({repo}/releases/latest) · [Report a problem]({repo}/issues/new/choose)')
for p in folder.glob('*.md'):
 for target in re.findall(r'\]\(([^)]+)\)',p.read_text()):
  if target.startswith(wiki):assert (folder/(target[len(wiki):]+'.md')).exists(),target
print(len(list(folder.glob('*.md'))),'wiki files prepared')
