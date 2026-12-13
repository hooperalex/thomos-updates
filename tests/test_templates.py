"""Run with python3 -B tests/test_templates.py from a clean checkout."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import widgets
import orb_mcp


class Screens(unittest.TestCase):
    def setUp(self):
        home=tempfile.TemporaryDirectory()
        self.addCleanup(home.cleanup)
        env=patch.dict(os.environ,HOME=home.name,USERPROFILE=home.name)
        env.start()
        self.addCleanup(env.stop)
        self.addCleanup(widgets.clear)

    def test_native_display(self):
        args=dict(action="compose",template="email",data=dict(subject="Trip",body="Bring water"))
        self.assertIn("Bring water",widgets.handle(args))
        self.assertEqual(widgets.current["rows"],[["body","","Bring water"]])
        self.assertIn("Trip",widgets.handle(dict(action="read")))
        self.assertTrue(widgets.handle(dict(action="next")).startswith("Blocked:"))
        self.assertTrue(widgets.handle(dict(action="compose",template="email",data={})).startswith("Blocked:"))
        self.assertEqual(widgets.current["title"],"Trip")
        widgets.handle(dict(action="dismiss"))
        self.assertIsNone(widgets.current)

    def test_install(self):
        cmd=[sys.executable,"-B",str(ROOT/"src/template_setup.py"),"install",str(ROOT/"templates/reading.json")]
        subprocess.run(cmd,check=True,capture_output=True)
        self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
        self.assertEqual(list(widgets.catalogue("chapter")),["reading"])
        args=dict(book="A",chapter="1",question="Why?",finished=False)
        self.assertEqual(len(widgets.compose("reading",args)["rows"]),3)
        bad=widgets.template_dir()/"note.json"
        bad.write_text('{"name":"note","parts":[]}')
        self.assertEqual(widgets.catalogue()["note"],widgets.BUILTINS["note"])

    def test_validation(self):
        for update in [{"part":"html"},{"key":"title"},{"css":"color:red"},{"optional":"yes"}]:
            with self.assertRaises(ValueError):
                widgets.validate_template(dict(name="card",parts=[dict(part="title",key="title"),dict(dict(part="body",key="text"),**update)]))
        for data in [dict(title="A",body="x"*361),dict(title="A",body="Text",hidden="x")]:
            with self.assertRaises(ValueError):widgets.compose("note",data)
        with self.assertRaises(ValueError):widgets.compose("packing",dict(title="Trip",towel="false",water=True))

    def test_device_stdio(self):
        result=subprocess.run([sys.executable,"-B",str(ROOT/"src/widgets.py"),"--mcp"],
            input=json.dumps(dict(jsonrpc="2.0",method="tools/list",id=1))+"\n",
            capture_output=True,text=True,check=True,timeout=10)
        self.assertEqual(json.loads(result.stdout)["result"],orb_mcp.dispatch("tools/list",{}))

    def test_stdio(self):
        calls=[("initialize",{"protocolVersion":"2025-11-25"}),("tools/list",{}),
               ("resources/read",{"uri":orb_mcp.URI}),
               ("tools/call",dict(name="list_templates",arguments=dict(query="note"))),
               ("tools/call",dict(name="show_template",arguments=dict(template="note",data=dict(title="Hello",body="World")))),
               ("tools/call",dict(name="show_template",arguments={})),
               ("tools/call",dict(name="show_markdown",arguments=dict(text="- One\n- Two")))]
        payload="".join(json.dumps(dict(jsonrpc="2.0",id=i,method=m,params=p))+"\n" for i,(m,p) in enumerate(calls))
        run=subprocess.run([sys.executable,"-B",str(ROOT/"src/orb_mcp.py")],input=payload,
                           capture_output=True,text=True,check=True,timeout=10)
        init,tools,resource,items,card,error,legacy=[json.loads(line)["result"] for line in run.stdout.splitlines()]
        self.assertEqual(init["protocolVersion"],"2025-11-25")
        self.assertIn("show_template",[t["name"] for t in tools["tools"]])
        self.assertIn("ui/initialize",resource["contents"][0]["text"])
        self.assertIn("note",items["structuredContent"]["templates"])
        self.assertEqual(card["content"][0]["text"],"Hello\nWorld")
        self.assertTrue(error["isError"])
        self.assertIn("pages",legacy["structuredContent"])


if __name__=="__main__":unittest.main()
