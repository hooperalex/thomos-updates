"""No devices, network, power operations or root privileges required."""
import unittest,asyncio
from unittest.mock import patch,AsyncMock
import health,wifi_bridge

class Recovery(unittest.TestCase):
    def test_frozen(self):
        clock=health.Playback()
        clock.check(0,100,100)
        clock.check(30,100,100)
        clock.check(31,1100,100)
        clock.check(34,1300,100)
        with self.assertRaises(TimeoutError):clock.check(36,1300,100)

    def test_moving(self):
        clock=health.Playback()
        for pos in range(50):clock.check(pos,1000+pos*20,pos*20)

    def test_capture(self):
        with patch.object(health.time,'monotonic',return_value=123):
            self.assertTrue(health.capture('sleep'))
            self.assertFalse(health.capture('talk'))
            with patch.object(health,'camera_until',127):
                self.assertTrue(health.capture('talk'))
                with patch.object(health,'backoff',130):self.assertFalse(health.capture('talk'))

    def test_audio(self):
        self.assertEqual(health.nodes('1 speakers.monitor\n2 actual_input'),['actual_input'])
        with patch.object(health,'command',AsyncMock(return_value='1 output.monitor')):
            self.assertFalse(asyncio.run(health.audio()))

    def test_recovery(self):
        with patch.object(health,'command',AsyncMock(return_value='')),patch.object(health,'audio',AsyncMock(return_value=True)),patch.object(asyncio,'sleep',AsyncMock()):
            self.assertTrue(asyncio.run(health.reset()))
            self.assertFalse(asyncio.run(health.reset()))

    def test_power(self):
        with patch.object(wifi_bridge,'fixed',return_value=True) as command:
            for name,op in [('shutdown','poweroff'),('reboot','reboot')]:
                self.assertTrue(wifi_bridge.handle(dict(action=name))['ok'])
                command.assert_called_with('/usr/bin/systemctl','--no-block',op)
            self.assertFalse(wifi_bridge.handle(dict(action='shell'))['ok'])
            self.assertEqual(command.call_count,2)

if __name__=='__main__':unittest.main()
