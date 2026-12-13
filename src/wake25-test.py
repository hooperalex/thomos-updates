import tempfile,sys,os,asyncio,subprocess
from pathlib import Path
from unittest.mock import MagicMock
d=tempfile.TemporaryDirectory()
os.environ['HOME']=os.environ['XDG_RUNTIME_DIR']=d.name
for name in ('openwakeword','openwakeword.model','webrtcvad','vosk','cv2','websockets','websockets.asyncio','websockets.asyncio.client','websockets.exceptions','onnxruntime'):sys.modules[name]=MagicMock()
sys.path.insert(0,os.getcwd())
__name__='test'
exec(compile(Path('agent.py').read_text().replace('/opt/voice/home.html','home.html'),'agent.py','exec'))
from unittest.mock import patch,AsyncMock
header=b'POST /wake-tap HTTP/1.1\r\nOrigin: http://127.0.0.1:8090\r\nHost: 127.0.0.1:8090\r\nX-ThomOS: wake\r\n\r\n'
async def test():
    global status
    onboarding.STATE=""
    keyfile.touch()
    mic=MagicMock(returncode=0)
    reads=0
    async def audio(n):
        nonlocal reads
        global status
        reads+=1
        if reads==2:
            assert await request_wake_tap(header.replace(b'POST',b'GET')) is None
            assert await request_wake_tap(header.replace(b'Origin: http',b'Origin: other')) is None
            status="talk"
            assert b'busy' in await request_wake_tap(header)
            status="sleep"
            assert b'check_mic' in await request_wake_tap(header)
            health.command.return_value="Mute: no\n"
            assert b'accepted' in await request_wake_tap(header)
            assert b'busy' in await request_wake_tap(header)
        assert reads<=2
        return bytes(n)
    mic.stdout.readexactly=audio
    with patch.dict(globals(),microphone=AsyncMock(return_value=mic)),patch.object(health,'command',AsyncMock(return_value='Mute: yes')),patch.object(events,'take',return_value=None),patch.object(wake,'score',return_value=0):
        assert await listen_local(MagicMock(words='hey jill'))
        assert wake_source=='home tap' and not arrival_event and tap_listener is None
        assert b'busy' in await request_wake_tap(header)
asyncio.run(test())
print('Home tap, origin, mute, active call, single dispatch and cleanup passed')
