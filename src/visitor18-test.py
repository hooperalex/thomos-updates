"""Synthetic face sequences, no camera, account or network needed."""
import os,tempfile,ast,re,time,json
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace as NS
import numpy as np
with tempfile.TemporaryDirectory() as root,patch.dict(os.environ,HOME=root):
    import faces as f
    a,b=np.eye(128,dtype=np.float32)[:2]
    clock=[1000.]
    def see(v,n=3):
        data=('single',v) if v is not None else ('absent',None)
        with patch.object(f,'_extract',return_value=data):
            for _ in range(n):
                clock[0]+=1
                f.observe(b'frame')
    tree=ast.parse(Path('agent.py').read_text())
    exec(compile(ast.Module(body=[item for item in tree.body if getattr(item,'name','')=='associate'],type_ignores=[]),'agent.py','exec'))
    faces=f
    slides=NS(normal=lambda s:' '.join(re.findall(r'\w+',s.casefold())))
    with patch.object(f.time,'monotonic',side_effect=lambda:clock[0]):
        see(a,2)
        assert not f.arrival() and not f.opening_token()
        see(a,1)
        assert f.arrival(defer_unknown=True) is None
        assert f.arrival()=='?' and not f.arrival()
        first=f.opening_token()
        assert first and f.mark_asked(first)
        assert not f.opening_token() and not f.mark_asked(first)
        see(a,6)
        assert not f.arrival()
        see(None,1)
        see(a)
        assert not f.arrival() and not f.opening_token()
        assert f.introduce("Sam",first).startswith("Blocked")
        see(b)
        assert f.arrival()=='?'
        second=f.opening_token()
        assert second!=first and f.mark_asked(second)
        job=NS(started=clock[0],visitor=second,answering=True,introduction='No')
        assert associate(job,'No').startswith('Blocked')
        see(a)
        assert not f.arrival() and not f.opening_token()
        job.introduction="Sam"
        assert associate(job,"Sam").startswith("Blocked")
        see(None,1)
        clock[0]+=601
        see(a)
        assert f.arrival()=='?' and f.opening_token()
        assert not f.STORE.exists()
        job.visitor=f.opening_token()
        job.started=clock[0]
        assert f.mark_asked(job.visitor)
        assert associate(job,"Sam").startswith("Saved")
        see(a)
        assert json.loads(f.context())['name']=='Sam' and not f.opening_token()
        assert f.command('Can you see my face?')==('status',)
        with patch.object(f,'_extract',return_value=('multiple',[a,b])):
            for _ in range(3):clock[0]+=1;f.observe(b'group')
        assert not f.opening_token()
        f.handle('disable face recognition')
        assert not f._visits and not f.enabled()
        print('First lock, cooldown, occlusion, refusal, swap, return, enrollment, group and disable passed')
