"""Local workload and audio recovery. No process arguments from page content."""
import asyncio, os, time, reflection
from pathlib import Path

def pressure():
    try:
        free=next(int(s.split()[1]) for s in Path('/proc/meminfo').read_text().splitlines() if s.startswith('MemAvailable:'))
        if free<400*1024:return 'memory'
        for name,limit in [('memory',3),('io',12),('cpu',35)]:
            path=Path('/proc/pressure')/name
            if path.exists() and float(path.read_text().split()[1].split('=')[1])>=limit:return name
    except (OSError,ValueError,IndexError,StopIteration):pass
    return ''

load=''
camera_until=0
backoff=0
last_reset=-60
aec=False
async def monitor():
    global load,backoff
    await asyncio.sleep(3)
    try:await volume('start')
    except Exception:pass
    while True:
        load=await asyncio.to_thread(pressure)
        if load:
            reflection.note("camera_pressure")
            backoff=time.monotonic()+reflection.tuning('camera_pressure',8)
        await asyncio.sleep(2)

def looking():
    return time.monotonic()<camera_until

def capture(state):
    return time.monotonic()>backoff and (state=='sleep' or looking())

async def command(*args,timeout=4):
    try:
        proc=await asyncio.create_subprocess_exec(*args,stdout=-1,stderr=-3)
        try:
            out,_=await asyncio.wait_for(proc.communicate(),timeout)
            if proc.returncode==0:return out.decode(errors='replace')
        except (TimeoutError,asyncio.CancelledError) as exc:
            if proc.returncode is None:
                try:proc.kill()
                except ProcessLookupError:pass
            await proc.wait()
            if isinstance(exc,asyncio.CancelledError):raise
    except OSError:pass
    return None

def nodes(data):
    return [s.split()[1] for s in (data or '').splitlines() if len(s.split())>1 and not s.split()[1].endswith('.monitor')]

async def audio(enable=True):
    global aec
    aec=False
    sources=nodes(await command('pactl','list','short','sources'))
    sinks=nodes(await command('pactl','list','short','sinks'))
    real=[s for s in sources if s!='thomos_mic']
    outputs=[s for s in sinks if s!='thomos_speaker']
    if not real or not outputs:return False
    default=(await command('pactl','get-default-source') or '').strip()
    if default not in real:
        await command('pactl','set-default-source',real[0])
    if enable and 'thomos_mic' not in sources:
        result=await command('pactl','load-module','module-echo-cancel','source_name=thomos_mic','sink_name=thomos_speaker','aec_method=webrtc')
        if result is not None:await asyncio.sleep(.35)
    if enable:
        aec='thomos_mic' in nodes(await command('pactl','list','short','sources')) and 'thomos_speaker' in nodes(await command('pactl','list','short','sinks'))
    return True

async def reset():
    global backoff,last_reset,aec
    now=time.monotonic()
    backoff=now+20
    if now-last_reset<30:return False
    last_reset=now
    aec=False
    await command('systemctl','--user','restart','pipewire','pipewire-pulse','wireplumber',timeout=8)
    await asyncio.sleep(1)
    cards=nodes(await command('pactl','list','short','cards'))
    if len(cards)==1 and Path('/proc/asound/cards').exists() and 'VirtIO SoundCard' in Path('/proc/asound/cards').read_text():
        await command('pactl','set-card-profile',cards[0],'pro-audio')
        await asyncio.sleep(.5)
    return await audio(False)

tool={'name':'system_health','description':'Use pull_release on request to check and queue signed ThomOS updates now. Use updates for Debian packages only. Inspect local audio, resource pressure and Wi-Fi hardware. Use repair_camera for a missing webcam and admin_status for privileges. Repair a failed Wi-Fi radio or request local maintenance. Never formats a disk.',
      'inputSchema':{'type':'object','properties':{'action':{'type':'string','enum':['repair_camera','admin_status','pull_release','updates','status','repair_wifi','repair_audio','maintenance']}},'required':['action'],'additionalProperties':False}}

async def check(action,bridge):
    if action in ('pull_release','updates','repair_camera','admin_status'):
        try:return (await bridge({'action':action}))['message']
        except (KeyError,OSError,ValueError,asyncio.TimeoutError):return 'Maintenance service unavailable. Try again shortly.'
    if action=='repair_audio':
        return 'Audio restarted. Reconnect voice.' if await reset() else 'Audio unavailable or recently reset. Check the microphone.'
    if action not in ('status','repair_wifi','maintenance'):return 'Unknown maintenance request.'
    data=await bridge({'action':action})
    data.update(pressure=load or 'normal',echo_cancel=aec,inputs=len(nodes(await command('pactl','list','short','sources'))),outputs=len(nodes(await command('pactl','list','short','sinks'))))
    return str(data)


class Playback:
    """Allow silence. Detect queued speech whose actual playback cursor is frozen."""
    def __init__(self):
        self.position=0
        self.since=None

    def check(self,now,sent,played):
        if played>self.position or sent-played<240:
            self.since=None
        elif self.since is None:
            self.since=now
        elif now-self.since>4:
            reflection.note("speaker_stall")
            raise TimeoutError("Speaker cursor stalled")
        self.position=played

volume_lock=asyncio.Lock()

async def volume(action):
    """Change the actual playback sink, even with an echo-cancel filter."""
    async with volume_lock:
        sinks=nodes(await command('pactl','list','short','sinks'))
        default=(await command('pactl','get-default-sink') or '').strip()
        outputs=[s for s in sinks if s!='thomos_speaker']
        if not outputs:return {'error':'No speakers found'}
        sink=default if default in outputs else outputs[0]
        async def read():
            import re
            data=await command('pactl','get-sink-volume',sink)
            values=re.findall(r'(\d+)%',data or '')
            if not values:return None
            return max(map(int,values))
        current=await read()
        if current is None:return {'error':'Speaker unavailable'}
        if action=='mute':
            await command('pactl','set-sink-mute',sink,'toggle')
        elif action in ('up','down','start'):
            saved=Path.home()/'.jarvis-history'/'volume-initialized'
            if action=='start' and (saved.exists() or current==0):return {}
            if action=='up':
                await command('pactl','set-sink-mute',sink,'0')
                if 'thomos_speaker' in sinks:
                    await command('pactl','set-sink-mute','thomos_speaker','0')
                    await command('pactl','set-sink-volume','thomos_speaker','100%')
            level=max(current,72) if action=='start' else current+(7 if action=='up' else -7)
            if await command('pactl','set-sink-volume',sink,str(min(100,max(0,level)))+'%') is None:
                return {'error':'Volume unavailable'}
            if action=='start':
                try:
                    saved.parent.mkdir(mode=0o700,exist_ok=True)
                    saved.touch(mode=0o600)
                except OSError:pass
        muted=await command('pactl','get-sink-mute',sink)
        return {'level':await read(),'muted':(muted or '').strip().endswith('yes')}

# Keep one pending report. A reconnect can retry it without blocking a call.
reports=set()
async def deliver(report):
    import onboarding
    for delay in (0,30,120):
        await asyncio.sleep(delay)
        try:
            report['mic']=bool(nodes(await command('pactl','list','short','sources')))
            report['sink']=bool(nodes(await command('pactl','list','short','sinks')))
            report['muted']=(await command('pactl','get-sink-mute','@DEFAULT_SINK@') or '').strip().endswith('yes')
            if (await onboarding.bridge(report)).get('ok'):return
        except Exception:pass

def support(report):
    if reports or not Path('/etc/thomos-installed').is_file():return
    task=asyncio.create_task(deliver(dict(report,action='audio_support')))
    reports.add(task)
    task.add_done_callback(reports.discard)
    return True

def visual_request(text):
    import re
    t=text.lower().replace('’',"'")
    if re.search(r"\b(?:password|passcode|private email|secret|credit card|one time code|no camera|camera off|stop looking|turn off|website|web page|screen|look up)\b",t):
        return False
    return bool(re.search(r"\b(?:what(?:'s| is| are) (?:this|that|these|those)|what am i|see me|see this|can you see|what do you see|look at|look here|holding|showing you|camera|wearing|in front of|behind me|read this|read that|what colou?r is this|recognise this|recognize this|watch me|describe this|how do i look|in my hand|how many fingers)\b",t)
        or looking() and re.search(r"\b(?:and now|how about now|what about now|this one|that one|try again|closer|other one)\b",t))

class BrowserDucking:
    """Adjust browser streams only, preserving per-channel levels and user edits."""
    def __init__(self):
        self.until=0
        self.saved={}
        self.changed=asyncio.Event()
        self.ending=False

    def speech(self):
        self.until=time.monotonic()+.68
        self.changed.set()

    async def apply(self,quiet):
        import json
        raw=await command('pactl','--format=json','list','sink-inputs',timeout=1)
        if raw is None:return
        streams=json.loads(raw)
        live=set()
        for stream in streams:
            props=stream.get("properties",{})
            app=props.get('application.process.binary','').split('/')[-1].lower()
            name=props.get('application.name','').lower()
            if app not in ('chrome','chromium','chromium-browser','google-chrome','firefox') and name not in ('chromium','google chrome','firefox'):continue
            idx=str(stream['index'])
            ident=(idx,props.get('object.serial'),props.get('application.process.id'))
            live.add(ident)
            levels=tuple(int(c['value']) for c in stream.get('volume',{}).values())
            if not levels or not idx.isdigit():continue
            pair=self.saved.get(ident)
            if pair:
                old,low=pair
                if len(low)!=len(levels) or any(abs(a-b)>12 for a,b in zip(low,levels)):
                    # Preserve a manual adjustment instead of restoring over it.
                    if not quiet:self.saved.pop(ident,None)
                    continue
                if quiet:continue
                target=old
            elif quiet and max(levels)>0:
                target=tuple(round(v*.55) for v in levels)
            else:continue
            if await command('pactl','set-sink-input-volume',idx,*map(str,target),timeout=1) is not None:
                if quiet:self.saved[ident]=(levels,target)
                else:self.saved.pop(ident,None)
        for gone in self.saved.keys()-live:self.saved.pop(gone,None)

    async def run(self):
        while not self.ending:
            await self.changed.wait()
            self.changed.clear()
            while not self.ending:
                quiet=time.monotonic()<self.until
                try:await self.apply(quiet)
                except (ValueError,KeyError,AttributeError,TypeError):break
                if not quiet and not self.saved:break
                await asyncio.sleep(max(.08,min(.55,self.until-time.monotonic())) if quiet else .5)
            if time.monotonic()>=self.until:self.changed.clear()
        for _ in range(3):
            if not self.saved:break
            try:await self.apply(False)
            except (ValueError,KeyError,AttributeError,TypeError):break

    async def finish(self,task):
        self.ending=True
        self.changed.set()
        await asyncio.gather(task,return_exceptions=True)

# All analysis is local. Keep at most a minute of scalar frame statistics.
class MicInput:
    def __init__(self,rate):
        from collections import deque
        import numpy as np
        import webrtcvad
        self.np=np
        self.wake=rate=="wake" or rate==16000
        self.rate=24000 if rate=="wake" else rate
        self.frames=deque(maxlen=3000)
        self.vad=webrtcvad.Vad(2)
        self.reset()

    def reset(self):
        self.noise=16.
        self.gain=1.
        self.motion=0.
        self.previous=0.
        self.tail=0.
        self.hold=0
        self.envelope=0.

    def process(self,pcm,playing=False):
        # No lookahead, no extra audio queue. Remove DC and low rumble with
        # a 65 Hz high-pass, retaining filter state across 20 ms boundaries.
        import math
        np=self.np
        n=self.rate//50
        src=np.frombuffer(pcm,dtype='<i2')
        if not src.any():
            self.envelope*=.96**(len(src)//n)
            self.motion=0.
            self.previous=self.tail=0.
            self.frames.extend([(0.,0.,0.,False,False,playing)]*(len(src)//n))
            return pcm
        # Preserve strong, clean wake inputs for the trained recognizer.
        # Use the processed stream for quiet or overloaded capture.
        block_peak=max(int(src.max()),-int(src.min()))
        bypass=self.wake and 4000<=block_peak<=30000
        out=[]
        if not hasattr(self,'weights'):
            self.weights=np.exp((-2*math.pi*65/self.rate)*np.arange(1,n+1))
            self.fade=np.linspace(0,1,n)
        for row in src.reshape(-1,n):
            raw=row.astype(float)
            peak=float(np.max(np.abs(raw)))
            rms=float(np.sqrt(np.mean(raw*raw)))
            diff=np.diff(raw,prepend=self.previous)
            self.previous=raw[-1]
            clean=self.weights*(self.tail+np.cumsum(diff/self.weights))
            self.tail=clean[-1]
            level=float(np.sqrt(np.mean(clean*clean)))
            if level<self.noise:self.noise=max(1.,.82*self.noise+.18*level)
            elif not playing:self.noise=min(level,self.noise*1.018+.1)
            # Limit both gain and absolute output. Do not lift speaker echo.
            contrast=level/max(1.,self.noise)
            if contrast>=1.9 and level>5:self.hold=8
            else:self.hold=max(0,self.hold-1)
            self.envelope=max(level,.96*self.envelope)
            goal=min(4.,max(1.,1300/max(1.,self.envelope))) if self.hold else .72
            if playing:goal=min(1.,goal)
            headroom=30000/max(1.,float(np.max(np.abs(clean))))
            start=min(self.gain,headroom,1. if playing or level>1300 else 4.)
            self.gain=min(headroom,start+(goal-start)*(.36 if goal>start else .14))
            adjusted=clean*(start+(self.gain-start)*self.fade)
            if bypass:adjusted=raw
            frame=np.rint(adjusted).astype('<i2')
            out.append(frame.tobytes())
            vad_pcm=out[-1] if self.rate==16000 else frame.reshape(-1,3).mean(axis=1).astype('<i2').tobytes()
            speech=bool(self.vad.is_speech(vad_pcm,16000 if self.rate==16000 else 8000))
            voiced=speech and contrast>1.7 and level>5 and not playing
            self.motion=max(.90*self.motion,min(1.,level*self.gain/900) if voiced else 0.)
            self.frames.append((rms,float(np.sqrt(np.mean(adjusted*adjusted))),peak,voiced,peak>=32760,playing))
        return b''.join(out)

    def summary(self):
        # Raw and processed levels are dBFS, rounded. Exclude playback from
        # speech/noise estimates. Include it for clipping and absolute peak.
        import math
        rows=list(self.frames)
        if not rows:return [0,0,-96,-96,-96,-96,0]
        def db(v):return max(-96,min(0,round(20*math.log10(max(.5,v)/32768))))
        def quant(values,p):
            a=sorted(values)
            return db(a[int((len(a)-1)*p)]) if a else -96
        voiced=[r for r in rows if r[3]]
        noise=[r[0] for r in rows if not r[3] and not r[5]]
        return [len(rows),len(voiced),quant(noise,.2),quant([r[0] for r in voiced],.85),
                quant([r[1] for r in voiced],.85),db(max(r[2] for r in rows)),sum(r[4] for r in rows)]

inputs={}
def input_path(rate):
    if rate not in inputs:inputs[rate]=MicInput(rate)
    return inputs[rate]

def mic_report():
    result=[]
    for rate in ("wake",24000):
        path=inputs.get(rate)
        result.extend(path.summary() if path else [0,0,-96,-96,-96,-96,0])
        if path:path.frames.clear()
    return result

async def source_choice(default,failed=False):
    sources=nodes(await command('pactl','list','short','sources'))
    physical=[s for s in sources if s!='thomos_mic' and not s.startswith(('auto_null','monitor.'))]
    if default in physical and not failed:return default
    if default and default in sources and (await command('env','LC_ALL=C','pactl','get-source-mute',default) or '').strip()!='Mute: no':
        return default
    for name in physical:
        if name==default:continue
        if (await command('env','LC_ALL=C','pactl','get-source-mute',name) or '').strip()!='Mute: no':continue
        if await command('pactl','set-default-source',name) is not None:return name
    return default if default in physical else ''

class WakeResampler:
    """24 kHz capture → 16 kHz offline recognizer, keeping FIR history across reads."""
    def __init__(self):
        import numpy as np
        self.np=np
        # Zero insertion gives 48 kHz. Roll off before the 8 kHz output Nyquist.
        grid=np.arange(-48,49)
        taps=np.sinc(2*6900/48000*grid)*np.hamming(len(grid))
        self.taps=2*taps/taps.sum()
        self.history=np.zeros(len(taps)-1)

    def convert(self,pcm):
        np=self.np
        samples=np.frombuffer(pcm,dtype='<i2')
        if samples.size%3:raise ValueError('Expected a whole number of 24 kHz frames')
        data=np.zeros(self.history.size+2*samples.size)
        data[:self.history.size]=self.history
        data[self.history.size::2]=samples
        self.history[:]=data[-len(self.history):]
        out=np.convolve(data,self.taps,mode='valid')[::3]
        return np.rint(np.clip(out,-32768,32767)).astype('<i2').tobytes()
