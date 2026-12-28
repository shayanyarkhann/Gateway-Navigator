"""The open questions, tried on made-up data where we know the answer."""
import numpy as np
import pytest
from gn import catalogue as C,events as E,explore as X,fake,mission as M
from gn.clock import utc
from gn.constants import CM_S,DAY,HOUR
from gn.sky import Sky

def rows(late_position=199.0,late_best=7,n=60):
    rng=np.random.default_rng(5)
    out=[]
    for i in range(n):
        t=M.FIFTH+3*i*6.5624*DAY
        late=t>=M.RULE_ENDS
        size=float(rng.uniform(6,78))
        best=late_best if late else 7
        out.append({'name':f'OMM-{5+3*i}','kind':'maintenance','time_utc':utc(t),'size_cms':size,'hold_cms':size*(0.3+0.6*size/80),'true_anomaly_deg':(late_position if late else 199.0)+rng.normal(),
            **{f'miss_{k}_deg':0.5 if k==best else 20.0 for k in range(1,11)}})
    return out

def test_a_link_between_size_and_purpose_is_seen():
    s=X.size_and_purpose(rows(),rounds=500)
    assert s['rank_correlation']>0.95 and s['chance_by_luck']<0.01 and s['median_hold_share_bigger_half']>s['median_hold_share_smaller_half']

def test_no_change_of_plan_when_there_is_none(): assert X.plan_changes(rows())['groups']==[]

@pytest.mark.parametrize('change',[{'late_position':180.0},{'late_best':3}])
def test_a_change_of_plan_is_noticed(change):
    p=X.plan_changes(rows(**change))
    g,=p['groups']
    assert g['burns']==p['later_burns'] and (g['closer_target']==[3] if 'late_best' in change else abs(g['median_position_deg']-180)<2)

def test_the_next_file_reveals_what_the_engine_really_did(windows):
    """The record holds a planned burn, the engine does something else, and a day later a new file starts from the real path."""
    t0,y0=windows['OMM-22'][0][2],windows['OMM-22'][1][2]
    sky=Sky(t0-DAY,t0+5*DAY)
    plan=fake.random_direction(np.random.default_rng(8))*6.36/CM_S
    real=1.13*plan+np.array([4,-3,2])*1e-6
    wheels=(t0+30.3*HOUR,np.array([5e-6,8e-6,-3e-6]))
    fly=lambda dv: fake.flight(t0,y0,72,E.SUNLIGHT_GUESS,sky,burns=[(t0+10.4*HOUR,dv),wheels],shake=(0,0))
    (t,a),(_,b)=fly(plan),fly(real)
    y=np.vstack([a[:40],b[40:]])
    events,push=E.find(t,y,sky)
    for e in events: e.t+=M.SETTLED-t0
    C.name_events(events)
    for e in events: e.t-=M.SETTLED-t0
    assert [e.kind for e in events]==['maintenance','small','join']
    v=X.next_file(events[0],events,t,y,push,sky)
    size=np.linalg.norm(real)*CM_S
    assert abs(events[0].size-6.36)<0.01 and abs(v['size_cms']-size)<0.02 and v['gap_km']<0.005 and v['turned_deg']>3
