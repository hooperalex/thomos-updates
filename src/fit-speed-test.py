"""Exercise the hands-free command path independently of hardware."""
import ast, asyncio, re, unittest, tempfile
from pathlib import Path
from unittest.mock import AsyncMock
import slides, companion, windows, faces, wifi_bridge

ns=dict(globals())
src=ast.parse(Path("agent.py").read_text())
src.body=[n for n in src.body if getattr(n,"name",None) in {
    "dispatch_delay","command_delay","fast_read","scroll_request","briefing_request","local_explanation","shortcut"}]
exec(compile(src,"agent.py","exec"),ns)

class Tests(unittest.TestCase):
    def test_delay(self):
        t=dict(ns)
        ns.update(ticket_command=lambda x:False,power_command=lambda x:x=='shutdown',shortcut=lambda x:None)
        try:
            for text,route in [('Zoom to fit','fit'),('What’s the weather?'.replace('’',"'"),None),('Scroll down',''),('Who can you see?','face'),('Show me my tasks','form')]:
                d=ns['dispatch_delay'](text,route,False,True)
                print(text,d)
                self.assertLessEqual(d,.34)
            self.assertEqual(ns['dispatch_delay']('shutdown','power',True,True),.85)
            self.assertEqual(ns['dispatch_delay']('Add milk to my shopping list','form',False,True),1.25)
        finally:ns.update(t)

    def test_zoom(self):
        with tempfile.TemporaryDirectory() as root:
            w=windows.Workspace(Path(root),None)
            ns["workspace"]=w
            self.assertEqual(ns['shortcut']("Zoom to fit."),"fit")
            w.panels=[dict(id="1",host="example.org",title="Site",zoom=2,manualZoom=True)]
            w.current="1"
            w.refresh=AsyncMock(return_value="Displayed.")
            for text in ("zoom to fit","fit the page to the screen","it's way too zoomed in","reset zoom"):
                self.assertEqual(ns['shortcut'](text),"windows",text)
                self.assertEqual(w.command(text)['action'],"fit")
                asyncio.run(w.handle(w.command(text)))
                self.assertNotIn("manualZoom",w.panels[0])
                self.assertEqual(w.panels[0]["zoom"],1)

    def test_local(self):
        for t in ("why is the sky blue","what is a planet","how do bees make honey","why do dogs bark"):
            self.assertTrue(ns["local_explanation"](t),t)
        for t in ("tell me about the news","what is a stock price today","show me a dog","tell me a story about a bee","compare a dog and a cat"):
            self.assertFalse(ns["local_explanation"](t),t)

    def test_report_on_request(self):
        r=wifi_bridge.support_data(dict(fault="requested",stage="playback",cuts=3,max_packet_gap_ms=175,
            peak_buffer_ms=500,transcript="private",audio="private",frame="private"),8)
        self.assertEqual((r["cuts"],r["max_packet_gap_ms"],r["peak_buffer_ms"]),(3,175,500))
        self.assertFalse({"transcript","audio","frame"} & r.keys())

    def test_report(self):
        r=wifi_bridge.support_data(dict(fault="slow_reply",stage="playback",max_reply_ms=4200,reply_count=2,slow_replies=1,text="secret"),7)
        self.assertNotIn("text",r)
        self.assertEqual(r["max_reply_ms"],4200)

if __name__=="__main__":unittest.main()
