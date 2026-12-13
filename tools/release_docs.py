"""Render reviewed guides for the current stable app and most recent complete USB."""
import json
from pathlib import Path
import re
import subprocess
import sys

REPO='https://github.com/hooperalex/thomos-updates'
def assets(release):
    return {a['name']:a for a in release['assets'] if a['state']=='uploaded'}


def select(latest,history):
    tag=latest['tag_name']
    if not re.fullmatch(r'v[1-9][0-9]*',tag) or latest['draft'] or latest['prerelease']:
        raise ValueError('Expected a published vNUMBER release')
    if not {'release.json','release.sig'}<=assets(latest).keys():
        raise ValueError('Signed update files are missing. Retry after uploading them.')
    for item in [latest,*history]:
        v=item['tag_name']
        if item['draft'] or item['prerelease'] or not re.fullmatch(r'v[1-9][0-9]*',v) or int(v[1:])>int(tag[1:]):
            continue
        name=f'ThomOS-{v}-x86_64-UEFI.img'
        found=assets(item)
        if name in found and name+'.sha256' in found:
            return tag,v,found[name]
    raise ValueError('No complete USB release found')


def render(latest,history,root):
    tag,usb,image=select(latest,history)
    size=f"{image['size']/1e9:.2f} GB"
    url=f'{REPO}/releases/tag/{tag}'
    headline=f'**[Latest app · {tag}]({url})** · **[USB · {usb}]({REPO}/releases/tag/{usb})**'
    digest=image.get('digest') or ''
    checksum=f"\n\nUSB SHA-256\n\n`{digest[7:]}`" if re.fullmatch('sha256:[a-f0-9]{64}',digest) else ''
    body=latest.get('body') or ''
    # Only promote plain-text highlights. Keep raw release HTML out of the offline book.
    section=re.search(r"^#{1,4} (?:new in|what.s new|highlights|changes)[^\n]*\n(.*?)(?=^#|\Z)",body,re.I|re.M|re.S)
    bullets=[]
    for line in (section[1] if section else '').splitlines():
        if line.startswith(('- ','* ')):
            text=re.sub(r'\[([^]]+)\]\([^)]+\)',r'\1',line[2:])
            text=re.sub(r'[^\w .,?!–—’“”()/+-]','',text).strip()
            if text and len(text)<=300:bullets.append('- '+text)
    highlights='\n'.join(bullets[:3]) or f'[Read the release notes for {tag}]({url}).'
    instructions=f'On an installed PC, save your work and ask Jack or Jill to check for updates. Leave the computer online and idle. After the restart, look for **{tag}** beside ThomOS.'
    if tag!=usb:
        instructions+=f' The newest complete USB image is still **{usb}**. Install it on a compatible PC to receive the signed app update.'
    def block(path,content):
        s=path.read_text()
        marker=r'<!-- release:start -->.*?<!-- release:end -->'
        if len(re.findall(marker,s,re.S))!=1:raise ValueError(f'Missing release markers in {path}')
        path.write_text(re.sub(marker,lambda _:f'<!-- release:start -->\n{content}\n<!-- release:end -->',s,flags=re.S))

    block(root/'README.md',headline+'\n\n'+highlights+'\n\n'+instructions)
    handbook=f'[Offline handbook]({REPO}/releases/download/{tag}/ThomOS-{tag}-Handbook.html)'
    block(root/'guide/README.md',headline+' · '+handbook+'\n\n'+instructions+checksum)
    for name in ('README.md','USB-START.md','guide/README.md','demo/start.html'):
        p=root/name
        s=p.read_text()
        # Only update download references. Historical tests and screenshots keep their versions.
        s=re.sub(r'/releases/download/v\d+/ThomOS-v\d+-x86_64-UEFI',f'/releases/download/{usb}/ThomOS-{usb}-x86_64-UEFI',s)
        s=re.sub(r'ThomOS-v\d+-x86_64-UEFI',f'ThomOS-{usb}-x86_64-UEFI',s)
        s=re.sub(r'Download the v\d+ USB image',f'Download the {usb} USB image',s)
        s=re.sub(r'ThomOS v\d+( disk image)? \([\d.]+ GB\)',lambda m:f'ThomOS {usb}{m[1] or ""} ({size})',s)
        s=re.sub(r'ThomOS v\d+ from a USB',f'ThomOS {usb} from a USB',s)
        s=re.sub(r'Confirm \*\*v\d+\*\* next to ThomOS',f'Confirm **{tag}** next to ThomOS',s)
        s=re.sub(r'(\[(?:Release files|Release notes and checksum|Public USB)\]\(https://github.com/hooperalex/thomos-updates/releases/tag/)v\d+',lambda m:m[1]+usb,s)
        if name=='demo/start.html':
            start,end='<!-- latest -->','<!-- /latest -->'
            if start not in s:
                s=s.replace('<footer>',f'<footer>{start}{end}',1)
            if start not in s or end not in s:
                raise ValueError('Missing public setup footer')
            s=s.split(start)[0]+start+f'<a href="{url}">App {tag} release notes</a>'+end+s.split(end)[1]
        p.write_text(s)
    return tag,usb,headline,highlights,instructions


if __name__=='__main__':
    latest=json.loads(Path(sys.argv[1]).read_text())
    history=json.loads(Path(sys.argv[2]).read_text())
    out=Path(sys.argv[3])
    out.mkdir(parents=True,exist_ok=True)
    tag,usb,headline,highlights,instructions=render(latest,history,Path('.'))
    for script in ('demo/build.py','guide/build_reference.py','tests/check_docs.py'):
        subprocess.run([sys.executable,'-B',script],check=True)
    for script in ('tools/wiki.py','tools/handbook.py'):
        subprocess.run([sys.executable,'-B',script,str(out),tag,usb,highlights],check=True)
