"""Local brand paths and Chromium's already cached, decoded favicons."""
import gzip,json,re,sqlite3,base64,functools
from pathlib import Path
from contextlib import closing
from urllib.parse import urlsplit
@functools.lru_cache(1)
def catalog():
    try:
        with gzip.open(Path(__file__).with_name('brands.gz'),'rt') as f:return json.load(f)
    except (OSError,ValueError):return []
@functools.lru_cache(1)
def names():
    return {slug:'@'+str(i) for i,(slug,*_) in enumerate(catalog(),800000)}
def find(q):
    key=re.sub('[^a-z0-9]','',q.lower())
    if not key:return []
    def rank(row):
        i,(slug,name,_,_)=row
        return (slug!=key,not slug.startswith(key),len(slug))
    hits=[r for r in enumerate(catalog(),800000) if key in r[1][0] or key in re.sub('[^a-z0-9]','',r[1][1].lower())]
    return [dict(name=r[1][1],icon='@'+str(r[0]),set='Simple Icons') for r in sorted(hits,key=rank)[:12]]
def icon(i):
    if i in _registered:
        uri=_registered[i]
        if uri.startswith("data:image/svg+xml"):return base64.b64decode(uri.split(",",1)[1])
        return f'<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 32 32"><image width="32" height="32" href="{uri}"/></svg>'.encode()
    if 0<=i-800000<len(catalog()):
        _,_,color,d=catalog()[i-800000]
        return f'<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 24 24"><path fill="#{color}" d="{d}"/></svg>'.encode()
def cached(host):
    if not re.fullmatch('[a-z0-9.-]{1,253}',host):return None
    path=Path.home()/'.config/voice-browser/Default/Favicons'
    try:
        with closing(sqlite3.connect(path.as_uri()+'?mode=ro',uri=True,timeout=.1)) as db:
            row=db.execute("""SELECT image_data FROM favicon_bitmaps JOIN icon_mapping USING(icon_id)
                WHERE (page_url GLOB ? OR page_url GLOB ?) AND length(image_data) BETWEEN 40 AND 131072
                AND width BETWEEN 8 AND 512 AND height BETWEEN 8 AND 512
                ORDER BY width DESC,last_updated DESC LIMIT 1""",('https://'+host+'/*','http://'+host+'/*')).fetchone()
            if row and row[0].startswith(b'\x89PNG\r\n\x1a\n'):
                return 'data:image/png;base64,'+base64.b64encode(row[0]).decode()
    except sqlite3.Error:pass
    parts=host.removeprefix('www.').split('.')
    if len(parts)==2 and parts[0] in names():
        return 'data:image/svg+xml;base64,'+base64.b64encode(icon(int(names()[parts[0]][1:]))).decode()

# Only the active browser or a visible workspace can register a site graphic.
_registered={}
def register(host):
    import hashlib
    uri=cached(host)
    if not uri:return 'No cached favicon. Try a logo search.'
    key=900000+int(hashlib.sha256(uri.encode()).hexdigest()[:12],16)%100000
    while key in _registered and _registered[key]!=uri:key=900000+(key+1)%100000
    if len(_registered)>=128:_registered.pop(next(iter(_registered)))
    _registered[key]=uri
    return 'Use @'+str(key)+' for this site.'
