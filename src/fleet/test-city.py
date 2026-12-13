import os,sys,tempfile,sqlite3,json,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import onboarding,wifi_bridge,server
from unittest.mock import patch
with tempfile.TemporaryDirectory() as td,patch.dict(os.environ,HOME=td):
    assert not onboarding.fleet_city()
    db=sqlite3.connect(Path(td)/'.jarvis.sqlite')
    db.execute('create table entries(kind,name,value)')
    for source,expected in [('Sydney, New South Wales, Australia','Sydney'),('melbourne','Melbourne'),('sao paulo','São Paulo'),('123 Secret Street, Sydney',None),('private@example.com',None)]:
        db.execute('delete from entries')
        db.execute("insert into entries values('memory','weather location',?)",(source,))
        db.commit()
        code=onboarding.fleet_city()
        state=wifi_bridge.presence_data(dict(activity='idle',worker='verified',city=code),13,b'test')
        assert source not in json.dumps(state)
        msg='v13 idle verified abcdef123456'+(' c'+state['city'] if 'city' in state else '')
        node=dict(name=state['device'],target=dict(oid='sample',messageHeadline=msg))
        data={'release':{'latestRelease':{'tagName':'v13'}}}
        for p in server.PILOTS:
            data['p'+p]=dict(isPrivate=True,pushedAt='2026-12-13T03:00:00Z',refs=dict(pageInfo=dict(hasNextPage=False),nodes=[node] if p=='001' else []))
        now=int(time.time())
        snapshot=server.snapshot(server.ingest(data,dict(prior={'002':None}),now),now)
        assert snapshot['devices'][0]['city']==expected,(expected,snapshot)
    db.execute('delete from entries')
    db.commit()
    assert not onboarding.fleet_city()
    db.close()
assert 'city' not in wifi_bridge.presence_data(dict(activity='idle',worker='verified',city='unsanitised'),13,b'test')
print('Saved city, city change, diacritics, missing, invalid and forgotten city passed')
