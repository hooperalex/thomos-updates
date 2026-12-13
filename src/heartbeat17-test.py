"""Isolated timer, voice-gate and facial cue regression checks."""
from types import SimpleNamespace as NS
import tempfile,asyncio,ast,time,os,json,sys
from pathlib import Path
from unittest.mock import Mock
import numpy as np
with tempfile.TemporaryDirectory() as tmp:
    os.environ['HOME']=tmp
    import faces
    e=faces.Expression()
    v,w=np.eye(2)
    for i in (1,3):e.observe(v,'downcast',i)
    assert not e.take(3)
    e.observe(w,'downcast',5)
    assert not e.take(5)
    e.observe(w,'downcast',7)
    e.observe(w,'downcast',9)
    assert e.take(9)=='downcast'
    assert not e.take(10)
    for i in (11,13,15):e.observe(w,'smiling',i)
    assert not e.take(15)
    assert not e.take(135)
    e.clear()
    assert not e.take(140)
    if os.getenv("CHECK_FER"):
        faces.load_expression()
        assert faces.expression_score(np.full((112,112,3),128,np.uint8)) is None
        print('Local expression model loaded, neutral control passed')
    module=ast.parse(Path('agent.py').read_text())
    pairing=lambda:False
    selected=[n for n in module.body if getattr(n,'name','') in ('heartbeat','worker_finished','listen_local')]
    exec(compile(ast.Module(body=selected,type_ignores=[]),'agent.py','exec'))
    worker_resume=0.
    admin_active=lambda:False
    work_signal=asyncio.Event()
    keyfile=Path(tmp)
    status="sleep"
    health=NS(load='')
    onboarding=NS(STATE='')
    background=set()
    quiet_until=0
    journal=NS(claim_work=Mock(return_value=None),prepare_followup=Mock(return_value=''))
    async def test():
        global REVIEW_INTERVAL
        REVIEW_INTERVAL=1800
        task=asyncio.create_task(heartbeat())
        await asyncio.sleep(.05)
        assert journal.claim_work.call_count==1
        work_signal.set()
        await asyncio.sleep(.05)
        assert journal.claim_work.call_count==2 and not journal.prepare_followup.called
        task.cancel()
        await asyncio.gather(task,return_exceptions=True)
        REVIEW_INTERVAL=.05
        task=asyncio.create_task(heartbeat())
        await asyncio.sleep(.08)
        assert journal.prepare_followup.call_count==1
        task.cancel()
        await asyncio.gather(task,return_exceptions=True)
    asyncio.run(test())
    print('Event dispatch, delayed review and transient expression filtering passed')

# Emulate streaming partials without a microphone or wake-word package.
sys.modules["openwakeword.model"]=Mock()
import wake
detector=wake.Detector.__new__(wake.Detector)
detector.legacy=Mock()
detector.legacy.predict.return_value={'jarvis':1.}
detector.rec=Mock()
detector.rec.AcceptWaveform.return_value=False
detector.words='hey jill'
detector.matches=0
detector.floor=25.
detector.last_partial=""
detector.quiet=detector.peak=0
for candidate,expected in [('hey jill',0),('hey jim',0),('they said hey jill',0),('hey jill',0),('hey jill',0),('hey jill',1)]:
    detector.rec.PartialResult.return_value=json.dumps(dict(partial=candidate))
    assert wake.score(detector,bytes(2560))==expected
detector.legacy.predict.assert_not_called()
print("Named wake confirmation and legacy suppression passed")

detector.rec.PartialResult.return_value=json.dumps(dict(partial='they will'))
detector.rec.FinalResult.return_value=json.dumps(dict(result=[dict(word='they'),dict(word='will')]))
assert not wake.score(detector,bytes([0,4])*1280)
for _ in range(4):assert not wake.score(detector,bytes(2560))
detector.rec.Reset.assert_called_once()
detector.rec.PartialResult.return_value=json.dumps(dict(partial='hey jill'))
assert [wake.score(detector,bytes([0,4])*1280) for _ in range(3)]==[0,0,1]
print('Fresh utterance after a short pause passed')
