"""Did a burn in JPL's record really happen? A rough check that shares no code with the rest of this project.
Take the last position before the burn, coast to the start of the next navigation file, and see how far off we land. Then do the same from just after the burn.
Gravity here is only three points: Moon, Earth and Sun. That's good to roughly ten kilometres after a close pass, and the two answers are much further apart."""
import glob,gzip
from datetime import datetime,timedelta
import de421
import numpy as np
from jplephem import Ephemeris
from scipy.integrate import solve_ivp
MOON,EARTH,SUN=4902.800118,398600.435507,132712440041.279 # km^3/s^2
sky=Ephemeris(de421)

def states():
    out={}
    for name in glob.glob('data/raw/hourly_*.txt.gz'):
        text=gzip.open(name,'rt',encoding='utf-8').read()
        for line in text[text.index('$$SOE')+6:text.index('$$EOE')].splitlines():
            p=line.split(',')
            out[datetime.strptime(p[1].strip()[5:22],'%Y-%b-%d %H:%M')]=np.array([float(q) for q in p[2:8]])
    return out

def pull(t,y,start):
    jd=start+t/86400
    moon=sky.position('moon',jd)[:,0] # from the Earth
    sun=sky.position('sun',jd)[:,0]-sky.position('earthmoon',jd)[:,0]-moon*(1-1/82.30056907)
    a=-MOON*y[:3]/np.linalg.norm(y[:3])**3
    for mu,body in((EARTH,-moon),(SUN,sun)): a+=mu*((body-y[:3])/np.linalg.norm(body-y[:3])**3-body/np.linalg.norm(body)**3)
    return np.concatenate([y[3:],a])

def coast(record,a,b):
    jd=2451544.5+(a-datetime(2000,1,1)).total_seconds()/86400
    return solve_ivp(pull,(0,(b-a).total_seconds()),record[a],method='DOP853',rtol=1e-10,atol=1e-9,args=(jd,)).y[:,-1]

if __name__=='__main__':
    record=states()
    hour=timedelta(hours=1)
    # The hour of each burn, and the start of the next navigation file (both TDB)
    for name,burn,later in(('OMM-76, flown','2024-03-31 13:00','2024-04-02 20:00'),('OMM-80','2024-04-26 11:00','2024-04-29 01:00'),('OMM-138','2025-05-12 01:00','2025-05-15 01:00')):
        a,b=(datetime.strptime(q,'%Y-%m-%d %H:%M') for q in(burn,later))
        without,with_it=(np.linalg.norm((coast(record,q,b)-record[b])[:3]) for q in(a,a+hour))
        print(f'{name:14s} without the burn we land {without:6.1f} km off, with it {with_it:6.1f} km off')
