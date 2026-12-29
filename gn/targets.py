"""What each burn was aiming at. The operators steer by two numbers at a later closest approach: the speed along the Earth-Moon line and the arrival time."""
from dataclasses import dataclass
import numpy as np
from gn.constants import CM_S,GM_MOON,HOUR,MOON_RADIUS,ORBIT_DAYS
from gn.forces import accel_many
from gn.paths import coast_many,steps_for
LOOK=10 # how many closest approaches ahead we follow
PUBLISHED_AIM=7 # the operators aim 6.5 orbits past the last far point, which is the 7th closest approach after the burn
NUDGE=2e-8 # km/s, or 0.002 cm/s: big enough to beat rounding, small enough to stay in proportion

@dataclass
class Aims:
    """The next closest approaches of one coasting path, and how a small nudge at the start changes each of them. Index 0 is the first one."""
    t:np.ndarray # when each happens
    distance:np.ndarray # km from the Moon's centre
    speed:np.ndarray # km/s along the Earth-Moon line
    speed_push:np.ndarray # change in that speed per unit of nudge
    time_push:np.ndarray # change in arrival time (s) per km/s of nudge
    def comes_round(self,k):
        """Does this path really make k more closest approaches, without leaving or hitting the Moon? If not, there's nothing to aim at."""
        return bool(np.isfinite(self.t[:k]).all() and np.isfinite(self.speed_push[:k]).all() and np.isfinite(self.time_push[:k]).all() and self.distance[:k].min()>MOON_RADIUS)

def _settle(t,y,push,sky):
    """Slide each state along its own path until it sits exactly at closest approach."""
    for _ in range(6):
        r,v=y[:,:3],y[:,3:]
        slope=(v*v).sum(1)+(r*accel_many(t,r,push,sky,12)).sum(1)
        dt=np.clip(-(r*v).sum(1)/slope,-HOUR,HOUR)
        y=coast_many(t,y,dt,push,sky,steps=np.full(len(t),30))
        t=t+dt
        if np.abs(dt).max()<1e-7: break
    return t,y

def look_ahead(t0,y0,push,sky,count=LOOK):
    """For each starting state, fly seven versions side by side: the real one, and six that were nudged a hair along each axis.
    Comparing when and how fast they arrive shows what a burn at the start can steer."""
    t0,y0=np.atleast_1d(np.asarray(t0,float)),np.atleast_2d(np.asarray(y0,float))
    N=len(t0)
    kick=np.zeros((7,6))
    for i in range(3): kick[1+i,3+i],kick[4+i,3+i]=NUDGE,-NUDGE
    y=(y0[:,None,:]+kick).reshape(-1,6)
    t,k=np.repeat(t0,7),np.repeat(np.broadcast_to(np.asarray(push,float),(N,)),7)
    when,speed,far=(np.full((N*7,count),np.nan) for _ in range(3))
    seen=np.zeros(N*7,int)
    for _ in range(int((count+0.7)*ORBIT_DAYS*24)):
        # The seven versions must take identical steps, or step-size noise would drown the tiny differences we're after.
        steps=np.repeat(steps_for(y[::7],np.full(N,HOUR)),7)
        z=coast_many(t,y,HOUR,k,sky,steps=steps)
        hit=np.flatnonzero(((y[:,:3]*y[:,3:]).sum(1)<0)&((z[:,:3]*z[:,3:]).sum(1)>=0)&(seen<count))
        if len(hit):
            tp,yp=_settle(t[hit],y[hit],k[hit],sky)
            for i,a,b in zip(hit,tp,yp):
                when[i,seen[i]],far[i,seen[i]]=a,np.linalg.norm(b[:3])
                speed[i,seen[i]]=sky.rotating_velocity(a,b[:3],b[3:])[0]
                seen[i]+=1
        t,y=t+HOUR,z
        if (seen>=count).all(): break
    slope=lambda q: np.moveaxis((q[:,1:4]-q[:,4:7])/(2*NUDGE),1,2)
    when,speed,far=(q.reshape(N,7,count) for q in(when,speed,far))
    ds,dt=slope(speed),slope(when)
    return [Aims(when[i,0],far[i,0],speed[i,0],ds[i],dt[i]) for i in range(N)]

def unit(a): return a/np.linalg.norm(a)

def degrees_between(a,b):
    """Angle between two lines, so pointing the opposite way counts as the same."""
    return float(np.degrees(np.arccos(min(1.0,abs(unit(a)@unit(b))))))

def degrees_off_plane(dv,a,b):
    """How far a burn sticks out of the plane that holds directions a and b."""
    n=unit(np.cross(unit(a),unit(b)))
    return float(np.degrees(np.arcsin(np.minimum(1.0,abs(unit(dv)@n))))) # np.minimum passes a missing value on, plain min would turn it into 90 degrees

def misses(dv,aims): return np.array([degrees_off_plane(dv,a,b) for a,b in zip(aims.speed_push,aims.time_push)])

def split(dv,aims,aim=PUBLISHED_AIM):
    """Cut a burn into three costs, in cm/s, that add up to its size.
    hold: what fixing the speed at the target needs on its own. That's the part that keeps the spacecraft in this orbit.
    timing: what's added by also steering the arrival time.
    neither: what sticks out of the plane of those two directions, so it helped with neither. Mostly thruster error, if the record holds the real burn.
    There's a fourth number that isn't part of the sum. timing_alone is what fixing the arrival time on its own needs. The two directions are nearly parallel,
    so it's usually large too: most of the push that keeps the orbit also fixes the arrival time."""
    ds,dt=aims.speed_push[aim-1],aims.time_push[aim-1]
    a,n=unit(ds),unit(np.cross(ds,dt))
    flat=dv-(dv@n)*n
    size,inside,held=(float(q)*CM_S for q in(np.linalg.norm(dv),np.linalg.norm(flat),abs(dv@a)))
    return {'hold':held,'timing':inside-held,'neither':size-inside,'timing_alone':float(abs(dv@unit(dt)))*CM_S,'shift_min':float(dt@(dv-(dv@a)*a)/60),'speed_change_ms':float(ds@dv*1e3)}

def alone(t0,after,dv,push,sky,goal='speed',aim=PUBLISHED_AIM,rounds=15):
    """The smallest burn that fixes just one of the two goals, found by really flying it. after holds the states right after the real burns.
    It's slow, but unlike split it doesn't assume that effects grow in a straight line, so it's a good way to check split."""
    t0,after,dv=np.atleast_1d(np.asarray(t0,float)),np.atleast_2d(np.asarray(after,float)),np.atleast_2d(np.asarray(dv,float))
    read=(lambda q: (q.speed[aim-1],q.speed_push[aim-1])) if goal=='speed' else (lambda q: (q.t[aim-1],q.time_push[aim-1]))
    want,x=None,dv.copy()
    for _ in range(rounds):
        now=[read(q) for q in look_ahead(t0,np.hstack([after[:,:3],after[:,3:]-dv+x]),push,sky,aim)]
        if want is None: want=[q[0] for q in now] # round one flies the real burn, and where it arrives is the goal
        step=np.array([((w-v+g@b)/(g@g))*g-b for w,(v,g),b in zip(want,now,x)])
        size=np.linalg.norm(step,axis=1)
        if size.max()<1e-8: return x+step
        x=x+step*np.minimum(1,8e-5/np.maximum(size,1e-12))[:,None] # never jump more than 8 cm/s at once, or the path may leave the orbit
    raise RuntimeError(f'no answer after {rounds} rounds')

def true_anomaly(r,v):
    """Angle around the orbit since the last closest approach, in degrees, as if only the Moon were pulling."""
    h=np.cross(r,v)
    e=unit(np.cross(v,h)/GM_MOON-unit(r))
    return float(np.degrees(np.arctan2(unit(h)@np.cross(e,unit(r)),e@unit(r)))%360)

def rotating_anomaly(t,s,sky):
    """The same angle for someone who turns with the Earth and Moon. It comes out about 4 degrees larger near the far end, and it's the one the operators plot."""
    return true_anomaly(sky.rotating(t)[0]@s[:3],sky.rotating_velocity(t,s[:3],s[3:]))
