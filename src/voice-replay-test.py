import asyncio, json, tempfile, os, time
from pathlib import Path
from unittest.mock import MagicMock, patch, AsyncMock
from types import SimpleNamespace
import agent as a
class Replay:
    close_code=1000
    async def __aenter__(self):return self
    async def __aexit__(self,*args):pass
    async def recv(self):return '{"type":"session.started"}'
    async def send(self,msg):
        obj=json.loads(msg)
        if obj["type"]=="session.commentary.append":
            assert "Saved Jill" in obj["content"],obj["content"][:50]
            self.ms=round(1000*(time.monotonic()-self.start))
            self.finished.set()
    async def __aiter__(self):
        for chunk in ["Can we change you"," to Jill"," rather than Jack?"]:
            self.start=time.monotonic()
            yield json.dumps(dict(type="session.input_transcript.delta",delta=chunk))
            await asyncio.sleep(.02)
        await asyncio.wait_for(self.finished.wait(),3)
        a.hangup.set()
async def config():return {"audio":{"output":{"voice":"cedar"}}}
async def main():
    r=Replay()
    r.finished=asyncio.Event()
    a.connect=lambda *args,**kwargs:r
    a.journal=MagicMock()
    a.keyfile=Path.home()
    a.stop_process=AsyncMock()
    a.wake.preferred_name.cache_clear()
    a.wake.phrase("Jill")
    speaker=MagicMock()
    speaker.stdin.transport.get_extra_info.side_effect=OSError
    speaker.stderr=asyncio.StreamReader()
    worker=a.Codex()
    with patch.object(asyncio,'create_subprocess_exec',AsyncMock(return_value=speaker)):
        await a.live_session("fake",worker,SimpleNamespace(stdout=asyncio.StreamReader()),config())
    assert not hasattr(worker,'proc')
    assert a.wake.preferred_name()=="Jill" and a.preferred_voice()=="marin"
    print("Local replay, final fragment to saved setting confirmation",r.ms,"ms, no worker")
with tempfile.TemporaryDirectory() as tmp,patch.dict(os.environ,HOME=tmp):
    asyncio.run(main())
