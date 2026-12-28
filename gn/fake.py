"""Made-up flights with burns we planted ourselves. If the finder can't recover those, it can't be trusted on the real thing."""
import numpy as np
from gn.constants import CM_S,HOUR
from gn.events import find,natural_rate
from gn.paths import coast_many,fly
SHAKE=(0.03,0.0015) # random noise in metres and cm/s, about what quiet hours in the real record show

def fleet(t0,y0,hours,push,sky,burns=None,joins=None,shade=None,seed=0,shake=SHAKE):
    """Several separate flights at once, as hourly states. For each flight, burns is a list of (time, dv in km/s),
    joins a list of (sample number, jump in position and velocity), and shade the hours spent in shadow, where sunlight doesn't push."""
    t0,y0=np.asarray(t0,float),np.asarray(y0,float)
    N=len(t0)
    push=np.broadcast_to(np.asarray(push,float),(N,))
    burns,joins,shade=(q or [()]*N for q in(burns,joins,shade))
    t=t0[:,None]+HOUR*np.arange(hours+1)
    y=np.empty((N,hours+1,6))
    y[:,0]=y0
    for i in range(hours):
        k=np.array([0.0 if i in shade[n] else push[n] for n in range(N)])
        y[:,i+1]=coast_many(t[:,i],y[:,i],HOUR,k,sky)
        for n in range(N):
            now,z=t[n,i],y[n,i]
            for tb,dv in sorted(burns[n],key=lambda b:b[0]):
                if t[n,i]<=tb<t[n,i+1]:
                    z=fly(now,z,tb,k[n],sky)
                    z[3:]+=dv
                    now=tb
            if now!=t[n,i]: y[n,i+1]=fly(now,z,t[n,i+1],k[n],sky)
            for j,jump in joins[n]:
                if j==i+1: y[n,i+1]+=jump
    rng=np.random.default_rng(seed)
    noise=np.concatenate([rng.normal(size=(N,hours+1,3))*shake[0]/1e3,rng.normal(size=(N,hours+1,3))*shake[1]/CM_S],2)/np.sqrt(6)
    return t,y+noise

def flight(t0,y0,hours,push,sky,burns=(),joins=(),shade=(),**more):
    t,y=fleet([t0],[y0],hours,push,sky,[burns],[joins],[shade],**more)
    return t[0],y[0]

def random_direction(rng):
    v=rng.normal(size=3)
    return v/np.linalg.norm(v)

def random_join(rng,r):
    """A position jump of 20 m to 6 km, with the speed jump that naturally goes with it."""
    gap=np.exp(rng.uniform(np.log(0.02),np.log(6)))
    return np.concatenate([gap*random_direction(rng),gap*natural_rate(r)*rng.uniform(0.3,2)*random_direction(rng)])

def campaign(t,y,push,sky,flights=200,quiet=20,seed=2027):
    """Plant one burn and one join in each of many two-day flights, and see what the finder makes of them. Then fly quiet five-day stretches and count false alarms.
    t and y are real states to start from."""
    rng=np.random.default_rng(seed)
    pick=lambda n: rng.integers(0,len(t),n)
    i=pick(flights)
    size=np.exp(rng.uniform(np.log(1),np.log(80),flights))
    burns,joins,shade=[],[],[]
    for n in range(flights):
        a,b=rng.choice(np.arange(3,45),2,replace=False)
        burns.append([(t[i[n]]+HOUR*(a+rng.uniform(0,1)),size[n]/CM_S*random_direction(rng))])
        joins.append([(int(b),random_join(rng,np.linalg.norm(y[i[n],:3])))])
        shade.append(set(rng.integers(0,48,2).tolist()))
    rows=[]
    for n,(tt,yy) in enumerate(zip(*fleet(t[i],y[i],48,push[i],sky,burns,joins,shade,seed=seed))):
        when,dv=burns[n][0]
        e=[q for q in find(tt,yy,sky)[0] if q.kind=='burn']
        hit=min(e,key=lambda q: abs(q.t-when),default=None)
        ok=hit is not None and bool(abs(hit.t-when)<HOUR)
        rows.append({'size':float(size[n]),'found':ok,'size_error':float(hit.size/size[n]-1) if ok else None,'minutes_off':float(abs(hit.t-when)/60) if ok else None,
            'direction_off_deg':float(np.degrees(np.arccos(min(1,hit.dv@dv/np.linalg.norm(hit.dv)/np.linalg.norm(dv))))) if ok else None,'extra_burns':len(e)-ok})
    i=pick(quiet)
    shade=[set(rng.integers(0,120,6).tolist()) for _ in i]
    calm=[q for tt,yy in zip(*fleet(t[i],y[i],120,push[i],sky,shade=shade,seed=seed+1)) for q in find(tt,yy,sky)[0]]
    big=[r for r in rows if r['size']>=5]
    worst=lambda rs,k: max((abs(r[k]) for r in rs if r['found']),default=None)
    tell=lambda rs: {'planted':len(rs),'found':sum(r['found'] for r in rs),'worst_size_error':worst(rs,'size_error'),'worst_minutes_off':worst(rs,'minutes_off'),'worst_direction_off_deg':worst(rs,'direction_off_deg')}
    out={'five_cm_s_or_more':tell(big),'one_to_five_cm_s':tell([r for r in rows if r['size']<5]),'false_burns_in_planted_flights':sum(r['extra_burns'] for r in rows),
        'quiet_days':5*quiet,'events_in_quiet_days':len(calm),'false_burns_above_2_cm_s':sum(1 for q in calm if q.kind=='burn' and q.size>2)}
    b=out['five_cm_s_or_more']
    return out|{'passed':bool(b['found']>=0.95*b['planted'] and b['worst_size_error']<=0.05 and out['false_burns_above_2_cm_s']==0)},rows
