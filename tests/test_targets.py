"""Does the steering calculation predict what really happens, and does it agree with the operators' published rule?"""
import numpy as np
import pytest
from gn import events as E,targets as T
from gn.constants import CM_S,ORBIT_DAYS
from gn.paths import fly,fly_ahead

@pytest.fixture(scope='module')
def four(windows,sky):
    """The four published burns, each with its next seven closest approaches."""
    names,burns,starts=[],[],[]
    for name,(t,y) in windows.items():
        e=max(E.find(t,y,sky)[0],key=lambda q:q.size)
        names.append(name)
        burns.append(e)
        starts.append(fly(t[e.after],y[e.after],e.t,E.SUNLIGHT_GUESS,sky))
    aims=T.look_ahead([e.t for e in burns],starts,E.SUNLIGHT_GUESS,sky,count=7)
    return {n:(e,s,a) for n,e,s,a in zip(names,burns,starts,aims)}

def test_nudges_predict_a_separate_careful_flight(four,sky):
    """Give the spacecraft a small extra burn, fly it with the other integrator, and compare the arrival with the prediction."""
    e,start,aims=four['OMM-13']
    dv=np.array([3.0,-2.0,1.5])*1e-8
    def arrive(y):
        s=fly_ahead(e.t,y,7.5*ORBIT_DAYS,E.SUNLIGHT_GUESS,sky)
        t=s.t_events[0][6]
        return t,sky.rotating_velocity(t,s.sol(t)[:3],s.sol(t)[3:])[0]
    (t0,v0),(t1,v1)=arrive(start),arrive(start+np.concatenate([np.zeros(3),dv]))
    assert t0==pytest.approx(aims.t[6],abs=1.0)
    assert t1-t0==pytest.approx(aims.time_push[6]@dv,rel=0.01)
    assert v1-v0==pytest.approx(aims.speed_push[6]@dv,rel=0.01)

def test_known_burns_follow_the_published_rule(four):
    m=np.array([T.misses(e.dv,a) for e,_,a in four.values()])
    assert m[:,6].max()<1.0 # 7th closest approach, as published
    assert np.median(m[:,:5],axis=0).min()>5.0 # nothing nearer explains them

def test_burns_happen_where_the_operators_say(four):
    for _,s,_ in four.values(): assert 185<T.true_anomaly(s[:3],s[3:])<205

def test_split_gets_back_what_we_put_in(four):
    _,_,a=four['OMM-10']
    along=T.unit(a.speed_push[6])
    normal=T.unit(np.cross(a.speed_push[6],a.time_push[6]))
    across=np.cross(normal,along)
    c=T.split((3*along+4*across)/CM_S,a)
    assert c['hold']==pytest.approx(3) and c['timing']==pytest.approx(2) and c['neither']==pytest.approx(0,abs=1e-9)
    c=T.split((3*along+4*across+12*normal)/CM_S,a)
    assert c['neither']==pytest.approx(8) and c['hold']+c['timing']+c['neither']==pytest.approx(13)

def test_flying_the_orbit_only_burn_agrees_with_the_split(four,sky):
    """Aims at the 2nd closest approach instead of the 7th, just to keep the test short. docs/VALIDATION.md has the full version."""
    e,start,a=four['OMM-22']
    x,=T.alone(e.t,start,e.dv,E.SUNLIGHT_GUESS,sky,aim=2)
    size=np.linalg.norm(x)*CM_S
    assert size<e.size and size==pytest.approx(T.split(e.dv,a,aim=2)['hold'],rel=0.01)

def test_a_path_that_leaves_has_nothing_to_aim_at(four,sky):
    e,start,_=four['OMM-13']
    away=start.copy()
    away[3:]*=-6 # straight back out, much too fast to return
    a,=T.look_ahead(e.t,away,E.SUNLIGHT_GUESS,sky,count=1)
    assert not a.comes_round(1) and np.isnan(T.misses(e.dv,a)).all()
    assert all(q.comes_round(7) for _,_,q in four.values())

def test_timing_part_leaves_the_speed_alone(four):
    e,_,a=four['OMM-13']
    along=T.unit(a.speed_push[6])
    assert abs(a.speed_push[6]@(e.dv-(e.dv@along)*along))<1e-12
