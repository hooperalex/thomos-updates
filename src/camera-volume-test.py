"""Offline post-install checks with a generated MJPEG stream and simulated PipeWire."""
import asyncio,sys,time,unittest
from unittest.mock import patch,Mock
import health,onboarding

class Checks(unittest.IsolatedAsyncioTestCase):
    async def test_preview(self):
        stream=onboarding.Preview()
        start=asyncio.create_subprocess_exec
        async def synthetic(*args,**kw):
            return await start('ffmpeg','-v','error','-re','-f','lavfi','-i','testsrc=size=640x480:rate=5','-threads','1','-f','mjpeg','-',**kw)
        faces=Mock()
        faces.setup_preview.return_value=['ok']
        with patch.object(onboarding.Path,'glob',return_value=['fake']),patch.object(asyncio,'create_subprocess_exec',synthetic),patch.dict(sys.modules,faces=faces):
            t=time.monotonic()
            try:
                self.assertEqual(stream.poll(None),{})
                await asyncio.sleep(.8)
                self.assertEqual(stream.poll(None),{})
                while not (data:=stream.poll(None)) and time.monotonic()-t<6:await asyncio.sleep(.1)
                self.assertGreaterEqual(time.monotonic()-t,1.5)
                self.assertIn('image',data)
                self.assertIn('error',await stream.capture(-1))
                self.assertEqual((await stream.capture(data['frame']))['faces'],['ok'])
                self.assertTrue(faces.setup_preview.call_args.args[0].startswith(b'\xff\xd8'))
            finally:await stream.stop()
            self.assertFalse(stream.frames)
    async def test_volume(self):
        calls=[]
        async def fake(_,action,*args):
            calls.append((action,*args))
            return {'list':'1 alsa_output\n2 thomos_speaker','get-default-sink':'thomos_speaker',
                    'get-sink-volume':'front-left: 64000 / 96%','get-sink-mute':'Mute: no'}.get(action,'')
        with patch.object(health,'command',fake):
            await health.volume('up')
            self.assertIn(('set-sink-volume','alsa_output','100%'),calls)
            self.assertIn(('set-sink-mute','thomos_speaker','0'),calls)
            await health.volume('down')
            self.assertIn(('set-sink-volume','alsa_output','89%'),calls)
            await health.volume('mute')
            self.assertIn(('set-sink-mute','alsa_output','toggle'),calls)
if __name__=='__main__':unittest.main()
