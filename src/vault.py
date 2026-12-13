"""Local, single-account-per-origin vault. No credentials in agent messages."""
import asyncio
import contextlib
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
import time
from urllib.parse import urlsplit

FILE=Path.home()/'.config/thomos/logins.enc'
MAGIC=b'ThomOS:v1'
MODES=('vault_save','vault_fill','vault_delete','vault_list')


def command(text):
    m=re.search(r"\b(save|store|use|fill|enter|list|delete|forget|remove) (?:my |the |this )?(?:saved )?(?:log[ -]?ins?|credentials?)\b",text,re.I)
    if m:
        return 'vault_'+dict(store='save',use='fill',enter='fill',forget='delete',remove='delete').get(m[1].lower(),m[1].lower())


def origin(url):
    parsed=urlsplit(url)
    if (not re.fullmatch(r'https://[a-z0-9.-]+(?::[0-9]{1,5})?',url)
            or not parsed.hostname or parsed.port in (0,443)):
        raise ValueError
    return url


def cipher(passphrase,salt):
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    if len(passphrase)<12: raise ValueError
    return AESGCM(hashlib.scrypt(passphrase.encode(),salt=salt,n=2**16,r=8,p=1,maxmem=128*1024**2,dklen=32))


def unlock(path,passphrase):
    try:
        raw=path.read_bytes()
    except FileNotFoundError:
        return {},None
    if not raw.startswith(MAGIC): raise ValueError
    i=len(MAGIC)
    aes=cipher(passphrase,raw[i:i+16])
    return json.loads(aes.decrypt(raw[i+16:i+28],raw[i+28:],MAGIC)),raw


def save(path,passphrase,data,previous):
    import fcntl
    path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    salt,nonce=os.urandom(16),os.urandom(12)
    encrypted=cipher(passphrase,salt).encrypt(nonce,json.dumps(data).encode(),MAGIC)
    with path.with_suffix('.lock').open('ab') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if (path.read_bytes() if path.exists() else None)!=previous: raise ValueError
        with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as tmp:
            try:
                tmp.write(MAGIC+salt+nonce+encrypted)
                tmp.flush()
                os.fsync(tmp.fileno())
                os.replace(tmp.name,path)
            finally:
                Path(tmp.name).unlink(missing_ok=True)


async def spell(prompt,microphone,update):
    import dictation as d
    decoder=d.vosk.KaldiRecognizer(await asyncio.to_thread(d.model),16000,json.dumps(list(d.symbols)+d.commands))
    word=d.Spelling()
    update(0)
    await d.say(prompt+' Use alpha, bravo and digits. Say finish or cancel.')
    mic=await microphone(16000)
    try:
        deadline=time.monotonic()+60
        while time.monotonic()<deadline:
            chunk=await asyncio.wait_for(mic.stdout.readexactly(3200),3)
            if not decoder.AcceptWaveform(chunk):continue
            result=word.accept(json.loads(decoder.Result())['text'])
            if len(word.value)>512:raise ValueError
            update(len(word.value))
            if result=='finish':return word.value
            if result=='cancel':break
        raise ValueError
    finally:
        if mic.returncode is None:
            with contextlib.suppress(ProcessLookupError):mic.terminate()
            await mic.wait()


async def manage(mode,microphone,update):
    import dictation as d
    browser=None
    try:
        if mode not in MODES:raise ValueError
        if not FILE.exists() and mode!='vault_save':
            return await d.say('Your vault is empty.')
        site=''
        if mode!='vault_list':
            browser=await asyncio.create_subprocess_exec('voice-screen','vault',mode,stdin=-1,stdout=-1,stderr=-3)
            reply=await asyncio.wait_for(browser.stdout.readline(),12)
            if not reply:return await d.say('Open a secure website with a visible login form to fill it.')
            site=origin(json.loads(reply)['origin'])
        intro='Local vault. '+mode.split('_')[1]+' login for '+site.removeprefix('https://').replace('.',' dot ')+'. ' if site else 'Local vault. List sites. '
        creating=not FILE.exists()
        key=await spell(intro+('Create a strong vault phrase, at least twelve characters.' if creating else 'Spell your vault phrase.'),microphone,update)
        if len(key)<12:return await d.say('Use at least twelve characters.')
        if creating and key!=await spell('Repeat your new vault phrase.',microphone,update):raise ValueError
        records,previous=await asyncio.to_thread(unlock,FILE,key)
        if previous is None and not creating:raise ValueError
        if mode=='vault_list':
            return await d.say('Saved sites. '+', '.join(k[8:] for k in records) if records else 'Your vault is empty.')
        if mode=='vault_save':
            if site in records:return await d.say('A login is already stored here. Delete it first to replace it.')
            user=await spell('Spell the username.',microphone,update)
            password=await spell('Spell the password.',microphone,update)
            if password!=await spell('Repeat the password.',microphone,update):raise ValueError
            records[site]=[user,password]
        elif site not in records:
            return await d.say('No login saved for this exact site.')
        elif mode=='vault_delete':
            if await spell('Spell yes to delete this login.',microphone,update)!='yes':raise ValueError
            del records[site]
        else:
            browser.stdin.write(json.dumps([site,*records[site]]).encode()+b'\n')
            await browser.stdin.drain()
            if await asyncio.wait_for(browser.stdout.readline(),10)!=b'entered\n':raise ValueError
            return await d.say('Login filled. I did not press submit.')
        await asyncio.to_thread(save,FILE,key,records,previous)
        await d.say('Login saved.' if mode=='vault_save' else 'Login deleted.')
    except Exception:
        await d.say('Vault operation cancelled. Check the phrase and the page.')
    finally:
        if browser and browser.returncode is None:
            with contextlib.suppress(ProcessLookupError):browser.terminate()
            await browser.wait()
