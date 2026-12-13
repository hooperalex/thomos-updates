import tempfile,sys,os,asyncio,subprocess
from pathlib import Path
from unittest.mock import MagicMock
d=tempfile.TemporaryDirectory()
os.environ['HOME']=os.environ['XDG_RUNTIME_DIR']=d.name
for name in ('openwakeword','openwakeword.model','webrtcvad','vosk','cv2','websockets','websockets.asyncio','websockets.asyncio.client','websockets.exceptions','onnxruntime'):sys.modules[name]=MagicMock()
sys.path.insert(0,os.getcwd())
__name__='test'
exec(compile(Path('agent.py').read_text().replace('/opt/voice/home.html','home.html'),'agent.py','exec'))
from unittest.mock import patch
async def run_frames():
    global status,camera_frame,camera_stamp
    status="listen"
    calls=0
    async def tick(delay):
        nonlocal calls
        global camera_frame,camera_stamp
        calls+=1
        if calls==600:raise StopAsyncIteration
        camera_frame=str(calls).encode()
        camera_stamp=time.monotonic()
        faces.scene.due=0
    camera_frame=b"first"
    camera_stamp=time.monotonic()
    with patch.object(faces,'_enabled',True),patch.object(faces,'_storage_error',False),patch.object(faces,'_net',object()),patch.object(faces,'objects_enabled',return_value=True),patch.object(faces,'_extract',return_value=('single',np.eye(128)[0])) as detect,patch.object(faces,'detect_objects',return_value=['book']) as objects,patch.object(asyncio,'sleep',tick):
        try:await recognize()
        except StopAsyncIteration:pass
        assert detect.call_count==600 and objects.call_count==600,(detect.call_count,objects.call_count)
with patch.object(Codex,'start') as start,patch.object(Codex,'submit') as submit,patch.object(reflection,'respond') as respond,patch.object(subprocess,'run') as run,patch.object(urllib.request,'urlopen') as url:
    asyncio.run(run_frames())
    for mode in ('greeting','photo','face','objects','expression'):
        sid=journal.begin()
        journal.record("wake source","face arrival")
        journal.record("assistant","Hello")
        journal.record("performance","{}")
        if mode!='greeting':
            journal.record('user',mode)
            task=journal.start_task(mode)
            journal.record(mode,'handled',task)
            journal.finish(task,'completed')
        assert journal.end() and journal.pending_review() is None
        with journal._transaction() as db:
            assert db.execute("SELECT count(*) FROM events WHERE session=? AND kind='review'",(sid,)).fetchone()[0]==1
    for mock in (start,submit,respond,run,url):mock.assert_not_called()
    sid=journal.begin()
    journal.record("user","Can we check the news?")
    journal.end()
    assert journal.pending_review()[0]==sid
    import urllib.error
    respond.side_effect=urllib.error.HTTPError("test",429,"limited",{},None)
    try:reflection.review_call([], 'dummy')
    except urllib.error.HTTPError:pass
    assert reflection.reviews_paused()
    respond.assert_called_once()
    run.assert_not_called()
print("600 simulated frames, 600 face and object passes, zero Codex starts, zero HTTP or process calls. Local-only journal and review backoff passed.")
