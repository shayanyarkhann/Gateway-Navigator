"""The textbook version of the orbit: Earth and Moon on perfect circles, nothing else pulling.
It can't match a real spacecraft to the metre, but it explains why the burns point where they do. Everything here is in the usual scaled units."""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import fsolve
MU=0.012150584 # the Moon's share of the total mass
LENGTH_KM=384400.0
TIME_S=375190.0
SYNODIC_DAYS=29.530588
MOON=np.array([1-MU,0,0])
START=np.array([1.0220282893062722,0,-0.1821014455365690,0,-0.1032711113333490,0]) # the far point of the 9:2 orbit
PERIOD=2*SYNODIC_DAYS/9*86400/TIME_S # nine orbits in two lunar months
CORIOLIS=np.array([[0,2,0],[-2,0,0],[0,0,0.0]])
TWIST=np.block([[2*np.array([[0,-1,0],[1,0,0],[0,0,0.0]]),np.eye(3)],[-np.eye(3),np.zeros((3,3))]]) # the quantity these equations conserve for pairs of paths

def motion(t,X):
    x,y,z,vx,vy,vz=X
    a,b=((x+MU)**2+y*y+z*z)**1.5,((x-1+MU)**2+y*y+z*z)**1.5
    return np.array([vx,vy,vz,2*vy+x-(1-MU)*(x+MU)/a-MU*(x-1+MU)/b,-2*vx+y-(1-MU)*y/a-MU*y/b,-(1-MU)*z/a-MU*z/b])

def jacobian(X):
    """How the motion changes when the state changes a little."""
    H=np.diag([1.0,1.0,0.0])
    for m,p in((1-MU,np.array([-MU,0,0])),(MU,MOON)):
        r=X[:3]-p
        d=np.linalg.norm(r)
        H-=m/d**3*(np.eye(3)-3*np.outer(r,r)/d**2)
    return np.block([[np.zeros((3,3)),np.eye(3)],[H,CORIOLIS]])

def energy(X):
    """The Jacobi constant. It never changes while the engine is off."""
    x,y,z=X[:3]
    a,b=np.sqrt((x+MU)**2+y*y+z*z),np.sqrt((x-1+MU)**2+y*y+z*z)
    return x*x+y*y+2*(1-MU)/a+2*MU/b-X[3:]@X[3:]

def fly(X,time,method='DOP853',rtol=1e-12,atol=1e-14,dense=False,events=None):
    s=solve_ivp(motion,(0,time),X,method=method,rtol=rtol,atol=atol,dense_output=dense,events=events)
    if not s.success: raise RuntimeError(s.message)
    return s if dense or events else s.y[:,-1]

def error_map(X,time=PERIOD):
    """The 6 by 6 matrix that says what a small error now becomes later."""
    f=lambda t,y: np.concatenate([motion(t,y[:6]),(jacobian(y[:6])@y[6:].reshape(6,6)).ravel()])
    s=solve_ivp(f,(0,time),np.concatenate([X,np.eye(6).ravel()]),method='DOP853',rtol=1e-12,atol=1e-13)
    return s.y[6:,-1].reshape(6,6)

def find_orbit(guess=(1.02,-0.18,-0.10),period=PERIOD):
    """Adjust the starting point until the path crosses the symmetry plane head-on after exactly half a period. Then it must repeat."""
    side=lambda t,X: X[1]
    def off(p):
        s=fly(np.array([p[0],0,p[1],0,p[2],0]),4.0,events=side)
        i=np.flatnonzero(s.t_events[0]>0.1)[0]
        e=s.y_events[0][i]
        return [e[3],e[5],2*s.t_events[0][i]-period]
    p,_,ok,why=fsolve(off,guess,full_output=True,xtol=1e-13)
    if ok!=1: raise RuntimeError(why)
    return np.array([p[0],0,p[1],0,p[2],0])

def modes(X):
    """Growth per orbit, the direction errors grow along, the direction they die along, and the row that measures the growing part."""
    P=error_map(X)
    g,V=np.linalg.eig(P)
    gl,U=np.linalg.eig(P.T)
    i,j,k=np.argmax(abs(g)),np.argmin(abs(g)),np.argmax(abs(gl))
    return g[i].real,V[:,i].real,V[:,j].real,U[:,k].real
