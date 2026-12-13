"""Voice command routing and signed staging, without contacting a release server."""
import ast, re, tempfile, types, fcntl
from pathlib import Path
from unittest.mock import patch
import release, wifi_bridge
slides=types.SimpleNamespace(normal=lambda s:" ".join(re.findall(r"\w+",s.casefold())))
tree=ast.parse(Path('agent.py').read_text())
exec(compile(ast.Module(body=[n for n in tree.body if getattr(n,'name','') in ('identity_text','maintenance')],type_ignores=[]),'agent.py','exec'))
for name in ('Jack','Jill'):
    wake=types.SimpleNamespace(preferred_name=lambda:name)
    for phrase in ('check for updates','pull updates now','update yourself','check for ThomOS updates','are you up to date','pull the latest update'):
        assert maintenance(f'Hey {name}, can you {phrase}?')=='pull_release',phrase
    assert maintenance('Check for Debian updates')=='updates'
    for text in ('update my email','give me a news update','do not update yourself','get updates on the weather'):
        assert not maintenance(text)
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    inbox=root/'inbox'
    inbox.mkdir()
    release.ROOT=root
    release.CONFIG=Path('thomos-release-url')
    release.trusted=lambda p:True
    def verify(raw,sig):
        if raw!=sig:raise ValueError()
        return int(raw),{}
    release.verified=verify
    def pull(sig,raw=None):
        with patch('wifi_bridge.subprocess.run',side_effect=[types.SimpleNamespace(stdout=v) for v in [sig,raw or sig]]):
            return wifi_bridge.pull_release(release)
    (root/'version').write_text('13')
    (root/'checked').touch()
    assert 'up to date' in pull(b'13')
    assert 'No downgrade' in pull(b'12')
    assert 'queued' in pull(b'14')
    assert 'queued' in pull(b'14')
    assert 'No changes' in pull(b'15',b'16')
    assert 'Keeping' in pull(b'13')
    assert (inbox/'release.json').read_bytes()==b'14' and release.version()==13
    with patch('wifi_bridge.subprocess.run',side_effect=OSError):
        assert 'download' in wifi_bridge.pull_release(release)
    with (root/'lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        assert 'busy' in pull(b'15')
    (root/'device.json').write_text('{"role":"pilot"}')
    assert 'managed' in pull(b'15')
print('Both assistants, signed staging, stale feed, offline, tamper, contention and enrollment checks passed')
