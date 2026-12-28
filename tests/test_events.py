"""Can the finder recover real burns with known sizes, and planted burns with known everything?"""
import numpy as np
import pytest
from gn import events as E,fake,mission as M
from gn.clock import seconds_utc
from gn.constants import CM_S,DAY,HOUR
from gn.sky import Sky

@pytest.mark.parametrize('name,size,when',[('OMM-5',63.37,'2022-12-21 10:07'),('OMM-10',31.43,'2023-01-23 01:06'),('OMM-13',18.70,'2023-02-12 03:25'),('OMM-22',6.36,'2023-04-11 21:40')])
def test_the_four_published_burns(windows,sky,name,size,when):
    events,_=E.find(*windows[name],sky)
    burns=[e for e in events if e.kind=='burn' and e.size>1]
    assert len(burns)==1
    assert abs(burns[0].size/size-1)<0.005
    assert abs(burns[0].t-seconds_utc(when))<120
    assert burns[0].miss<1

def test_hourly_data_gives_the_same_burn(windows,hourly,sky):
    a,=[e for e in E.find(*windows['OMM-5'],sky)[0] if e.size>1]
    b,=[e for e in E.find(*hourly['burn'],sky)[0] if e.size>1]
    assert abs(a.size-b.size)<0.1 and abs(a.t-b.t)<10

def test_the_known_file_join_is_not_called_a_burn(hourly,sky):
    e,=E.find(*hourly['join'],sky)[0]
    assert e.kind=='join' and 5000<e.miss<6000

@pytest.mark.parametrize('size',[1,5,30,80])
def test_planted_burns_come_back(windows,sky,size):
    rng=np.random.default_rng(size)
    t0,y0=windows['OMM-13'][0][2],windows['OMM-13'][1][2]
    dv=fake.random_direction(rng)*size/CM_S
    tb=t0+HOUR*rng.uniform(5,20)
    jump=np.array([0.4,-0.2,0.1,1e-6,2e-6,-1e-6])
    t,y=fake.flight(t0,y0,60,E.SUNLIGHT_GUESS,sky,burns=[(tb,dv)],joins=[(45,jump)],seed=size)
    events,_=E.find(t,y,sky)
    assert [e.kind for e in events]==['burn','join']
    assert abs(events[0].size/size-1)<0.005 and abs(events[0].t-tb)<30 and np.linalg.norm(events[0].dv-dv)<0.005*size/CM_S+1e-8

def test_a_burn_right_next_to_a_join_is_still_found(windows,sky):
    t0,y0=windows['OMM-10'][0][4],windows['OMM-10'][1][4]
    dv=np.array([5e-5,-8e-5,4e-5])
    t,y=fake.flight(t0,y0,40,E.SUNLIGHT_GUESS,sky,burns=[(t0+20.4*HOUR,dv)],joins=[(20,np.array([1.5,0.3,-0.8,3e-6,-2e-6,1e-6]))],seed=3)
    assert [e.kind for e in E.find(t,y,sky)[0]]==['join','burn']

def test_a_burn_under_a_join_is_marked_unclear(windows,sky):
    t0,y0=windows['OMM-10'][0][4],windows['OMM-10'][1][4]
    dv=np.array([15e-5,-20e-5,10e-5])
    t,y=fake.flight(t0,y0,40,E.SUNLIGHT_GUESS,sky,burns=[(t0+19.6*HOUR,dv)],joins=[(20,np.array([0.3,0.1,-0.2,1e-6,-1e-6,1e-6]))],seed=4)
    assert [e.kind for e in E.find(t,y,sky)[0]]==['unclear']

def test_simulated_flights_meet_the_protocol(windows):
    """A small version of 'python -m gn simulate': 30 planted burns, each with a file join nearby, and 100 quiet days with patches of shadow."""
    t,y=(np.concatenate([w[k] for w in windows.values()]) for k in(0,1))
    out,rows=fake.campaign(t,y,np.full(len(t),E.SUNLIGHT_GUESS),Sky(t.min()-DAY,t.max()+10*DAY),flights=30)
    assert out['passed'] and out['events_in_quiet_days']==0 and out['false_burns_in_planted_flights']==0
    assert sum(r['found'] for r in rows)>=28

def test_orbit_numbers_match_the_operators():
    for name,date in(('OMM-5','2022-12-21 10:07'),('OMM-10','2023-01-23 01:06'),('OMM-13','2023-02-12 03:25'),('OMM-22','2023-04-11 21:40')):
        assert f'OMM-{M.orbit_number(seconds_utc(date))}'==name
