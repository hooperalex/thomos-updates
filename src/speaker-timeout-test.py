"""Run on a disposable ThomOS VM with no physical audio. FAIL_AUDIO=1 freezes the test player mid-sentence."""
import ast, asyncio, base64, ctypes, fcntl, json, os, re, tempfile, time, subprocess
from pathlib import Path
from types import SimpleNamespace as NS
from collections import deque
from unittest.mock import Mock
import numpy as np
import health, wifi_bridge
from unittest.mock import AsyncMock
journal=Mock()
visitor_token=None
visitor_until=0
wake=NS(preferred_name=lambda:"Jill")
onboarding=Mock()
companion=NS(chime=AsyncMock(),record=Mock())
live_card=NS(served=set(),begin=Mock(),title="",generated=None)

src=ast.parse(Path('agent.py').read_text())
src.body=[n for n in src.body if getattr(n,'name','') in ('live_session','BargeIn','Tempo','PlaybackClock','speaker_pcm','stop_process','VoiceStreamEnded','check_key_error','RejectedKey')]
exec(compile(src,'agent.py','exec'))
pcm=(np.sin(np.arange(480)*2*np.pi*320/24000)*5000).astype('<i2').tobytes()
webrtcvad=Mock()
webrtcvad.Vad.return_value.is_speech.return_value=True
gate=BargeIn()
for i in range(75):assert not gate.feed(pcm,True,1+i*.02)
gate.confirm(2.5,True,"Wait")
assert gate.feed(pcm,True,2.51)
assert not gate.feed(pcm,True,3.15)
assert not gate.feed(pcm,True,3.45)
class ConnectionClosedError(Exception):pass
class Stream:
    close_code=1000
    async def __aenter__(self):return self
    async def __aexit__(self,*args):pass
    async def send(self,msg):pass
    async def recv(self):return '{"type":"session.started"}'
    async def __aiter__(self):
        for i in range(76):
            if i==6:yield '{"type":"error","error":{"code":"immutable_field_update"}}'
            yield json.dumps(dict(type='session.output_audio.delta',delta=base64.b64encode(pcm*5).decode()))
            await asyncio.sleep(.098)
        yield '{"type":"session.closed"}'
async def config():return {'audio':{'output':{'voice':'cedar'}}}
class Mic:
    async def readexactly(self,n):
        await asyncio.sleep(.02)
        return pcm
class Meter:
    played=sent=0
    level=1
    pending=deque()
    last_voice=-1
    def audio(self,b):
        self.sent+=len(b)/48
        if any(b):self.last_voice=self.sent-20
    def advance(self,t):self.played=max(self.played,min(t,self.sent))
    def clear(self):pass
connect=lambda *a,**k:Stream()
PowerRequest=Mock()
faces=NS(take_join=lambda:None,context=lambda:'',scene=NS(take=lambda now:None),expression=NS(take=lambda now:None))
events=NS(take=lambda **kw:None)
screen_context=lambda:''
workspace=NS(panels=[],pending=[])
deck=NS(view=None)
visuals=Meter()
hangup=asyncio.Event()
entry_field=None
busy_jobs={}
side_tasks=set()
IDLE=30
reports=[]
health.support=reports.append
original=asyncio.create_subprocess_exec
async def injected(*args,**kw):
    proc=await original(*args,**kw)
    if args[0]=='pacat' and os.environ.get('FAIL_AUDIO'):
        asyncio.get_running_loop().call_later(0.65,proc.send_signal,19)
    return proc
asyncio.create_subprocess_exec=injected
async def run():
    await health.audio(); print('aec',health.aec,flush=True)
    try:await live_session('fake',NS(progress='',updates=asyncio.Queue(),build_events=deque(),build=False),NS(stdout=Mic()),config())
    except VoiceStreamEnded:pass
    print(reports)
    result=wifi_bridge.support_data(reports[-1],4)
    assert result['api_code']=='immutable_field_update'
    if os.environ.get('FAIL_AUDIO'):assert reports[-1].get('fallback')
    else:assert not reports[-1].get('fallback')
    assert result['played_ms']>=7450 and result['discarded_ms']==0
    print('result',result,flush=True)
with tempfile.TemporaryDirectory() as tmp:
    runtime=keyfile=Path(tmp)
    asyncio.run(run())
    if os.environ.get('FAIL_AUDIO'):
        assert health.direct_speaker
        visuals=Meter()
        reports.clear()
        asyncio.run(run())
