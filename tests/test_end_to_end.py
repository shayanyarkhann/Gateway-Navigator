"""The whole chain on a flight we made up: raw states in, catalogue, summary and pictures out."""
import json
import numpy as np
import pytest
from gn import catalogue as C,fake,figures as F,horizons as H,mission as M,results as R
from gn.clock import tdb
from gn.constants import CM_S,DAY
from gn.events import SUNLIGHT_GUESS,fit_sunlight
from gn.sky import Sky

def as_reply(t,y):
    """Write states the way Horizons does."""
    rows=[f"{2459580.5+a/DAY:.9f}, A.D. {tdb(a,'%Y-%b-%d %H:%M:%S')}.0000, "+', '.join(f'{q:.15E}' for q in b)+',' for a,b in zip(t,y)]
    return 'API VERSION: 1.2\n$$SOE\n'+'\n'.join(rows)+'\n$$EOE\n'

@pytest.fixture(scope='module')
def flight(windows):
    """Five weeks on the real orbit with three planted burns, one tiny one, and two file joins."""
    t0,y0=windows['OMM-10'][0][4],windows['OMM-10'][1][4]
    sky=Sky(t0,t0+40*DAY)
    rng=np.random.default_rng(12)
    planted=[(t0+d*DAY,fake.random_direction(rng)*s/CM_S) for d,s in((5.93,7.0),(12.4,1.1),(19.05,5.5),(25.61,9.0))]
    joins=[(300,np.array([0.8,-0.5,0.2,3e-6,-2e-6,1e-6])),(700,np.array([-0.2,0.3,0.1,1e-6,1e-6,-2e-6]))]
    t,y=fake.flight(t0,y0,35*24,SUNLIGHT_GUESS,sky,burns=planted,joins=joins,seed=6)
    return t,y,planted

def test_raw_text_to_pictures(flight,tmp_path,monkeypatch):
    t,y,planted=flight
    s=H.Store(tmp_path/'raw')
    s.save('hourly_a','made up',as_reply(t[:401],y[:401]))
    s.save('hourly_b','made up',as_reply(t[400:],y[400:]))
    t2,y2=H.Store(tmp_path/'raw').states()
    assert np.array_equal(t,t2) and np.allclose(y,y2,rtol=1e-14)
    rows,events,push,detail=C.build(t2,y2,log=lambda *_: None)
    assert [e.kind for e in events]==['maintenance','small','join','maintenance','maintenance','join'] or sorted(e.kind for e in events)==['join','join','maintenance','maintenance','maintenance','small']
    for r,(tb,dv) in zip(rows,[q for q in planted if np.linalg.norm(q[1])*CM_S>4]):
        got=np.array([r['dvx_cms'],r['dvy_cms'],r['dvz_cms']])
        assert abs(C.when(r)-tb)<5 and np.linalg.norm(got-dv*CM_S)<0.02
        assert r['hold_cms']+r['timing_cms']+r['neither_cms']==pytest.approx(r['size_cms'])
        assert r['size_spread_cms']<0.05
    assert all(r['status']=='flown' for r in rows) and all(R.other_ways(rows,detail)[0]['share']==pytest.approx(q['share'],abs=0.02) for q in R.other_ways(rows,detail)[:3])
    C.write(tmp_path/'burns.csv',rows,C.FIRST,C.LAST)
    monkeypatch.setattr(M,'RESULTS',tmp_path)
    monkeypatch.setattr(M,'FIGURES',tmp_path/'figures')
    table=C.read(tmp_path/'burns.csv')
    R.save(tmp_path/'summary.json',R.summarise(table))
    R.save(tmp_path/'flight_record.json',R.flight_record(table,[]))
    assert json.loads((tmp_path/'summary.json').read_text(encoding='utf-8'))['maintenance_burns']==3
    F.draw_all(t2,y2,table,events,push)
    assert len(list((tmp_path/'figures').glob('*.png')))==7

def test_sunlight_strength_is_recovered(flight):
    t,y,_=flight
    k=fit_sunlight(t,y,Sky(t[0],t[-1]))
    assert np.abs(k/SUNLIGHT_GUESS-1).max()<0.05
