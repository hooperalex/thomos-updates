import tempfile, unittest, asyncio, sys, types, json, io
from unittest.mock import patch, AsyncMock
from pathlib import Path
from cryptography.exceptions import InvalidTag
import vault


class VaultTests(unittest.TestCase):
    def test_sealed(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'login.enc'
            data={'https://example.test':['alice','testpassword']}
            key='vault phrase test'
            vault.save(path,key,data,None)
            first=path.read_bytes()
            self.assertNotIn(b'testpassword',first)
            self.assertNotIn(b'alice',first)
            self.assertEqual(path.stat().st_mode & 0o777,0o600)
            self.assertEqual(vault.unlock(path,key),(data,first))
            with self.assertRaises(InvalidTag):vault.unlock(path,'different phrase')
            with self.assertRaises(ValueError):vault.save(path,key,{},None)
            vault.save(path,key,{},first)
            self.assertEqual(vault.unlock(path,key)[0],{})
            path.write_bytes(first[:-1]+bytes([first[-1]^1]))
            with self.assertRaises(InvalidTag):vault.unlock(path,key)

    def test_scope(self):
        for bad in ('http://example.test','https://alice@example.test','https://example.test/login','https://example.test:65536'):
            with self.assertRaises(ValueError):vault.origin(bad)
        for op,text in zip(vault.MODES,['save my login','use my saved login','delete my credentials','list my logins']):
            self.assertEqual(vault.command(text),op)

    def test_flow(self):
        async def run():
            key='vault phrase test'
            site='https://example.test'
            with tempfile.TemporaryDirectory() as d, patch.object(vault,'FILE',Path(d)/'vault'), patch.dict(sys.modules,dict(dictation=types.SimpleNamespace(say=AsyncMock()))), patch.object(vault,'spell',AsyncMock(side_effect=[key,key,'alice','pwd','pwd',key,key,key,'yes'])), patch.object(asyncio,'create_subprocess_exec') as spawn:
                async def call(mode,s):
                    stdin=io.BytesIO()
                    stdin.drain=AsyncMock()
                    stdout=types.SimpleNamespace(readline=AsyncMock(side_effect=[json.dumps({'origin':s}).encode(),b'entered\n']))
                    spawn.return_value=types.SimpleNamespace(returncode=0,stdin=stdin,stdout=stdout)
                    await vault.manage('vault_'+mode,None,None)
                    return stdin.getvalue()
                await call('save',site)
                for s in ('https://sub.example.test','https://example.test:8443'):
                    self.assertFalse(await call('fill',s))
                with patch.object(vault,'spell',AsyncMock(return_value=key)):
                    self.assertEqual(json.loads(await call('fill',site)),[site,'alice','pwd'])
                await call('delete',site)
                self.assertEqual(vault.unlock(vault.FILE,key)[0],{})
        asyncio.run(run())


if __name__=='__main__':unittest.main()
