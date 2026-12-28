"""Flying the spacecraft forward or backward with its engine off."""
import numpy as np
from scipy.integrate import DOP853,solve_ivp
from gn.constants import HOUR
from gn.forces import accel,accel_many
RTOL,ATOL=1e-11,1e-10

def _closest(t,y,*_): return y[:3]@y[3:6]
_closest.direction=1 # distance stops shrinking and starts growing: that's a closest approach

def _motion(t,y,push,sky): return np.concatenate([y[3:6],accel(t,y[:3],push,sky)])

def fly(t0,y0,t1,push,sky,dense=False,method='DOP853',rtol=RTOL,atol=ATOL):
    """Coast from t0 to t1. Going backwards in time works too."""
    y0=np.asarray(y0,float)
    if t1==t0 and not dense: return y0.copy()
    s=solve_ivp(_motion,(t0,t1),y0,args=(push,sky),method=method,rtol=rtol,atol=atol,dense_output=dense)
    if not s.success: raise RuntimeError(s.message)
    return s.sol if dense else s.y[:,-1]

def fly_ahead(t0,y0,days,push,sky):
    """A long coast that also reports every closest approach on the way."""
    s=solve_ivp(_motion,(t0,t0+days*86400),np.asarray(y0,float),args=(push,sky),method='DOP853',rtol=RTOL,atol=ATOL,events=_closest,dense_output=True)
    if not s.success: raise RuntimeError(s.message)
    return s

def steps_for(y,span):
    """Steps per hour. Close to the Moon the path bends fast, so it needs shorter ones."""
    # Judge by the closest the path could get during the span, not just by where it starts.
    near=np.min([np.linalg.norm(y[:,:3]+f*np.reshape(span,(-1,1))*y[:,3:6],axis=1) for f in(0,0.35,0.7,1)],axis=0)
    return np.where(near<6000,30,np.where(near<14000,10,np.where(near<30000,4,2)))

def coast_many(t,y,span,push,sky,steps=None):
    """Coast thousands of states at once, each for its own span of seconds. This is what makes checking four years of data take seconds.
    It's the same recipe SciPy uses (DOP853), with fixed steps so the states can move together."""
    t,y=np.asarray(t,float),np.array(y,float)
    span=np.broadcast_to(np.asarray(span,float),t.shape)
    push=np.broadcast_to(np.asarray(push,float),t.shape)
    out=np.empty_like(y)
    steps=steps_for(y,span) if steps is None else steps
    A,B,C=DOP853.A[:12,:12],DOP853.B,DOP853.C[:12]
    for n in np.unique(steps):
        i=np.flatnonzero(steps==n)
        degree=12 if n==30 else 6 if n==10 else 3
        count=max(1,int(np.ceil(n*np.abs(span[i]).max()/HOUR)))
        T,Y,P,h=t[i],y[i],push[i],span[i]/count
        for _ in range(count):
            K=np.empty((12,*Y.shape))
            for j in range(12):
                Z=Y+h[:,None]*np.tensordot(A[j,:j],K[:j],1) if j else Y
                K[j,:,:3]=Z[:,3:]
                K[j,:,3:]=accel_many(T+C[j]*h,Z[:,:3],P,sky,degree)
            Y=Y+h[:,None]*np.tensordot(B,K,1)
            T=T+h
        out[i]=Y
    return out
