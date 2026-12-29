"""Finding the moments when something other than gravity and sunlight changed the path."""
from dataclasses import dataclass,field
import numpy as np
from scipy.optimize import minimize_scalar
from gn.constants import CM_S,GM_MOON,HOUR
from gn.paths import coast_many,fly
SPEED_FLAG=0.10 # cm/s left over in one hour. Quiet hours leave about 0.002, and the Moon's shadow up to 0.05.
PLACE_FLAG=5.0 # metres left over in one hour. Quiet hours leave about 0.03.
CLEAN_MISS=2.0 # metres. Two paths that really share one short burn cross at least this closely...
CLEAN_SHARE=0.002 # ...or within 0.2% of how far the burn could have moved the spacecraft
HIDDEN_SIZE,HIDDEN_FACTOR=4.0,5.0 # a join with this much speed change (cm/s), and this many times more than its position jump explains, may hide a burn
SUNLIGHT_GUESS=1.24e-10 # km/s^2 at one AU, a starting value before fitting

@dataclass
class Event:
    before:int # last quiet sample
    after:int # first quiet sample
    t:float=0.0 # when the two paths come closest
    dv:np.ndarray=field(default_factory=lambda: np.zeros(3)) # km/s, star frame
    miss:float=0.0 # metres between the two paths at that moment
    jump:np.ndarray=field(default_factory=lambda: np.zeros(3)) # km, position jump at that moment
    kind:str='' # burn, join or unclear
    found_by:str='rule'
    state:np.ndarray|None=None # position and speed right after it, for burns that the record itself doesn't show
    @property
    def size(self): return float(np.linalg.norm(self.dv)*CM_S)

def meet(ta,ya,tb,yb,push,sky):
    """Fly the 'before' path forward and the 'after' path backward. Where they cross is the burn, and the speed difference there is the burn's push.
    A burn that lasts a few minutes still crosses cleanly, at its midpoint."""
    a,b=fly(ta,ya,tb,push,sky,dense=True),fly(tb,yb,ta,push,sky,dense=True)
    gap=lambda t: float(np.linalg.norm(b(t)[:3]-a(t)[:3]))
    grid=np.linspace(ta,tb,49)
    i=int(np.argmin([gap(q) for q in grid]))
    best=minimize_scalar(gap,bounds=(grid[max(i-1,0)],grid[min(i+1,48)]),method='bounded',options={'xatol':1e-3})
    t=float(best.x)
    d=b(t)-a(t)
    return t,d[3:],d[:3]

def fit_sunlight(t,y,sky,days=7.0):
    """How hard sunlight pushes, hour by hour. Uses a running median, so burns and file joins can't drag it around."""
    span=np.diff(t)
    dark,lit=(coast_many(t[:-1],y[:-1],span,k,sky)[:,3:] for k in(0.0,1e-10))
    per=(lit-dark)/1e-10
    left=y[1:,3:]-dark
    k=(left*per).sum(1)/(per*per).sum(1)
    half=int(days*12)
    good=np.where((k>0)&(k<4e-10),k,np.nan)
    if np.isnan(good).all(): return np.full(len(k),SUNLIGHT_GUESS)
    out=np.array([np.nanmedian(good[max(0,i-half):i+half+1]) if not np.isnan(good[max(0,i-half):i+half+1]).all() else np.nan for i in range(len(k))])
    return np.where(np.isnan(out),np.nanmedian(good),out)

def leftovers(t,y,sky,push):
    """What gravity and sunlight can't explain in each step: metres and cm/s."""
    d=y[1:]-coast_many(t[:-1],y[:-1],np.diff(t),push,sky)
    return d[:,:3]*1e3,d[:,3:]*CM_S

def flagged(place,speed,step=HOUR):
    # A longer step gives small errors more time to drift, so the position limit grows with it.
    return (np.linalg.norm(speed,axis=1)>SPEED_FLAG)|(np.linalg.norm(place,axis=1)>PLACE_FLAG*(np.asarray(step)/HOUR)**2)

def natural_rate(r):
    """How fast position errors and speed errors trade places at distance r (per second)."""
    return np.sqrt(GM_MOON/r**3)

def sort_out(e,seconds,r):
    """One clean crossing means a burn. A jump in position that no burn could cause means two navigation files were joined there."""
    reach=e.size/100*seconds # metres the burn could have moved it in that time
    if e.miss<=max(CLEAN_MISS,CLEAN_SHARE*reach): return 'burn'
    # When two files disagree, their position and speed errors come in natural proportion. Far too much speed hints that a burn is hiding under the join.
    if e.size>=HIDDEN_SIZE and np.linalg.norm(e.dv)>HIDDEN_FACTOR*natural_rate(r)*np.linalg.norm(e.jump): return 'unclear'
    return 'join'

def examine(i,j,t,y,push,sky):
    e=Event(int(i),int(j))
    e.t,e.dv,e.jump=meet(t[i],y[i],t[j],y[j],push,sky)
    e.miss=float(np.linalg.norm(e.jump)*1e3)
    e.kind=sort_out(e,t[j]-t[i],np.linalg.norm(y[i,:3]))
    return e

def find(t,y,sky,push=None):
    """All events in a run of evenly spaced states."""
    push=fit_sunlight(t,y,sky) if push is None else np.broadcast_to(push,len(t)-1)
    hot=np.flatnonzero(flagged(*leftovers(t,y,sky,push),np.diff(t)))
    groups=[]
    for i in hot:
        if groups and i==groups[-1][1]+1: groups[-1][1]=i
        else: groups.append([i,i])
    out=[]
    for i,j in groups:
        k=float(np.median(push[max(0,i-24):j+25]))
        e=examine(i,j+1,t,y,k,sky)
        # A burn can straddle two samples, so neighbours are tried as one event first. If that doesn't fit, look at each hour alone.
        out+=[e] if e.kind=='burn' or i==j else [examine(q,q+1,t,y,k,sky) for q in range(i,j+1)]
    return out,push
