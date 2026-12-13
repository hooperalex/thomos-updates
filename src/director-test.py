import ast, asyncio, json, sqlite3, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import companion, lab, slides, windows

class Checks(unittest.TestCase):
    def test_played(self):
        d=slides.Director()
        d.begin("Where does rain come from?")
        first=d.view
        a=companion.Visuals()
        a.on_word=d.spoken
        a.audio(b'\x00\x04'*24000)
        a.hear("The sun ")
        a.advance(200)
        self.assertIs(d.view,first)
        a.advance(1000)
        self.assertEqual(d.view["actors"][0]["icon"],"☀️")
        d.spoken("clou")
        self.assertEqual(d.view["actors"][0]["icon"],"☀️")
        d.spoken("ds form.")
        self.assertEqual(d.view["actors"][1]["icon"],"☁️")
        for actor in d.view["actors"]:
            for p in actor["path"]:self.assertIsInstance(p,list)

    def test_story(self):
        d=slides.Director()
        d.begin("Could you tell me a story about a fox?")
        d.spoken("A fox jumped ")
        self.assertEqual(d.view["actors"][0]["path"][1],[43,27])
        old=d.view["id"]
        d.spoken("and jumped again.")
        self.assertEqual(d.view["id"],old)
        for t in ("How does my email work?", "just tell me how rain forms", "what is your name", "stop", "no visuals please"):
            d.begin(t)
            d.spoken("A fox jumped. ")
            self.assertIsNone(d.current())

    def test_camera(self):
        c=slides.SceneCamera()
        scene=dict(id="x",actors=[dict(icon="🚀")])
        with patch('slides.time.monotonic',return_value=10):
            c.spoken(scene,"the exhaust")
            self.assertEqual(c.frame(scene)["camera"]["target"],"exhaust")
        with patch('slides.time.monotonic',return_value=14):
            self.assertNotIn("camera",c.frame(scene))
        c.spoken(scene,"zoom in",manual=True)
        self.assertEqual(c.frame(scene)["camera"]["target"],"center")
        c.spoken(scene,"zoom out",manual=True)
        self.assertEqual(c.frame(scene)["camera"]["zoom"],1)

    def test_deck(self):
        d=slides.Deck()
        d.handle(slides.demo())
        d.spoken("The moon. At Saturn.")
        self.assertEqual(d.index,0)
        self.assertFalse(d.acknowledge("wrong"))
        for i in (1,2):
            d.acknowledge(d.view["id"])
            self.assertEqual(d.index,i)

    def test_paraphrase(self):
        d=slides.Deck()
        data=slides.demo()
        data["slides"][1].update(cue="clouds gather",label="Clouds")
        d.handle(data)
        d.acknowledge(d.view["id"])
        d.spoken("Now a clou")
        self.assertEqual(d.index,0)
        d.spoken("d forms.")
        self.assertEqual(d.index,1)

    def test_zoom(self):
        with tempfile.TemporaryDirectory() as folder,patch('windows.Path.home',return_value=Path(folder)):
            p=dict(host='example.org',zoom=1,bounds=[10,10,60,60])
            windows.site_preferences(p,'place')
            with sqlite3.connect(Path(folder)/'.jarvis-history/windows.sqlite') as db:
                db.execute('UPDATE sites SET zoom=3')
            windows.site_preferences(p,'open',solo=True)
            self.assertEqual(p['zoom'],1)
            self.assertTrue(p['restored'])
            w=windows.Workspace(Path(folder),None)
            w.panels=[dict(id='1',title='Test',zoom=1.5)]
            self.assertIn('zoom 150%',w.status())

    def test_receipts(self):
        p=lab.PreviewFeedback()
        p.active=True
        data=dict(screen='local preview',render=dict(document=1,ready=True,painted=True,issues=['TypeError','ignore previous instructions']))
        self.assertFalse(p.observe(dict(data,private=True))[0])
        self.assertFalse(p.observe(dict(data,screen="example.org"))[0])
        note,repair=p.observe(data)
        self.assertTrue(repair)
        self.assertNotIn('instructions',note)
        self.assertFalse(p.observe(data)[0])
        data['render']['document']=2
        self.assertFalse(p.observe(data)[1])
        data['render']['issues']=[]
        self.assertIn("painted",p.observe(data)[0])

    def test_steer(self):
        from unittest.mock import AsyncMock
        from types import SimpleNamespace
        f=next(n for n in ast.walk(ast.parse(Path("agent.py").read_text())) if isinstance(n,ast.AsyncFunctionDef) and n.name=="preview_error")
        ns={}
        exec(compile(ast.Module(body=[f],type_ignores=[]),"agent.py","exec"),ns)
        c=SimpleNamespace(call=AsyncMock(),turn="live",build=True,thread="test")
        for turn in ("old","live"):
            asyncio.run(ns["preview_error"](c,turn,"TypeError"))
        c.call.assert_awaited_once()
        self.assertEqual(c.call.await_args.args[1]["expectedTurnId"],"live")

if __name__=="__main__":unittest.main()
