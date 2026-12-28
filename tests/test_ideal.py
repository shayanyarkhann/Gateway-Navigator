"""The textbook orbit must repeat, conserve what theory says it conserves, and match published numbers."""
import numpy as np
import pytest
from gn import ideal as I

@pytest.fixture(scope='module')
def loop(): return I.fly(I.START,I.PERIOD,dense=True)

def test_orbit_closes_to_a_millimetre(loop): assert np.linalg.norm(loop.y[:3,-1]-I.START[:3])*I.LENGTH_KM*1e6<1

def test_energy_is_conserved(loop): assert abs(I.energy(loop.y[:,-1])-I.energy(I.START))<1e-11

def test_shape_matches_the_gateway_orbit(loop):
    r=np.linalg.norm(loop.sol(np.linspace(0,I.PERIOD,4000))[:3].T-I.MOON,axis=1)*I.LENGTH_KM
    assert 3200<r.min()<3300 and 71000<r.max()<71500

def test_growth_factors_match_the_literature():
    # Williams (2024, Purdue), Table 5.3, lists -2.1891 and -0.4568.
    g=np.linalg.eigvals(I.error_map(I.START))
    assert min(abs(g+2.1891))<5e-4 and min(abs(g+0.4568))<5e-4

def test_the_solver_finds_the_same_orbit_again(): assert np.abs(I.find_orbit()-I.START).max()<1e-9

def test_a_different_integrator_agrees():
    assert np.linalg.norm(I.fly(I.START,I.PERIOD,method='RK45',rtol=1e-10,atol=1e-12)[:3]-I.START[:3])*I.LENGTH_KM<1

def test_jacobian_matches_small_nudges():
    X=I.fly(I.START,0.3*I.PERIOD)
    h=1e-6
    J=np.array([(I.motion(0,X+h*e)-I.motion(0,X-h*e))/(2*h) for e in np.eye(6)]).T
    assert np.linalg.norm(I.jacobian(X)-J)/np.linalg.norm(J)<1e-6

def test_error_map_keeps_the_twist():
    """Every map from these equations satisfies P' W P = W. A wrong sign anywhere in the code breaks this."""
    P=I.error_map(I.START)
    assert np.abs(P.T@I.TWIST@P-I.TWIST).max()/np.abs(P).max()**2<1e-9

@pytest.mark.parametrize('part',[0.1,0.2,0.5,0.8])
def test_cheapest_burn_follows_the_stable_direction(part):
    """The theorem behind the project: the velocity part of the growing mode's row lies along the position part of the dying mode."""
    _,_,stable,row=I.modes(I.fly(I.START,part*I.PERIOD))
    a,b=row[3:]/np.linalg.norm(row[3:]),stable[:3]/np.linalg.norm(stable[:3])
    assert np.linalg.norm(np.cross(a,b))<1e-6

def test_changing_energy_is_cheapest_along_the_motion():
    X=I.fly(I.START,0.2*I.PERIOD)
    h=1e-6
    slope=np.array([(I.energy(X+h*e)-I.energy(X-h*e))/(2*h) for e in np.eye(6)])
    assert np.allclose(slope[3:],-2*X[3:],rtol=1e-6)
    assert np.linalg.norm(slope@I.error_map(X)-slope)/np.linalg.norm(slope)<1e-6
