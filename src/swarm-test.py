"""Offline regression checks. No microphones, cloud, keys or physical disks."""
from pathlib import Path
import unittest, tempfile, os
from unittest.mock import patch
import reflection as f, release as r, hotkeys

class Pilot(unittest.TestCase):
    def test_repeat(self):
        with tempfile.TemporaryDirectory() as t, patch.dict(os.environ,XDG_RUNTIME_DIR=t):
            base=Path(__file__).parent
            for kind in f.RULES:
                flag=Path(t)/('thomos-'+kind)
                for count in [1,2]:
                    f.begin()
                    f.note('untrusted')
                    f.note(kind)
                    f.note(kind)
                    batch=f.end()
                    self.assertEqual(batch,[kind])
                    f.reflect(batch,Path(t),base)
                    self.assertEqual(flag.exists(),count==2)
            self.assertEqual(f.tuning('camera_pressure',8),16)
            self.assertEqual(f.tuning('browser_timeout',10),15)
    def test_no_arbitrary_source(self):
        with tempfile.TemporaryDirectory() as t:
            base=Path(t)
            p=base/'health.py'
            p.write_text('secret="private"\nif now-self.since>4:pass')
            self.assertNotIn('private',f.proposal('speaker_stall',base))
            p.write_text('changed=True')
            self.assertIsNone(f.proposal('speaker_stall',base))
    def test_private_transport(self):
        with tempfile.TemporaryDirectory() as t, patch.object(r,'ROOT',Path(t)),patch.object(r.subprocess,'run') as run:
            for i in range(2):r.push('speaker_stall','sample')
            self.assertEqual(run.call_count,4)
            self.assertIn('thomos-proposals-001',run.call_args.args[0][2])
            self.assertNotIn('signing.pem',str(run.call_args))
    def test_keys(self):
        with patch.object(hotkeys.pwd,'getpwnam'),patch.object(hotkeys.subprocess,'run') as run:
            hotkeys.perform('up')
            self.assertEqual(run.call_args.args[0][-1],'5%+')
            hotkeys.perform('down')
            self.assertEqual(run.call_args.args[0][-1],'5%-')
            hotkeys.perform('mute')
            self.assertEqual(run.call_args.args[0][-1],'toggle')
            hotkeys.perform('recovery')
            self.assertEqual(run.call_args.args[0],['/usr/bin/chvt','2'])

if __name__=='__main__':unittest.main()
