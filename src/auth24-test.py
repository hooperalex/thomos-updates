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
project.mkdir()
header=b"POST /codex/start HTTP/1.1\r\nHost: 127.0.0.1:8090\r\nOrigin: http://127.0.0.1:8090\r\nX-ThomOS: device\r\n\r\n"
async def run():
    global status
    onboarding.STATE=""
    assert await account_request(header.replace(b"Origin: http",b"Origin: other"),"start") is None
    assert await account_request(header.replace(b'POST',b'GET'),"start") is None
    status="talk"
    assert b'busy' in await account_request(header,"start")
    status="sleep"
    keyfile.write_text("voice-unchanged")
    requests=[]
    async def fake_rpc(self,method,params):
        requests.append((method,params))
        if method=="account/login/start":
            assert params==dict(type='chatgptDeviceCode')
            account_file.write_text("fake")
            self.login_event.set_result(dict(loginId="one",success=True))
            return dict(verificationUrl=device_url,userCode="DEMO-ONLY",loginId="one")
        if method=="account/read":return dict(account=dict(type="chatgpt"))
        if method=="model/list":return dict(data=[dict(model="test-default",isDefault=True)])
        if method=="thread/start":return dict(thread=dict(id="mock"))
        if method=="account/logout":account_file.unlink()
    async def fake_open(self,mode):
        assert mode
        account_home.mkdir(exist_ok=True)
        self.chatgpt=mode
        self.directory=runtime/"scratch"
    with patch.object(Codex,'connect',fake_open),patch.object(Codex,'call',fake_rpc):
        await account_request(header,"start")
        await pair_job
        assert pair_state=={"state":"connected"} and linked() and not account_file.stat().st_mode&0o077
        w=Codex()
        await w.start("voice-unchanged","build a site")
        assert w.active_model=="test-default" and "voice-unchanged" not in str(requests)
        await w.close()
        assert linked()
        await account_request(header,"logout")
        await pair_job
        assert not linked() and keyfile.read_text()=="voice-unchanged"
    waits=[]
    async def wait(t):
        waits.append(t)
        if len(waits)==3:raise asyncio.CancelledError
    with patch.object(Path,'is_file',return_value=True),patch.object(asyncio,'sleep',wait),patch.object(health,'check',AsyncMock(side_effect=[OSError(),'up to date'])) as poll:
        try:await catch_up()
        except asyncio.CancelledError:pass
        assert waits[0]==40 and all(299<t<=300 for t in waits[1:]) and poll.await_count==2
asyncio.run(run())
print('Pairing, origin, busy, model fallback, logout, key isolation, update retries and 300s cadence passed')
