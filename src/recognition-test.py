"""Local-only synthetic descriptors. No camera or personal profiles required."""
import ast,json,unittest,tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import numpy as np
with tempfile.TemporaryDirectory() as folder,patch.object(Path,'home',return_value=Path(folder)):
    import faces

class Recognition(unittest.TestCase):
    def setUp(self):
        self.now=100.
        clock=patch.object(faces.time,"monotonic",side_effect=lambda:self.now)
        clock.start()
        self.addCleanup(clock.stop)
        self.a,self.b,self.c=np.eye(128,dtype=np.float32)[:3]
        faces._reset("unavailable")
        faces._profiles={"Alex":self.a,"Sam":self.b}
        faces._enabled=True
        faces._seen.clear()

    def observe(self,data,n=1):
        with patch.object(faces,"_extract",return_value=data):
            for _ in range(n):
                self.now+=1.
                faces.observe(b"frame")
        return json.loads(faces.context() or '{}')

    def test_group(self):
        self.observe(("single",self.a),3)
        self.assertEqual(faces.arrival(),"Alex")
        data=("multiple",[self.b,self.a,self.c])
        self.assertEqual(self.observe(data)["camera_left_to_right"],[None]*3)
        self.assertEqual(self.observe(data,2)["camera_left_to_right"],["Sam","Alex",None])
        self.assertIn("Sam, Alex, unidentified",faces.handle("Who can you see?"))
        self.assertEqual(faces.arrival(),"Sam")
        self.assertIsNone(faces.arrival())
        self.assertEqual(faces.command("Jill, can you identify the people you see?"),("status",))
        self.assertEqual(faces.command("Who can you see in the room?"),("status",))
        self.assertIsNone(faces.unknown_token())
        self.assertTrue(faces.handle("remember my face as Alex").startswith("Blocked"))
        self.assertEqual(self.observe(("multiple",[self.a,self.b,self.c]))["camera_left_to_right"],[None]*3)
        self.assertEqual(self.observe(("multiple",[self.a,self.b,self.c]),2)["camera_left_to_right"],["Alex","Sam",None])
        self.assertIsNone(faces.arrival())
        self.now+=4
        self.assertFalse(faces.context())

    def test_ambiguity(self):
        self.assertFalse(any(self.observe(("multiple",[self.a,self.a,None]),3)["camera_left_to_right"]))
        self.assertEqual(self.observe(("single",self.b),3)["name"],"Sam")
        self.assertEqual(self.observe(("absent",None)),{"presence":"absent"})
        self.observe(("single",self.c),3)
        self.assertTrue(faces.unknown_token())
        self.observe(("multiple",[self.a,None]))
        self.assertIsNone(faces.unknown_token())

    def test_call(self):
        f=next(n for n in ast.parse(Path("agent.py").read_text()).body if getattr(n,'name','')=='camera_active')
        h=SimpleNamespace(load="",backoff=0,capture=lambda s:False)
        ns=dict(admin_active=lambda:False,health=h,faces=faces,time=faces.time,status='talk')
        exec(compile(ast.Module(body=[f],type_ignores=[]),"agent.py","exec"),ns)
        self.assertTrue(ns['camera_active']())
        h.load="cpu"
        self.assertFalse(ns['camera_active']())
        h.load=""
        faces._enabled=False
        self.assertFalse(ns['camera_active']())

if __name__=="__main__":unittest.main()
