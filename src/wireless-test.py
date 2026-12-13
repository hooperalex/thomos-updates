"""Offline fixtures only. No real credentials, devices, system services or updates."""
import asyncio,importlib.util,io,json,os,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import onboarding,test_key as key,wifi_drivers as wifi
s=importlib.util.spec_from_file_location('install',Path(__file__).with_name('internal-install.py'))
m=importlib.util.module_from_spec(s);s.loader.exec_module(m)

class Test(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.base=Path(d.name).resolve()
        self.saved=self.base/'private/test-key'
        self.runtime=self.base/'voice-key'
        self.marker=self.base/'thomos-installed'
        self.marker.touch()
        for a,b,c in ((key,'INSTALLED',self.marker),(key,'SAVED',self.saved),(onboarding,'ROOT',self.base)):
            fixture=patch.object(a,b,c);fixture.start();self.addCleanup(fixture.stop)
        self.k=b'sk-'+b'0'*40
    def test_boot(self):
        key.replace_validated(self.runtime,self.k)
        self.runtime.unlink()
        self.assertEqual(self.saved.stat().st_mode&0o777,0o600)
        for response in (True,None):
            with patch.object(onboarding,'valid',return_value=response) as check:
                self.assertEqual(onboarding.identify(self.runtime),'profile')
                check.assert_called_once_with(self.k)
            self.assertEqual(key._read(self.saved),self.k)
        with patch.object(onboarding,'valid',return_value=False):
            self.assertEqual(onboarding.identify(self.runtime),'key')
            self.assertFalse(self.saved.exists())
            self.assertFalse(self.runtime.exists())
        key.replace_validated(self.runtime,b'sk-'+b'1'*40)
        self.assertFalse(key._flag(self.runtime).exists())
        self.assertFalse(key.rejected(self.k,self.runtime))
    def test_transfer(self):
        if os.getuid()==0:self.skipTest('fixture requires ordinary account')
        (self.base/'home/voice').mkdir(parents=True)
        (self.base/'JARVIS.KEY').write_bytes(self.k.ljust(512))
        with patch.object(m,'MEDIUM',self.base):
            self.assertTrue(m.transfer_key(self.base))
            (self.base/'JARVIS.KEY').write_bytes(b'sk-'+b'2'*40)
            self.assertTrue(m.transfer_key(self.base))
        self.assertEqual(key._read(self.base/'home/voice/.config/jarvis/test-key'),self.k)
    def test_hardware(self):
        root=self.base/'bus/pci/devices'
        for n,v,d,cls in (('wifi','14e4','4359','028000'),('audio','8086','1e20','040300')):
            p=root/n;p.mkdir(parents=True)
            for name,val in [('vendor',v),('device',d),('class',cls),('subsystem_device','0607')]:
                (p/name).write_text('0x'+val)
        param=self.base/'module/snd_hda_intel/parameters/power_save'
        param.parent.mkdir(parents=True);param.write_text('10')
        with patch.object(wifi,'SYS',self.base),patch.object(wifi,'command') as cmd:
            cards=wifi.start()
            self.assertEqual(param.read_text(),'0')
            cmd.assert_any_call(['modprobe','b43'])
            self.assertEqual(cards,[('14e4','4359','0607','unbound')])
            self.assertEqual(wifi.packages(cards),[])
            self.assertEqual(wifi.packages([('8086','','',''),('10ec','','','')]),['firmware-iwlwifi','firmware-realtek'])
    def test_wizard(self):
        with patch('builtins.input',side_effect=AssertionError):
            self.assertEqual(m.pick([('one','title')]),'one')
        with patch('builtins.input',return_value='2'):
            self.assertEqual(m.pick([('one','x'),('two','y')]),'two')
        with patch('builtins.input',return_value=''),patch.object(sys.stdin,'isatty',return_value=True):
            with self.assertRaises(ValueError):m.agree('erase')
    def test_busy(self):
        with patch.object(wifi,'STATE',self.base),patch.object(wifi,'idle',return_value=False),patch.object(wifi,'command') as cmd:
            wifi.update()
            cmd.assert_not_called()
if __name__=='__main__':unittest.main()
