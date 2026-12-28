"""The small amount of statistics this project needs."""
from math import comb
import numpy as np

def share(hold,size): return float(np.sum(hold)/np.sum(size))

def share_range(hold,size,rounds=10000,seed=2027):
    """How far the share could plausibly move if the mission had thrown us a different handful of burns.
    Draw the burns again and again with repeats allowed, and see where 95% of the answers land."""
    hold,size=np.asarray(hold,float),np.asarray(size,float)
    i=np.random.default_rng(seed).integers(0,len(hold),(rounds,len(hold)))
    s=hold[i].sum(1)/size[i].sum(1)
    return tuple(float(q) for q in np.percentile(s,[2.5,97.5]))

def luck(n,degrees):
    """At most how likely n random directions are to have a median miss below this angle.
    A random direction misses a plane by less than x degrees with chance sin(x)."""
    p=np.sin(np.radians(degrees))
    need=(n+1)//2
    return float(sum(comb(n,k)*p**k*(1-p)**(n-k) for k in range(need,n+1)))
