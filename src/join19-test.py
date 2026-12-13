"""Synthetic call sequences: recognise an added face, never a lost label."""
import numpy as np
import tempfile,os
from unittest.mock import patch
with tempfile.TemporaryDirectory() as root,patch.dict(os.environ,HOME=root):
    import faces as f
    a,b,c=np.eye(128,dtype=np.float32)[:3]
    f._profiles={"Alex":a}
    now=[1000.]
    def frame(*group,repeat=1):
        state=("absent",None) if not group else ("single",group[0]) if len(group)==1 else ("multiple",list(group))
        with patch.object(f,'_extract',return_value=state):
            for i in range(repeat):
                now[0]+=1
                f.observe(b'frame')
                f.arrival()
    def restart(*group):
        f.end_call()
        f._visits.clear()
        f._reset('absent')
        now[0]+=1000
        f.start_call()
        frame(*group,repeat=8)
        assert not f.take_join()
    with patch.object(f.time,"monotonic",side_effect=lambda:now[0]):
        restart(a)
        with patch.object(f,'_extract',return_value=('single',b)):
            for _ in range(8):
                now[0]+=1
                f.observe(b'frame')
                assert not f.arrival() and not f.opening_token()
        assert not f.take_join()
        restart(a)
        frame(b)
        frame(a,repeat=4)
        assert not f.take_join()
        frame(b,repeat=12)
        assert not f.take_join()
        frame(repeat=5)
        frame(b,repeat=6)
        assert not f.take_join()
        restart(a,b)
        frame(a,c,repeat=9)
        assert not f.take_join()
        restart(a)
        near=.22*a+np.sqrt(1-.22**2)*b
        frame(a,near)
        frame(a,b,repeat=8)
        assert not f.take_join()
        restart(a)
        frame(a,b,repeat=4)
        assert not f.take_join()
        frame(a)
        assert not f.take_join()
        frame(a,b,repeat=5)
        assert f.take_join()==('group',None)
        assert not f.take_join() and not f.unknown_token()
        frame(a,c,repeat=8)
        assert not f.take_join()
        f.end_call()
        assert f._join_watch is None
        restart(a)
        frame(a,b,repeat=5)
        now[0]+=2
        assert not f.take_join()
        restart()
        frame(b,repeat=6)
        kind,t=f.take_join()
        assert kind=='solo' and t and f.mark_asked(t)
        frame(a)
        assert f.introduce('Sam',t).startswith('Blocked')
        restart(a)
        frame(a,b,repeat=6)
        frame(a,None)
        assert not f.take_join()
        restart(a)
        frame(b,a,repeat=5)
        assert f.take_join()==('group',None)
        print('Known blip, sustained mismatch, missing frames, count, threshold, stability, departure, ambiguity, one-shot and binding passed')

# Detection can still be tested locally. It cannot publish to a live call.
from pathlib import Path
source=Path("agent.py").read_text()
assert "faces.take_join()" not in source and "Confirmed newcomer cue" not in source
print("No newcomer event sent to voice")
