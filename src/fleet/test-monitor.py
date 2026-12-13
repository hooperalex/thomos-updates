from server import *
from copy import deepcopy
def make(n):
    data={'release':{'latestRelease':{'tagName':'v12'}}}
    for code in PILOTS:
        data['p'+code]={'isPrivate':True,'pushedAt':'2026-12-13T00:00:00Z','refs':{'pageInfo':{'hasNextPage':False},'nodes':[]}}
    data['p001']['refs']['nodes']=[dict(name='b'*24,target=dict(oid=str(n),messageHeadline='v12 voice verified abcdef123456'))]
    return data
t=1797120000
base=ingest(make(1),dict(prior={'002':None}),t)
def state(d,t):return snapshot(d,t)['devices'][0]['state']
assert state(base,t)=='Confirming'
nextdata=ingest(make(2),base,t+60)
assert state(nextdata,t+60)=='Online'
assert state(nextdata,t+151)=='Unknown'
for dt in range(90,241,30):
    nextdata=ingest(make(2),nextdata,t+dt)
    assert state(nextdata,t+dt)==('Online' if dt<240 else 'Offline')
assert state(ingest(make(3),nextdata,t+270),t+270)=='Online'
bad=make(1)
bad['p001']['refs']['nodes'][0]['target']['messageHeadline']='bad'
assert not ingest(bad,dict(prior={'001':None,'002':None}),t)['devices']
print('Freshness, clock skew, lost source, offline transition, recovery and malformed payload passed')
