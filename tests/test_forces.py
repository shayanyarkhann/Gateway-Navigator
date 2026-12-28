"""Gravity, sunlight and the sky, checked against independent formulas and against the real spacecraft."""
from math import sqrt
import numpy as np
import pytest
from scipy.special import lpmv
from gn import forces as F
from gn.constants import GM_MOON,HOUR
from gn.events import SUNLIGHT_GUESS,leftovers
from gn.paths import coast_many,fly

def potential(p,degree):
    x,y,z=p
    r=sqrt(x*x+y*y+z*z)
    lon=np.arctan2(y,x)
    return GM_MOON/r*sum((F.FIELD_RADIUS/r)**n*(-1)**m*lpmv(m,n,z/r)*(C*np.cos(m*lon)+S*np.sin(m*lon)) for (n,m),(C,S) in F.FIELD.items() if n<=degree)

@pytest.mark.parametrize('degree',[3,6,12])
def test_lumpy_gravity_is_the_slope_of_its_potential(degree):
    """SciPy's Legendre functions share no code with ours."""
    p,h=np.array([1200.0,-900.0,2900.0]),0.05
    slope=np.array([(potential(p+h*e,degree)-potential(p-h*e,degree))/(2*h) for e in np.eye(3)])
    assert np.linalg.norm(F.lumps(*p,degree=degree)-slope)/np.linalg.norm(slope)<1e-7

def test_one_at_a_time_and_all_at_once_agree(sky,hourly):
    t,y=hourly['join']
    many=F.accel_many(t,y[:,:3],SUNLIGHT_GUESS,sky,12)
    for i in range(len(t)):
        if np.linalg.norm(y[i,:3])<6000: assert np.allclose(many[i],F.accel(t[i],y[i,:3],SUNLIGHT_GUESS,sky),rtol=1e-12)

def test_batch_flight_matches_the_careful_one(sky,hourly):
    t,y=hourly['join']
    many=coast_many(t,y,HOUR,SUNLIGHT_GUESS,sky)
    for i in(0,4,5,12,20):
        d=many[i]-fly(t[i],y[i],t[i]+HOUR,SUNLIGHT_GUESS,sky)
        assert np.linalg.norm(d[:3])*1e3<0.01 and np.linalg.norm(d[3:])*1e5<5e-4

def test_flying_back_returns_to_the_start(sky,hourly):
    t,y=hourly['join']
    there=fly(t[0],y[0],t[0]+12*HOUR,SUNLIGHT_GUESS,sky)
    assert np.linalg.norm(fly(t[0]+12*HOUR,there,t[0],SUNLIGHT_GUESS,sky)[:3]-y[0,:3])*1e3<0.1

def test_real_flight_is_explained_even_at_closest_approach(sky,hourly):
    """Hours with the engine off must leave almost nothing. Without the Moon's lumps this would be about 16 cm/s."""
    t,y=hourly['join']
    place,speed=leftovers(t,y,sky,SUNLIGHT_GUESS)
    quiet=np.delete(np.linalg.norm(speed,axis=1),16) # sample 16 is the file join
    assert np.median(quiet)<0.003 and quiet.max()<0.05

def test_rotating_frame(sky,hourly):
    t=hourly['join'][0][3]
    R,spin=sky.rotating(t)
    earth=sky(t)[:3]
    assert np.allclose(R@R.T,np.eye(3),atol=1e-12)
    assert np.allclose(R@(-earth)/np.linalg.norm(earth),[1,0,0],atol=1e-12)
    # A point fixed to the frame must look still from inside it.
    h=10.0
    p=R.T@np.array([1000.0,2000.0,-500.0])
    drift=(sky.rotating(t+h)[0]@(p+h*np.cross(spin,p))-sky.rotating(t-h)[0]@(p-h*np.cross(spin,p)))/(2*h)
    assert np.linalg.norm(drift)<1e-9
