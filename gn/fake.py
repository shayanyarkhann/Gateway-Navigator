"""Made-up flights with burns we planted ourselves. If the finder can't recover those, it can't be trusted on the real thing."""
import numpy as np
from gn.constants import CM_S,HOUR
from gn.paths import coast_many,fly

def flight(t0,y0,hours,push,sky,burns=(),joins=(),shade=(),seed=0,shake=(0.03,0.0015)):
    """Hourly states along a coast. burns is a list of (time, dv in km/s), joins of (sample number, jump in position and velocity).
    shade lists hours spent in shadow, where sunlight doesn't push. shake is random noise in metres and cm/s, about what the real record shows."""
    rng=np.random.default_rng(seed)
    burns=sorted(burns,key=lambda b:b[0])
    t=t0+HOUR*np.arange(hours+1)
    y=np.empty((hours+1,6))
    y[0]=y0
    for i in range(hours):
        now,z,k_sun=t[i],y[i],0.0 if i in shade else push
        for tb,dv in burns:
            if t[i]<=tb<t[i+1]:
                z=fly(now,z,tb,k_sun,sky)
                z[3:]+=dv
                now=tb
        y[i+1]=fly(now,z,t[i+1],k_sun,sky) if now!=t[i] else coast_many(t[[i]],y[[i]],HOUR,k_sun,sky)[0]
        for k,jump in joins:
            if k==i+1: y[i+1]+=jump
    noise=np.hstack([rng.normal(size=(hours+1,3))*shake[0]/1e3,rng.normal(size=(hours+1,3))*shake[1]/CM_S])/np.sqrt(6)
    return t,y+noise

def random_direction(rng):
    v=rng.normal(size=3)
    return v/np.linalg.norm(v)
