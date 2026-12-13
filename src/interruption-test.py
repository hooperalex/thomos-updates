"""Debian null sink, simulated live server, no external calls or recordings."""
from pathlib import Path
exec(Path("jitter-test.py").read_text().split("async def run():")[0])
gate=BargeIn()
# A correlated speaker echo and a single tap must not trigger local barge-in.
for i in range(24):assert not gate.feed(pcm,True,1+i*.02)
other=(np.sin(np.arange(480)*2*np.pi*620/24000)*6000).astype('<i2').tobytes()
assert not gate.feed(other,True,1.5)
assert gate.feed(bytes(960),True,1.52)==False
for i in range(200):assert not gate.feed(other,True,2+i*.02)
assert not gate.confirm(6.,True,"...")
assert gate.confirm(6.02,True,"Wait")
assert not gate.confirm(6.10,True," please")
assert not gate.feed(other,True,6.18)
assert not gate.confirm(6.20,True," a")
assert not gate.confirm(6.30,True," minute.")
assert not gate.confirm(7.,True,"Hello")
for n,t in enumerate(("yeah","mm-hmm","right","no, I meant Thursday","don't stop","a bus stop","stopwatch","cancel the build")):
    assert not gate.confirm(8+n,True,t)
assert not gate.confirm(18.,True,"Ji","Jill")
assert not gate.confirm(18.1,True,"ll, st","Jill")
assert gate.confirm(18.2,True,"op","Jill")
assert not gate.confirm(18.25,True," talking","Jill")
assert gate.quiet
assert not gate.confirm(19.,True,"what is next") and not gate.quiet
for t in ("wait","stop","pause","stop talking","please be quiet"):
    assert gate.speech_stop(t) and not gate.cancel_work(t)
for t in ("cancel the task","stop working","cancel that","stop the build"):
    assert gate.cancel_work(t) and not gate.speech_stop(t)
clock=PlaybackClock()
assert clock.render(pcm)==speaker_pcm(pcm)
clock.discard_until=20
assert clock.interrupted(pcm)
resumed=clock.render(other)
assert len(resumed)==len(other) and resumed[240:]==speaker_pcm(other)[240:]
assert clock.render(other)==speaker_pcm(other)
gate=BargeIn()
assert not gate.confirm(1.,False,"Hello")
assert gate.confirm(2.,True,"Stop") and gate.feed(bytes(960),False,2.01)
assert not gate.feed(bytes(960),False,2.25)

# User transcript during the first 450 ms, below local speech threshold.
# Old speech continues arriving after the interruption. A new answer follows.
sent=[]
spoken=os.getenv("SPOKEN","Wait")
messages=[]
class Call(Stream):
    async def send(self,msg):
        obj=json.loads(msg)
        if obj["type"]=="session.input_audio.append":sent.append(1)
        else:messages.append(obj)
    async def __aiter__(self):
        def packet(frames):
            return json.dumps(dict(type='session.output_audio.delta',delta=base64.b64encode(pcm*frames).decode()))
        yield packet(45)
        await asyncio.sleep(.32)
        for delta in (["St","op"," talking"] if spoken=="Stop talking" else [spoken]):
            yield json.dumps(dict(type="session.input_transcript.delta",delta=delta))
        if spoken in ("Stop talking","Wait"):
            yield json.dumps(dict(type="session.delegation.created",delegation={"id":"voice-only"}))
        await asyncio.sleep(.05)
        yield packet(10)
        await asyncio.sleep(.45)
        yield packet(30)
        await asyncio.sleep(.64)
        yield '{"type":"session.closed"}'
class Quiet:
    async def readexactly(self,n):
        await asyncio.sleep(.02)
        return bytes(n)
connect=lambda *a,**k:Call()
slides=NS(control=lambda t:None,normal=str.lower)
PowerRequest=lambda:NS(pending=None)
events.activity=lambda:None
wake=NS(preferred_name=lambda:'Jill')
deck.discard_cues=Mock()
director=Mock()
visuals.levels=deque()
visuals.mode="both"
shortcut=lambda t:None
scroll_request=briefing_request=display_intent=workspace.needs_context=lambda text:False
fast_read=lambda text:False
dispatch_delay=lambda *a:.20
vault=NS(command=lambda t:None)
listener=Mock()
journal=Mock()
companion=Mock(chime=AsyncMock())
power_command=lambda t:False
health.visual_request=lambda t:False
async def run():
    assert subprocess.check_output(['pactl','get-default-sink']).strip()==b'auto_null'
    worker=NS(progress="",turn="building",updates=asyncio.Queue(),build_events=deque(),build=False,submit=Mock())
    await live_session("fake",worker,NS(stdout=Quiet()),config())
    worker.submit.assert_not_called()
    assert worker.turn=="building"
    assert not any(m["type"]=="session.commentary.append" for m in messages)
    if spoken in ("Stop talking","Wait"):
        assert any(m.get("delegation_id")=="voice-only" for m in messages)
    result=reports[-1]
    print(result)
    if spoken in ("yeah","mm-hmm","no I meant Thursday"):
        assert result["discarded_ms"]==0 and result["written_ms"]==1700
        deck.discard_cues.assert_not_called()
        return
    assert result["discarded_ms"]>=200
    assert result["played_ms"]>=1660
    assert result["written_ms"]>=600
    assert result["received_ms"]==1700 and len(sent)>50
    deck.discard_cues.assert_called_once()
with tempfile.TemporaryDirectory() as tmp:
    runtime=keyfile=Path(tmp)
    asyncio.run(run())
