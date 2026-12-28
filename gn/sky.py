"""Where the Earth and Sun are as seen from the Moon, and which way the Moon is turned."""
import numpy as np
from scipy.interpolate import make_interp_spline
from gn.constants import DAY,EARTH_MOON_MASS_RATIO,EPOCH_JD

def _turn_z(a):
    c,s=np.cos(a),np.sin(a)
    return np.array([[c,s,0],[-s,c,0],[0,0,1]])

def _turn_x(a):
    c,s=np.cos(a),np.sin(a)
    return np.array([[1,0,0],[0,c,s],[0,-s,c]])

class Sky:
    """Reading JPL's DE421 directly is slow, so we sample it every three hours and run a smooth curve through the samples."""
    def __init__(self,t0,t1,step=10800.0):
        import de421
        from jplephem import Ephemeris
        t=np.arange(t0-8*step,t1+9*step,step)
        jd=EPOCH_JD+t/DAY
        eph=Ephemeris(de421)
        moon=eph.position('moon',jd).T # seen from the Earth
        centre=eph.position('earthmoon',jd).T
        moon_ssb=centre-moon/(1+EARTH_MOON_MASS_RATIO)+moon
        angles=eph.compute('librations',jd)[:3].T
        self.span=(t0-4*step,t1+4*step)
        self._curve=make_interp_spline(t,np.hstack([-moon,eph.position('sun',jd).T-moon_ssb,angles]),k=7)
        self._speed=self._curve.derivative()
        self._pull=self._speed.derivative()
    def __call__(self,t):
        """Earth position, Sun position and the Moon's three turning angles at time t."""
        return self._curve(t)
    def moon_axes(self,t):
        """Matrix that takes a vector from the star frame into the frame that turns with the Moon's surface."""
        a,b,c=self._curve(t)[6:9]
        return _turn_z(c)@_turn_x(b)@_turn_z(a)
    def rotating(self,t):
        """The Earth-Moon rotating frame: x points from Earth to Moon, z along the Moon's orbital spin.
        Returns the matrix into that frame and how fast it turns, written in star-frame components."""
        p,v,a=-self._curve(t)[:3],-self._speed(t)[:3],-self._pull(t)[:3]
        h=np.cross(p,v)
        r2,hh=p@p,h@h
        x,z=p/np.sqrt(r2),h/np.sqrt(hh)
        # The second part is tiny. It's there because the Sun slowly tips the Moon's orbit plane.
        spin=h/r2+x*np.sqrt(r2)*(a@h)/hh
        return np.array([x,np.cross(z,x),z]),spin
    def rotating_velocity(self,t,r,v):
        """Velocity as someone riding the rotating frame would see it."""
        R,spin=self.rotating(t)
        return R@(v-np.cross(spin,r))
