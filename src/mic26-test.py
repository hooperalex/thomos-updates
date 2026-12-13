import asyncio,time,sys,math,types
import numpy as np
from unittest.mock import patch,AsyncMock
from fleet import server
import health,wifi_bridge
def signal(rate,hz,amp):
    return (amp*np.sin(2*np.pi*hz*np.arange(rate//50)/rate)).astype('<i2').tobytes()
for path in ['wake',24000]:
    rate=24000
    m=health.input_path(path)
    silent=bytes(rate//25)
    assert m.process(silent)==silent
    for _ in range(15):m.process(silent)
    quiet=signal(rate,210,180)
    for _ in range(7):out=m.process(quiet)
    assert np.std(np.frombuffer(out,'<i2'))>300
    assert np.std(np.frombuffer(m.process(quiet,True),'<i2'))<150
    loud=signal(rate,200,32767)
    assert np.max(np.abs(np.frombuffer(m.process(loud),'<i2')) )<=30000
    assert m.summary()[-1]==1
    start=time.monotonic()
    for _ in range(500):m.process(quiet)
    print(rate,'Hz',round((time.monotonic()-start)*2,3),'ms per 20ms input')
report=health.mic_report()
assert health.mic_report()[0]==0 and len(report)==14
req=dict(action='presence',activity='idle',worker='unchecked',mic=report,detector='armed')
device=wifi_bridge.presence_data(req,26,b'fake')
assert device['mic']==report
for bad in (['text']*14,[0]*13,[-999]*14):
    assert 'mic' not in wifi_bridge.presence_data(dict(req,mic=bad),26,b'fake')
now=int(time.time())
data={'release':{'latestRelease':{'tagName':'v26'}}}
for p in server.PILOTS:data['p'+p]=dict(isPrivate=True,pushedAt='2026-12-13T00:00:00Z',refs=dict(pageInfo=dict(hasNextPage=False),nodes=[]))
msg='v26 idle unchecked abcdef123456 warmed q'+','.join(map(str,report))+' m20800'+',0'*24
data['p001']['refs']['nodes'].append(dict(name=device['device'],target=dict(oid='x',message=msg+'\n',messageHeadline=msg[:68]+'…')))
row=server.snapshot(server.ingest(data,dict(sync=now-1,prior={'002':None}),now),now)['devices'][0]
assert row['mic']==report and len(row['meter'])==25 and row['recentMic']['call']['levels']==report[7:]
async def test():
    listing='1 output.monitor\n2 thomos_mic\n3 builtin\n4 usb'
    with patch.object(health,'command',AsyncMock(side_effect=[listing,'Mute: yes'])) as cmd:
        assert await health.source_choice('builtin',True)=='builtin' and cmd.await_count==2
    with patch.object(health,'command',AsyncMock(side_effect=[listing,'Mute: no','Mute: no',''])):
        assert await health.source_choice('builtin',True)=='usb'
asyncio.run(test())
print('Signal, echo headroom, clipping, mute, source selection, private report and full dashboard parsing passed')
