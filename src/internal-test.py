"""Offline only. No disk discovery, mounts, firmware commands or device access."""
import importlib.util
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch
import shutil
import tempfile
import unittest

spec=importlib.util.spec_from_file_location("internal",Path(__file__).with_name("internal-install.py"))
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
target="/dev/nvme0n1p4"
esp="/dev/nvme0n1p1"
source="/dev/sda1"
uuid="abcdefab-eabc-1234-8888-abbbaabbbbaa"
status="BootCurrent: 0008\nBootOrder: 0001,0004\nBoot0001* Windows Boot Manager\nBoot0004* Linux"
registered=status+"\nBoot0008* Jarvis Assistant HD(1,GPT,...)/File("+m.LOADER+")"


class Test(unittest.TestCase):
    def setUp(self):
        self.rows=[
            dict(path="/dev/sda",type="disk",tran="usb"),
            dict(path=source,type="part",pkname="/dev/sda"),
            dict(path="/dev/nvme0n1",type="disk",pttype="gpt",tran="nvme",ro=False,rm=False),
            dict(path=target,pkname="nvme0n1",type="part",parttype=m.LINUX_TYPE,fstype="ext4",uuid=uuid,ro=False),
            dict(path=esp,pkname="nvme0n1",type="part",parttype=m.ESP_TYPE,fstype="vfat",ro=False)
        ]
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root=Path(folder.name)
        self.data=self.root/"data"
        self.data.mkdir()
        self.efi=self.root/"esp"
        (self.efi/"EFI"/"Microsoft").mkdir(parents=True)
        (self.root/"live").mkdir()
        for name in m.FILES:(self.root/"live"/name).write_bytes(b"mock")

    def test_validation(self):
        args=(source,target,esp,["boot=live"])
        self.assertEqual(m.plan(self.rows,*args),("/dev/nvme0n1",uuid))
        with self.assertRaises(ValueError):m.plan(self.rows,source,target,esp,["boot=live","jarvis.internal"])
        for n,key,value in [(0,"tran","sata"),(2,"tran","usb"),(2,"rm",True),(3,"mountpoints",["/"]),
                            (3,"fstype","ntfs"),(4,"parttype",m.LINUX_TYPE),(4,"uuid",uuid)]:
            rows=[r.copy() for r in self.rows]
            rows[n][key]=value
            with self.assertRaises(ValueError):m.plan(rows,*args)
        self.assertIn("jarvis.internal",m.config(uuid))
        self.assertEqual(m.order(status),["0001","0004"])
        self.assertEqual(m.entry(registered),"0008")

    def test_no_overwrite(self):
        m.check_empty(self.data,self.efi)
        existing=self.data/".hidden"
        existing.touch()
        with self.assertRaises(ValueError):m.check_empty(self.data,self.efi)
        with self.assertRaises(FileExistsError):m.copy_checked(self.root/"live/vmlinuz",existing)
        existing.unlink()
        (self.efi/"EFI/Jarvis").mkdir()
        with self.assertRaises(ValueError):m.check_empty(self.data,self.efi)

    def test_mock_dry_run(self):
        @contextmanager
        def fake_mount(device,path,fs,write=False):
            self.assertFalse(write)
            yield self.data if device==target else self.efi
        def fake_run(*argv):
            if argv==("efibootmgr","-v"):return status
            self.assertEqual(argv[0],"grub-mkstandalone")
            argv[argv.index("-o")+1].write_bytes(b"loader")
        temp=tempfile.TemporaryDirectory
        with (patch.object(m,"MEDIUM",self.root),patch.object(m,"mounted",fake_mount),
              patch.object(m,"run",fake_run),patch.object(m,"inventory",return_value=("/dev/nvme0n1",uuid)),
              patch.object(Path,"read_text",return_value="1"),
              patch.object(m.tempfile,"TemporaryDirectory",side_effect=lambda dir:temp(dir=self.root)),
              patch.object(m,"agree",side_effect=ValueError("Cancelled"))):
            m.install(target,esp,["boot=live"],False)
            with self.assertRaisesRegex(ValueError,"Cancelled"):m.install(target,esp,["boot=live"],True)
        self.assertFalse(list(self.data.iterdir()))
        self.assertEqual([p.name for p in (self.efi/"EFI").iterdir()],["Microsoft"])

    def test_default_gate(self):
        (self.root/"jarvis-live").mkdir()
        (self.root/"jarvis-live/filesystem.squashfs").touch()
        active=registered.replace("0001,0004","0001,0004,0008")
        with (patch.object(m,"MEDIUM",self.root),patch.object(m,"run",return_value=active),
              patch.object(m,"confirm",side_effect=ValueError("Cancelled")) as confirmation,
              patch.object(m,"reorder") as reorder):
            with self.assertRaises(ValueError):m.make_default(["boot=live"])
            with self.assertRaises(ValueError):m.make_default(["boot=live","jarvis.internal"])
            reorder.assert_not_called()
            confirmation.side_effect=None
            m.make_default(["boot=live","jarvis.internal"])
            reorder.assert_called_once_with(["0001","0004","0008"],["0008","0001","0004"])


if __name__=="__main__":unittest.main()
