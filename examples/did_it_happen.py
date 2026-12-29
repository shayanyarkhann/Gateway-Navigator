"""Did a burn in JPL's record really happen? A rough check that shares no code with the rest of this project.
Take the last position before the burn, coast to the start of the next navigation file, and see how far off we land. Then do the same from just after the burn.
Gravity here is only three points: Moon, Earth and Sun. That's good to roughly ten kilometres after a close pass, and the two answers are usually much further apart.
The only thing it takes from the project is the list of burns, to know where to look.
  python examples/did_it_happen.py                    three examples
  python examples/did_it_happen.py OMM-19 OMM-156     any burns you like
  python examples/did_it_happen.py all                every burn, in about half a minute"""
import csv,glob,gzip,math,sys
from datetime import datetime,timedelta
import de421
import numpy as np
from jplephem import Ephemeris
from scipy.integrate import solve_ivp
MOON,EARTH,SUN=4902.800118,398600.435507,132712440041.279 # km^3/s^2
sky=Ephemeris(de421)
zero,hour=datetime(2000,1,1),timedelta(hours=1)

def states():
    out={}
    for name in glob.glob('data/raw/hourly_*.txt.gz'):
        text=gzip.open(name,'rt',encoding='utf-8').read()
        for line in text[text.index('$$SOE')+6:text.index('$$EOE')].splitlines():
            p=line.split(',')
            out[datetime.strptime(p[1].strip()[5:22],'%Y-%b-%d %H:%M')]=np.array([float(q) for q in p[2:8]])
    return out

def burns():
    """For each burn: the last hour before it, the first hour of the next file, and what the list says about it."""
    out={}
    with open('data/capstone_burns.csv',encoding='utf-8') as f:
        for r in csv.DictReader(q for q in f if q[0]!='#'):
            if r['kind']=='insertion' or not r['next_file_after_h']: continue
            at=(datetime.strptime(r['time_utc'],'%Y-%m-%dT%H:%M:%SZ')-zero)/hour+69.184/3600 # JPL's clock is 69 seconds ahead of UTC
            later=at+float(r['next_file_after_h'])+0.06 # that column is rounded, and an hour too early would still be the old file
            out[r['name']]=(zero+hour*math.floor(at),zero+hour*math.ceil(later),r['status'])
    return out

def pull(t,y,start):
    jd=start+t/86400
    moon=sky.position('moon',jd)[:,0] # from the Earth
    sun=sky.position('sun',jd)[:,0]-sky.position('earthmoon',jd)[:,0]-moon*(1-1/82.30056907)
    a=-MOON*y[:3]/np.linalg.norm(y[:3])**3
    for mu,body in((EARTH,-moon),(SUN,sun)): a+=mu*((body-y[:3])/np.linalg.norm(body-y[:3])**3-body/np.linalg.norm(body)**3)
    return np.concatenate([y[3:],a])

def coast(record,a,b):
    jd=2451544.5+(a-zero).total_seconds()/86400
    return solve_ivp(pull,(0,(b-a).total_seconds()),record[a],method='DOP853',rtol=1e-10,atol=1e-9,args=(jd,)).y[:,-1]

def misses(record,before,later):
    """How far off we land without the burn, and with it, in km."""
    return [float(np.linalg.norm((coast(record,q,later)-record[later])[:3])) for q in(before,before+hour)]

if __name__=='__main__':
    record,where=states(),burns()
    names=sys.argv[1:] or ['OMM-76','OMM-80','OMM-138']
    if names==['all']: names=list(where)
    lost=[q for q in names if q not in where]
    if lost: raise SystemExit(f"No such burn, or no later file to check it against: {', '.join(lost)}")
    clear=same=0
    for name in names:
        before,later,status=where[name]
        without,with_it=misses(record,before,later)
        print(f'{name:9s} without the burn we land {without:6.1f} km off, with it {with_it:6.1f} km off. The list says: {status}')
        if status!='cut short' and abs(without-with_it)>10 and max(without,with_it)>2*min(without,with_it): # a burn cut short fits neither
            clear+=1
            same+=(without<with_it)==(status=='never flown')
    if len(names)>3: print(f'{clear} of {len(names)} have a clear answer in this rough model. The list agrees with {same} of them.')
