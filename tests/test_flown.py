"""Telling burns that happened from burns that were only planned, on made-up records where we know the truth."""
import numpy as np
import pytest
from gn import catalogue as C,events as E,fake,flown as W,mission as M
from gn.constants import CM_S,DAY,HOUR
from gn.sky import Sky

@pytest.fixture(scope='module')
def world(windows):
    t0,y0=windows['OMM-22'][0][2],windows['OMM-22'][1][2]
    return t0,y0,Sky(t0-DAY,t0+5*DAY),fake.random_direction(np.random.default_rng(4))*18/CM_S

def record(world,share,slip=0.0):
    """A navigation file with an 18 cm/s burn in its forecast. The engine really does only a share of it, and after 40 hours a new file starts from the true path."""
    t0,y0,sky,plan=world
    # The old file is never perfect, so let the truth start a few hundred metres away.
    true0=y0+np.array([0.2,-0.3,0.1,2e-6,1e-6,-1e-6])
    t,a=fake.flight(t0,y0,72,E.SUNLIGHT_GUESS,sky,burns=[(t0+10.4*HOUR,plan)],shake=(0,0))
    _,b=fake.flight(t0,true0,72,E.SUNLIGHT_GUESS,sky,burns=[(t0+10.4*HOUR,share*plan+slip*np.array([1,-1,1])*1e-6)],shake=(0,0))
    y=np.vstack([a[:40],b[40:]])
    events,push=E.find(t,y,sky)
    C.name_events(events)
    W.second_look(events)
    return events,t,y,push,sky

@pytest.mark.parametrize('share,slip,expected',[(0.0,0.0,'never flown'),(0.5,0.0,'cut short'),(1.08,4.0,'flown')])
def test_the_verdict_matches_what_really_happened(world,share,slip,expected):
    events,*rest=record(world,share,slip)
    assert [e.kind for e in events]==['maintenance','join']
    back=W.look_back(events[0],events,*rest)
    ways=W.two_ways(events[0],events,*rest)
    assert W.verdict(events[0],back,ways)==expected
    dv,source=W.best_guess(events[0],back,expected)
    real=np.linalg.norm(share*world[3]+slip*np.array([1,-1,1])*1e-6)*CM_S
    assert source=='next file' and abs(np.linalg.norm(dv)*CM_S-real)<max(0.35,2*back['blur_cms'])
    assert (ways[1]<ways[0])==(share<0.5) or share==0.5

def test_only_small_jumps_get_a_second_look():
    near,far=(E.Event(0,1,t=M.SETTLED+DAY,dv=np.array([1e-4,0,0]),miss=q,kind='unclear') for q in(24.0,13000.0))
    W.second_look([near,far])
    assert (near.kind,near.found_by,far.kind,far.found_by)==('maintenance','second look','unclear','rule')

def test_nothing_is_said_when_another_burn_comes_first():
    a,b,j=(E.Event(i,i+1,t=M.SETTLED+i*DAY,dv=np.array([1e-4,0,0]),kind=k) for i,k in((1,'maintenance'),(2,'maintenance'),(3,'join')))
    assert W.next_start(a,[a,b,j]) is None and W.next_start(b,[a,b,j])[0] is j

def test_which_way_a_push_points_matters(): assert W.turned(np.array([1.0,0,0]),np.array([-2.0,0,0]))==pytest.approx(180)

def test_a_burn_the_record_leaves_out_is_found(world):
    """The old file knows nothing about an 18 cm/s burn. The new file starts from the path that had it."""
    t0,y0,sky,push=world
    t,a=fake.flight(t0,y0,72,E.SUNLIGHT_GUESS,sky,seed=1)
    _,b=fake.flight(t0,y0,72,E.SUNLIGHT_GUESS,sky,burns=[(t0+20.3*HOUR,push)],seed=2)
    y=np.vstack([a[:50],b[50:]])
    events,k=E.find(t,y,sky)
    C.name_events(events)
    W.second_look(events)
    assert [e.kind for e in events]==['join']
    e,=W.left_out(events,t,y,k,sky)
    assert abs(e.t-t0-20.3*HOUR)<600 and np.linalg.norm(e.dv-push)*CM_S<0.05 and e.found_by=='between files'
    calm=np.vstack([a[:50],fake.flight(t0,y0+np.array([0.5,0.3,-0.4,2e-6,-1e-6,1e-6]),72,E.SUNLIGHT_GUESS,sky,seed=3)[1][50:]])
    events,k=E.find(t,calm,sky)
    C.name_events(events)
    assert W.left_out(events,t,calm,k,sky)==[]
