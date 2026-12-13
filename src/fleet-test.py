"""Run with python3 -B outputs/fleet-test.py. Never touches real devices or keys."""
import base64
import json
from pathlib import Path
import runpy
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import release as r

admin=runpy.run_path(str(Path(__file__).with_name("fleet-admin.py")))


class FleetTest(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root=Path(folder.name)
        self.secret=self.root/"admin.key"
        self.public=self.root/"admin.pub"
        subprocess.run(["openssl","genpkey","-algorithm","RSA","-out",self.secret],capture_output=True,check=True)
        subprocess.run(["openssl","pkey","-in",self.secret,"-pubout","-out",self.public],check=True)
        for key,value in dict(PUBLIC=self.public,ROOT=None,APP=None,REPORT=None).items():
            scope=patch.object(r,key,value)
            scope.start()
            self.addCleanup(scope.stop)
        self.data=self.root/"personal.sqlite"
        self.data.write_bytes(b"unchanged")
        self.body=dict(version=7,files={"agent.py":base64.b64encode(b"print(7)").decode()},
                       stage="pilot",targets=["canary"])

    def device(self,device,role):
        root=self.root/device
        root.mkdir(exist_ok=True)
        r.ROOT=root
        r.REPORT=root/"runtime"
        r.APP=root/"app"
        r.APP.mkdir(exist_ok=True)
        target=r.APP/"agent.py"
        if not target.exists():target.write_bytes(b"old")
        r.enroll(device,role)
        return target

    def send(self,body,idle=True,checks=()):
        raw=r.canonical(body)
        sig=subprocess.check_output(["openssl","dgst","-sha256","-sign",self.secret],input=raw)
        with patch.object(r,"idle",return_value=idle),patch.object(r,"restart",return_value=None),patch.object(r,"healthy",side_effect=checks):
            r.process(raw,sig)
        self.assertEqual(self.data.read_bytes(),b"unchanged")
        return json.loads((r.ROOT/"receipt.json").read_text())

    def promote(self,receipt):
        return admin["promote"](self.body,receipt,self.root/"canary"/"device.pub","canary",["blue","green"])

    def test_fleet(self):
        old=self.device("canary","pilot")
        self.send(self.body)
        self.send(self.body,idle=False)
        self.assertEqual(old.read_bytes(),b"old")
        rehearsal=self.send(self.body,checks=[True,True])
        self.assertEqual(old.read_bytes(),b"old")
        self.assertEqual(r.version(),0)
        with self.assertRaises(ValueError):self.promote(rehearsal)
        passed=self.send(self.body,checks=[True])
        self.assertEqual(r.version(),7)
        stable=self.promote(passed)
        passed=json.loads(json.dumps(passed))
        passed["receipt"]["version"]=8
        with self.assertRaises(subprocess.CalledProcessError):self.promote(passed)
        blue=self.device("blue","stable")
        for invalid in (self.body,dict(stable,version=8),dict(stable,files={"agent.py":"eD0x"}),
                        dict(stable,targets=["green"]),admin["manifest"](stable)):
            self.assertEqual(self.send(invalid)["receipt"]["state"],"failed")
        self.send(stable)
        self.send(stable,checks=[True])
        self.assertEqual(blue.read_bytes(),b"print(7)")
        green=self.device("green","stable")
        self.send(stable)
        self.send(stable,checks=[False,True])
        self.assertEqual(green.read_bytes(),b"old")
        self.assertEqual(r.version(),0)
        keys=self.root/"keys"
        receipts=self.root/"receipts"
        keys.mkdir()
        receipts.mkdir()
        for name in ("canary","blue","green"):
            (keys/(name+".pub")).write_bytes((self.root/name/"device.pub").read_bytes())
            (receipts/(name+".json")).write_bytes((self.root/name/"receipt.json").read_bytes())
        status={x["device"]:x["state"] for x in admin["inventory"](keys,receipts)}
        self.assertEqual(status,dict(canary="installed",blue="installed",green="rollback"))

    def test_pilot_recovery_failure(self):
        self.device("canary","pilot")
        self.send(self.body)
        failed=self.send(self.body,checks=[True,False])
        self.assertEqual(failed["receipt"]["state"],"rollback")
        self.assertFalse(failed["receipt"]["recovery"])
        with self.assertRaises(ValueError):self.promote(failed)


if __name__=="__main__":unittest.main()
