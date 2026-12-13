import tempfile,sys,os,asyncio,subprocess
from pathlib import Path
from unittest.mock import MagicMock
d=tempfile.TemporaryDirectory()
os.environ['HOME']=os.environ['XDG_RUNTIME_DIR']=d.name
for name in ('openwakeword','openwakeword.model','webrtcvad','vosk','cv2','websockets','websockets.asyncio','websockets.asyncio.client','websockets.exceptions','onnxruntime'):sys.modules[name]=MagicMock()
sys.path.insert(0,os.getcwd())
__name__='test'
exec(compile(Path('agent.py').read_text().replace('/opt/voice/home.html','home.html'),'agent.py','exec'))
from unittest.mock import patch,AsyncMock
import wifi_bridge as bridge
from fleet import server
import urllib.error
r=reflection
assert task_model('Open the news')==r.MINI
assert task_model('Show me how to debug this app')==r.ASTRA
assert task_model('compare these offers')==r.ASTRA
assert task_model('continue',r.ASTRA)==r.ASTRA
assert changed_context({'display':'hello'},{'display':'hello'})==''
assert changed_context({'display':'hello'},{'display':''})=='No current display.'
assert worker_fault('codex_byok_restricted_by_api_credit_promo')=='benefit'
assert r.price(r.ASTRA,(1000,600,300,30))==5240
def review(**fields):
    result={k:v[0] for k,v in r.CHOICES.items()}
    result["correction"]="none";result.update(summary="OK",**fields)
    return json.dumps(result)
for initial,model in [(review(),r.NANO),(review(outcome='failed'),r.MINI),(review(issue='task',correction='missed'),r.ASTRA)]:
    with patch.object(r,'respond',side_effect=[initial,review()]) as send:
        rows=[['operation','failed']]*3 if model==r.ASTRA else []
        assert r.review_call(rows,'fake')['engine']==model
        assert send.call_args_list[0].kwargs['model']==r.NANO
        if model!=r.NANO:assert 'preliminary summary' in send.call_args.args[2]
with patch.object(r,'respond',side_effect=[urllib.error.HTTPError('',404,'',{},None),review()]):
    assert r.review_call([], 'dummy')['engine']==r.MINI
async def capture():
    # Test that every saved command reaches the wake classifier and a stuck
    # null stream reopens. A user mute must not be undone.
    keyfile.touch()
    model=MagicMock(words='hey jill')
    m=MagicMock(returncode=0,wake_device='physical')
    m.stdout.readexactly=AsyncMock(side_effect=[bytes(3840)]*375+[bytes([1])*3840])
    mic=AsyncMock(return_value=m)
    with patch.dict(globals(),microphone=mic),patch.object(wake,'score',side_effect=lambda _,data:int(any(data))),patch.object(events,'take',return_value=None),patch.object(health,'source_choice',AsyncMock(return_value='physical')),patch.object(health,'command',AsyncMock(side_effect=['physical','Mute: no']*2)):
        assert await listen_local(model)
        assert mic.await_count==2 and wake_health=='armed'
asyncio.run(capture())
with patch.object(r,'meter') as charge:
    m=r.CodexMeter()
    def event(included):
        return dict(tokenUsage=dict(total=dict(inputTokens=included,cachedInputTokens=600,cacheWriteInputTokens=300,outputTokens=30)))
    m.update(event(1000),r.ASTRA,False)
    m.update(event(1000),r.ASTRA,False)
    m.update(event(1100),r.ASTRA,True)
    assert charge.call_count==2
    assert charge.call_args_list[0].kwargs==dict(codex=5240)
    assert charge.call_args_list[1].kwargs==dict(background=800)
r.voice_start()
r.voice_end(60)
r.voice_end(60)
r.meter(codex=200,background=50,images=1)
r._writer.submit(lambda:None).result()
values=r.totals()
assert len(values)==25 and values[1:4]==[50000,200,50] and values[1:13]==values[13:]
req=dict(worker='benefit',activity='idle',meter=values,detector='armed')
report=bridge.presence_data(req,23,b'test')
assert report['meter']==values
for invalid in ([False]*25,[1]*24,[-1]*25,['private']*25):
    assert 'meter' not in bridge.presence_data(dict(req,meter=invalid),23,b'test')
msg='v23 idle benefit abcdef123456 warmed m'+','.join(map(str,values))
repos={'release':{'latestRelease':{'tagName':'v23'}}}
for p in server.PILOTS:repos['p'+p]=dict(isPrivate=True,pushedAt='2026-12-13T00:00:00Z',refs=dict(pageInfo=dict(hasNextPage=False),nodes=[]))
repos['p001']['refs']['nodes'].append(dict(name=report['device'],target=dict(oid='x',messageHeadline=msg)))
record=server.ingest(repos,dict(prior={'002':None}),int(time.time()))
item=server.snapshot(record,int(time.time()))['devices'][0]
assert item['meter']==values and item['detector']=='armed'
print('Routing, summary escalation, wake stream recovery, usage deduplication, persistence, privacy and dashboard ingestion passed')
