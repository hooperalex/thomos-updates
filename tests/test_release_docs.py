"""Test app-only, complete and partial releases without publishing anything."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from release_docs import render,select

def release(n,usb=True):
    tag=f'v{n}'
    image=f'ThomOS-{tag}-x86_64-UEFI.img'
    names=['release.sig','release.json']+([image,image+'.sha256'] if usb else [])
    return dict(tag_name=tag,draft=False,prerelease=False,body='### Highlights\n- Test feature\n',
                assets=[dict(name=name,state='uploaded',size=2200000000) for name in names])


class ReleaseDocs(unittest.TestCase):
    def test_publication(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            files=['README.md','USB-START.md','guide/README.md','demo/start.html']
            for f in files:
                (root/f).parent.mkdir(exist_ok=True)
                (root/f).write_bytes((ROOT/f).read_bytes())
            for app,usb in [(900,899),(900,900),(901,900)]:
                latest=release(app,app==usb)
                render(latest,[release(usb)],root)
                before=[(root/f).read_text() for f in files]
                render(latest,[release(usb)],root)
                self.assertEqual(before,[(root/f).read_text() for f in files])
                self.assertIn(f'Latest app · v{app}',before[0])
                self.assertIn('Test feature',before[0])
                self.assertIn(f'Confirm **v{app}**',before[1])
                for i in (0,1,3):
                    self.assertIn(f'/download/v{usb}/ThomOS-v{usb}-x86_64-UEFI.img',before[i])
                self.assertIn('2.20 GB',before[3])
                self.assertIn(f'App v{app} release notes',before[3])

    def test_skip_incomplete_images(self):
        app=release(900)
        app['assets'].pop()
        self.assertEqual(select(app,[dict(release(899),draft=True),release(898)])[1],'v898')
        for invalid in [dict(app,tag_name='../bad'),dict(app,draft=True),dict(app,prerelease=True),dict(app,assets=[])]:
            with self.assertRaises(ValueError):select(invalid,[release(898)])

if __name__=='__main__':unittest.main()
