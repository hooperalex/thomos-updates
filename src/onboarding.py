"""Local first-run flow. No values are echoed to the screen monitor or logs."""
import asyncio,json,os,socket,sqlite3,urllib.request,urllib.error
from pathlib import Path
import test_key, base64, time
from collections import deque
ROOT=Path.home()/'.jarvis-history'
STATE='boot'
lock=asyncio.Lock()
def online():
    try:
        with socket.create_connection(('api.openai.com',443),timeout=4):return True
    except OSError:return False

def valid(key):
    if not key.startswith(b'sk-') or len(key)<24:return False
    req=urllib.request.Request('https://api.openai.com/v1/models',headers={'Authorization':'Bearer '+key.decode('ascii')})
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,*args):return None
    try:
        with urllib.request.build_opener(NoRedirect).open(req,timeout=7) as r:return r.status==200
    except urllib.error.HTTPError as exc:
        if exc.code in (403,429):return True # restricted project or quota
        if exc.code==401:return False
    except OSError:pass
    return None

def identify(keyfile):
    test_key.restore(keyfile)
    if not keyfile.exists():return 'key'
    key=test_key._read(keyfile)
    if not key:return 'key'
    ok=valid(key)
    if ok is False:
        test_key.rejected(key,keyfile)
        return 'key'
    return '' if (ROOT/'setup-done').is_file() else 'profile'

async def begin(path):
    global STATE
    try:
        if not await asyncio.to_thread(online):STATE='wifi'
        else:STATE=await asyncio.to_thread(identify,path)
    except Exception:STATE='wifi'

async def bridge(args):
    reader,writer=await asyncio.open_unix_connection('/run/thomos-wifi.sock')
    try:
        writer.write(json.dumps(args).encode()+b'\n')
        await writer.drain()
        return json.loads(await asyncio.wait_for(reader.readline(),55))
    finally:writer.close()

def profile(name,city,assistant,labels):
    if assistant not in ('Jack','Jill'):raise ValueError()
    for value,n in ((name,42),(city,80)):
        if not value or len(value)>n or not value.isprintable() or any(ch in value for ch in "<>@{}"):raise ValueError()
    import faces
    faces.setup_confirm(labels)
    ROOT.mkdir(mode=0o700,exist_ok=True)
    with sqlite3.connect(Path.home()/'.jarvis.sqlite') as db:
        db.execute('CREATE TABLE IF NOT EXISTS entries(kind TEXT, name TEXT COLLATE NOCASE, value TEXT, PRIMARY KEY(kind,name))')
        db.executemany("INSERT OR REPLACE INTO entries VALUES('memory',?,?)",[('preferred name',name),('weather location',city)])
    for f,v in [('assistant-name',assistant),('speaking-voice','cedar' if assistant=='Jack' else 'marin'),('setup-done','1')]:
        test_key._install(ROOT/f,v.encode())

async def submit(header,reader,path):
    global STATE
    try:
        headers={k.strip().lower():v.strip() for k,v in (line.split(b':',1) for line in header.split(b'\r\n')[1:] if b':' in line)}
        size=int(headers.get(b'content-length',0))
        if not (header.startswith(b'POST /configure HTTP/') and headers.get(b'origin')==b'http://127.0.0.1:8090' and headers.get(b'host')==b'127.0.0.1:8090' and headers.get(b'content-type')==b'application/json' and 0<size<=6000):return None
        args=json.loads(await asyncio.wait_for(reader.readexactly(size),3))
        if not isinstance(args,dict):return None
        action=args.get('action')
        if action=='volume' and args.get('change') in ('up','down','mute','read'):
            import health
            return json.dumps(await health.volume(args['change'])).encode()
        if action=='maintenance':
            result=await bridge({'action':'maintenance'})
            return b'{}' if result.get('ok') else b'{"error":"Could not open maintenance. Press Ctrl+Alt+F2."}'
        async with lock:
            if STATE=='wifi':
                if action=='updates':return json.dumps(await bridge({'action':'updates'})).encode()
                if action=='scan':return json.dumps(await bridge({'action':'scan'})).encode()
                if action=='join':
                    if not (await bridge(args)).get('ok'):return b'{"error":"Could not join. Check the network and password."}'
                if not await asyncio.to_thread(online):return b'{"error":"No internet yet. Check Wi-Fi or connect Ethernet."}'
                STATE=await asyncio.to_thread(identify,path)
            elif STATE=='key' and action=='key':
                key=test_key._value(args.get('key'))
                ok=await asyncio.to_thread(valid,key)
                if ok is None:return b'{"error":"Cannot reach OpenAI. Try again."}'
                if not ok:return b'{"error":"Key rejected. Paste a valid OpenAI key."}'
                test_key.replace_validated(path,key)
                STATE='' if (ROOT/'setup-done').exists() else 'profile'
            elif STATE=='profile' and action=='preview':
                return json.dumps(preview.poll(args.get('last'))).encode()
            elif STATE=='profile' and action=='stop_preview':
                await preview.stop()
                return b'{}'
            elif STATE=='profile' and action=='capture':
                return json.dumps(await preview.capture(args.get('frame'))).encode()
            elif STATE=='profile' and action=='profile':
                await preview.stop()
                await asyncio.to_thread(profile,args['name'].strip(),args['city'].strip(),args['assistant'],args.get('labels',{}))
                STATE=''
            else:return None
            return b'{"ok":true}'
    except (OSError,ValueError,KeyError,TypeError,AttributeError,asyncio.IncompleteReadError):
        return b'{"error":"Check your details and try again."}'

class Preview:
    """One camera stream, kept alive only by the visible profile step."""
    def __init__(self):
        self.task=None
        self.frames=deque(maxlen=2)
        self.number=0
        self.failed=False
        self.until=0

    def poll(self,last):
        if self.failed:return {'error':'Camera unavailable. Check the shutter or try again.'}
        self.until=time.monotonic()+6
        if self.task is None or self.task.done():
            self.task=asyncio.create_task(self.run())
        if self.frames:
            number,at,data=self.frames[-1]
            if time.monotonic()-at<1.5:
                if number==last:return {'frame':number}
                return {'frame':number,'image':base64.b64encode(data).decode('ascii')}
        return {}

    async def stop(self):
        if self.task and not self.task.done():
            self.task.cancel()
            await asyncio.gather(self.task,return_exceptions=True)
        self.task=None
        self.failed=False
        self.frames.clear()

    async def capture(self,number):
        import faces
        for seq,at,data in reversed(self.frames):
            if number==seq and time.monotonic()-at<1.5:
                self.until=time.monotonic()+12
                try:return {'faces':await asyncio.to_thread(faces.setup_preview,data)}
                except Exception:return {'error':'Could not check the picture. Try again or skip.'}
        return {'error':'Wait for the live picture and try again.'}

    async def run(self):
        for device in sorted(Path('/dev').glob('video[0-9]*'))[:4]:
            if time.monotonic()>=self.until:return
            proc=None
            try:
                proc=await asyncio.create_subprocess_exec('ffmpeg','-nostdin','-loglevel','error',
                    '-threads','1','-filter_threads','1','-f','v4l2','-i',str(device),
                    '-vf','fps=1,scale=960:-2','-threads','1','-q:v','4','-c:v','mjpeg',
                    '-f','image2pipe','pipe:1',stdout=-1,stderr=-3,limit=4*1024*1024)
                first=None
                while time.monotonic()<self.until:
                    data=await asyncio.wait_for(proc.stdout.readuntil(b'\xff\xd9'),10 if first is None else 3)
                    if not data.startswith(b'\xff\xd8'):continue
                    now=time.monotonic()
                    if first is None:first=now
                    if now-first<1.5:continue
                    self.number+=1
                    self.frames.append((self.number,now,data))
                return
            except (OSError,TimeoutError,asyncio.IncompleteReadError,asyncio.LimitOverrunError):
                pass
            finally:
                self.frames.clear()
                if proc and proc.returncode is None:
                    try:proc.kill()
                    except ProcessLookupError:pass
                    await proc.communicate()
        self.failed=True

preview=Preview()

# Report the city name only, using the first matching catalogue entry. Never
# forward a typed location, region, name, address or other free-form text.
def _city_code(value):
    import gzip,hashlib,unicodedata
    def fold(s):
        return ''.join(c for c in unicodedata.normalize('NFD',s.casefold()) if not unicodedata.combining(c))
    needle=fold(value)
    with gzip.open(Path(__file__).with_name('cities.gz'),'rt',encoding='utf-8') as places:
        for row in places:
            city=row.split(',',1)[0].strip()
            if fold(city)==needle:
                return hashlib.sha256(city.encode()).hexdigest()[:16]
    return ''

from functools import lru_cache
_city_code=lru_cache(maxsize=4)(_city_code)

def fleet_city():
    try:
        dbfile=Path.home()/'.jarvis.sqlite'
        if not dbfile.is_file() or Path('/etc/thomos-no-city').exists():return ''
        import contextlib
        with contextlib.closing(sqlite3.connect(dbfile.as_uri()+'?mode=ro',uri=True,timeout=.25)) as db:
            row=db.execute("SELECT value FROM entries WHERE kind='memory' AND name='weather location' COLLATE NOCASE").fetchone()
        if not row or not isinstance(row[0],str) or len(row[0])>80:return ''
        city=' '.join(row[0].partition(',')[0].split())
        return _city_code(city) if city else ''
    except (OSError,sqlite3.Error,UnicodeError,EOFError):return ''
