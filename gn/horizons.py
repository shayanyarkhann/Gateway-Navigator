"""Getting CAPSTONE's public trajectory from JPL Horizons, and keeping the raw text safe."""
import gzip,hashlib,http.client,json,re,time,urllib.parse,urllib.request
from datetime import datetime,timedelta,timezone
from pathlib import Path
import numpy as np
from gn.clock import seconds,tdb
API='https://ssd.jpl.nasa.gov/api/horizons.api'
TARGET='-1176'
ROW=re.compile(r'(\d{7}\.\d+),\s*A\.D\. (\d{4}-[A-Z][a-z]{2}-\d\d \d\d:\d\d:\d\d\.\d+),'+r'\s*([-+]?\d\.\d+E[-+]\d+),'*6)

def link(start,stop,step='1h',target=TARGET):
    """The exact Horizons request. Moon-centred, star frame, km and km/s, no light-time tricks."""
    q={'format':'text','COMMAND':f"'{target}'",'OBJ_DATA':"'NO'",'MAKE_EPHEM':"'YES'",'EPHEM_TYPE':"'VECTORS'",'CENTER':"'500@301'",
        'START_TIME':f"'{start}'",'STOP_TIME':f"'{stop}'",'STEP_SIZE':f"'{step}'",'VEC_TABLE':"'2'",'CSV_FORMAT':"'YES'",'VEC_LABELS':"'NO'",
        'VEC_CORR':"'NONE'",'OUT_UNITS':"'KM-S'",'REF_SYSTEM':"'ICRF'",'REF_PLANE':"'FRAME'"}
    return API+'?'+urllib.parse.urlencode(q)

def about_link(target=TARGET): return API+'?'+urllib.parse.urlencode({'format':'text','COMMAND':f"'{target}'",'OBJ_DATA':"'YES'",'MAKE_EPHEM':"'NO'"})

def ask(url,tries=4):
    """One polite request. JPL asks people to send them one at a time."""
    for n in range(tries):
        try:
            with urllib.request.urlopen(url,timeout=120) as r: return r.read().decode()
        except (OSError,http.client.HTTPException):
            if n==tries-1: raise
            time.sleep(5*2**n)

def parse(text):
    """Times (seconds, TDB) and states (km, km/s) from a Horizons reply."""
    rows=ROW.findall(text)
    if not rows: raise ValueError('no states in this reply: '+text[-300:].strip())
    t=np.array([seconds(r[1]) for r in rows])
    return t,np.array([[float(q) for q in r[2:]] for r in rows])

def blocks(first,last,days=30):
    """Cut the mission into 30-day pieces. Each piece ends where the next begins."""
    a,b=(datetime.strptime(q,'%Y-%b-%d') for q in(first,last))
    while a<b:
        c=min(a+timedelta(days=days),b)
        yield a.strftime('%Y-%b-%d'),c.strftime('%Y-%b-%d')
        a=c

def _sha(raw): return hashlib.sha256(raw).hexdigest()

class Store:
    """Raw replies on disk, zipped, with a list of checksums so any change shows."""
    def __init__(self,folder):
        self.folder=Path(folder)
        self.list=self.folder/'manifest.json'
        self.known=json.loads(self.list.read_text(encoding='utf-8')) if self.list.exists() else {}
    def save(self,name,url,text):
        self.folder.mkdir(parents=True,exist_ok=True)
        raw=text.encode()
        # mtime=0 keeps the zipped file identical from run to run.
        (self.folder/f'{name}.txt.gz').write_bytes(gzip.compress(raw,mtime=0))
        self.known[name]={'url':url,'sha256':_sha(raw),'bytes':len(raw),'retrieved':datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}
        self.list.write_text(json.dumps(self.known,indent=1,sort_keys=True)+'\n',newline='\n',encoding='utf-8')
    def load(self,name):
        raw=gzip.decompress((self.folder/f'{name}.txt.gz').read_bytes())
        if _sha(raw)!=self.known[name]['sha256']: raise ValueError(f'{name} no longer matches its checksum')
        return raw.decode()
    def fetch(self,name,url,check=None,pause=1.0):
        if name in self.known and (self.folder/f'{name}.txt.gz').exists(): return self.load(name)
        text=ask(url)
        if check: check(text) # Horizons sends its error messages as normal replies, so look before saving
        self.save(name,url,text)
        time.sleep(pause)
        return text
    def states(self,prefix='hourly_'):
        """Every saved state, in time order, with the shared edges between blocks counted once."""
        T,Y=zip(*(parse(self.load(n)) for n in sorted(self.known) if n.startswith(prefix)))
        t,y=np.concatenate(T),np.vstack(Y)
        t,i=np.unique(t,return_index=True)
        return t,y[i]

def body(text):
    """The part of a reply that should never change: just the rows, without the date it was asked for."""
    return text[text.index('$$SOE'):text.index('$$EOE')]

def file_name(start): return f'hourly_{datetime.strptime(start,"%Y-%b-%d"):%Y%m%d}'

def complete(a,b):
    """A check that a reply really holds every hour from a to b."""
    want=np.arange(seconds(a),seconds(b)+1,3600)
    def check(text):
        t,_=parse(text)
        if len(t)!=len(want) or np.abs(t-want).max()>1e-3: raise ValueError(f'{a} to {b}: expected {len(want)} hourly states, got {len(t)}')
    return check

def fetch_mission(folder,first,last,log=print):
    s=Store(folder)
    s.fetch('about',about_link())
    for a,b in blocks(first,last):
        s.fetch(file_name(a),link(a,b),complete(a,b))
        log(f'  {a} to {b}')
    return s

def missing_hours(t):
    """Gaps in an hourly record, as (start, end) text."""
    i=np.flatnonzero(np.abs(np.diff(t)-3600)>1e-6)
    return [(tdb(t[k]),tdb(t[k+1])) for k in i]
