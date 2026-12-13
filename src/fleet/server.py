"""Read-only loopback dashboard. Only a change of receipt proves liveness."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import json,os,re,subprocess,time,threading,datetime
from pathlib import Path

ROOT=Path(__file__).resolve().parent
CACHE=ROOT/'presence.json'
PORT=8764
PILOTS={'001':'ThinkPad pilot','002':'Friend pilot'}
STATES='verified completed missing auth billing benefit rate quota model timeout offline unconfirmed failed unchecked'.split()
PATTERN=re.compile(r'v([1-9][0-9]{0,8}) (idle|voice|setup|error) ('+'|'.join(STATES)+r') [a-f0-9]{12}(?: c([0-9a-f]{16}))?')
TTL=180
LOCK=threading.Lock()
def city_names():
    import gzip,hashlib
    places=ROOT/'cities.gz'
    if not places.exists():places=ROOT.parent/'cities.gz'
    names={}
    with gzip.open(places,'rt',encoding='utf-8') as f:
        for row in f:
            name=row.split(',',1)[0].strip()
            names[hashlib.sha256(name.encode()).hexdigest()[:16]]=name
    return names

from functools import lru_cache
city_names=lru_cache(maxsize=1)(city_names)

def fetch():
    selections=' '.join('p'+p+':repository(owner:"hooperalex",name:"thomos-proposals-'+p+'"){isPrivate pushedAt refs(refPrefix:"refs/heads/presence/",first:100){pageInfo{hasNextPage} nodes{name target{... on Commit{oid message}}}}}' for p in PILOTS)
    query='query{release:repository(owner:"hooperalex",name:"thomos-updates"){latestRelease{tagName}} '+selections+'}'
    return json.loads(subprocess.check_output(['gh','api','graphql','-f','query='+query],timeout=16,stderr=subprocess.DEVNULL))['data']

def ingest(data,previous,now):
    devices={}
    for code,label in PILOTS.items():
        repo=data['p'+code]
        if not repo['isPrivate'] or repo['refs']['pageInfo']['hasNextPage']:raise ValueError()
        pushed=int(datetime.datetime.fromisoformat(repo['pushedAt'].replace('Z','+00:00')).timestamp())
        for node in repo['refs']['nodes']:
            ref=node['name']
            target=node['target']
            headline,_,numbers=target.get('message',target.get('messageHeadline','')).strip().partition(' m')
            headline,_,audio=headline.partition(' q')
            mic=None
            if re.fullmatch(r'-?[0-9]{1,4}(?:,-?[0-9]{1,4}){13}',audio):
                values=list(map(int,audio.split(',')))
                if all(0<=m[1]<=m[0]<=3000 and 0<=m[6]<=m[0] and all(-96<=v<=0 for v in m[2:6])
                       for m in (values[:7],values[7:])):mic=values
            headline,_,detector=headline.partition(' w')
            if detector not in ('armed','silent','muted','call','unavailable','starting'):detector=None
            match=PATTERN.fullmatch(headline)
            meter=None
            if re.fullmatch(r'[0-9]{5}(?:,[0-9]{1,12}){24}',numbers):
                meter=list(map(int,numbers.split(',')))
            if not re.fullmatch('[0-9a-f]{24}',ref) or not match:continue
            ident=code+'-'+ref
            old=previous.get('devices',{}).get(ident,{})
            seen=old.get('seen',0)
            # Device clocks can be hours out. Observe head changes rather than commit dates.
            if old.get('oid')!=target['oid']:
                if previous.get('sync') and 0<=now-previous['sync']<=90:
                    seen=now
                else:seen=0
            recent=old.get('recentMic',{}).copy() if old.get('version')==int(match[1]) else {}
            if mic and seen:
                for mode,levels in [('wake',mic[:7]),('call',mic[7:])]:
                    if levels[0]:recent[mode]=dict(at=seen,levels=levels)
                    if levels[1]>=25:recent[mode+'Speech']=dict(at=seen,levels=levels)
            devices[ident]=dict(mic=mic,recentMic=recent,label=label,short=ref[:6].upper(),pilot=code,
                city=city_names().get(match[4]) if match[4] else None,version=int(match[1]),activity=match[2],worker=match[3],seen=seen,
                detector=detector,meter=meter,oid=target['oid'],first=old.get('first',now),stale=now-pushed>=TTL)
    latest=data['release']['latestRelease']['tagName']
    if not re.fullmatch(r'v\d+',latest):raise ValueError()
    prior=dict(previous.get('prior',{}))
    for code in PILOTS:
        if any(r['pilot']==code for r in devices.values()) or code in prior:continue
        try:
            refs=json.loads(subprocess.check_output(['gh','api',f'repos/hooperalex/thomos-proposals-{code}/git/matching-refs/heads/worker/'],timeout=8,stderr=subprocess.DEVNULL))
            if not refs:
                prior[code]=None
                continue
            sha=max(refs,key=lambda x:x['ref'])['object']['sha']
            if not re.fullmatch('[0-9a-f]{40}',sha):continue
            report=json.loads(subprocess.check_output(['gh','api',f'repos/hooperalex/thomos-proposals-{code}/contents/worker.json?ref={sha}','-H','Accept: application/vnd.github.raw+json'],timeout=8,stderr=subprocess.DEVNULL))
            if type(report['release'])==int and report['state'] in STATES:
                prior[code]=dict(version=report['release'],worker=report['state'])
        except Exception:pass
    return dict(sync=now,devices=devices,latest=int(latest[1:]),prior=prior)

def snapshot(cache,now,failed=False):
    sync=cache.get('sync',0)
    valid=sync and 0<=now-sync<90
    devices=[]
    for record in cache.get('devices',{}).values():
        row={k:v for k,v in record.items() if k not in ('oid','stale')}
        seen=row['seen']
        if not valid:state='Unknown'
        elif not seen:state='Offline' if record['stale'] or now-record['first']>=TTL else 'Confirming'
        else:state='Online' if 0<=now-seen<TTL else 'Offline'
        row['state']=state
        devices.append(row)
    return dict(devices=devices,now=now,sync=sync,healthy=bool(valid and not failed),valid=bool(valid),latest=cache.get('latest'),pilots=PILOTS,prior=cache.get("prior",{}))

def poll():
    global cache,failed
    while True:
        try:
            new=ingest(fetch(),cache,int(time.time()))
            tmp=CACHE.with_suffix('.tmp')
            tmp.write_text(json.dumps(new))
            tmp.replace(CACHE)
            with LOCK:cache=new;failed=False
        except Exception as exc:
            with LOCK:failed=True
            print('Refresh failed',type(exc).__name__,flush=True)
        time.sleep(30)

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.headers.get('Host') not in (f'localhost:{PORT}',f'127.0.0.1:{PORT}'):return self.send_error(403)
        if self.path=='/api':
            with LOCK:body=json.dumps(snapshot(cache,int(time.time()),failed)).encode()
            kind='application/json'
        elif self.path=='/':
            body=(ROOT/'dashboard.html').read_bytes()
            kind='text/html; charset=utf-8'
        else:return self.send_error(404)
        self.send_response(200)
        self.send_header('Content-Type',kind)
        self.send_header('Content-Length',str(len(body)))
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(body)
    def log_message(self,*a):pass

if __name__=='__main__':
    os.umask(0o077)
    cache=json.loads(CACHE.read_text()) if CACHE.exists() else {}
    failed=False
    server=ThreadingHTTPServer(('127.0.0.1',PORT),Handler)
    threading.Thread(target=poll,daemon=True).start()
    server.serve_forever()
