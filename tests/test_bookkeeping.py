"""Data handling, statistics and the summary."""
import json
import numpy as np
import pytest
from gn import catalogue as C,horizons as H,mission as M,results as R,stats as S
from gn.clock import seconds,seconds_utc,tdb,utc
REPLY="""API VERSION: 1.2
$$SOE
2459934.500000000, A.D. 2022-Dec-21 00:00:00.0000, -1.846628498596806E+04,  2.587840942470250E+04, -5.955526976370553E+04, -4.188932605120293E-02, -1.547796666674914E-02,  1.129387628090626E-01,
2459934.541666667, A.D. 2022-Dec-21 01:00:00.0000, -1.861572679694753E+04,  2.581698019273016E+04, -5.914069055250188E+04, -4.112596388609308E-02, -1.865267065954052E-02,  1.173867345421853E-01,
$$EOE
"""

def test_dates_survive_a_round_trip():
    t=seconds('2022-Dec-21 10:06')
    assert tdb(t)=='2022-Dec-21 10:06' and utc(seconds_utc('2022-12-21 10:06'))=='2022-12-21T10:06:00Z'
    assert seconds_utc('2022-12-21 10:06')-t==pytest.approx(69.184)

def test_reading_a_horizons_reply():
    t,y=H.parse(REPLY)
    assert np.diff(t)[0]==3600 and y.shape==(2,6) and y[0,0]==-18466.28498596806 and y[1,5]==0.1173867345421853

def test_an_empty_reply_is_an_error():
    with pytest.raises(ValueError): H.parse('No ephemeris for target "CAPSTONE" after A.D. 2026')

def test_blocks_cover_the_mission_without_gaps():
    b=list(H.blocks(M.FIRST_DAY,M.LAST_DAY))
    assert b[0][0]==M.FIRST_DAY and b[-1][1]==M.LAST_DAY and all(x[1]==z[0] for x,z in zip(b,b[1:]))

def test_a_changed_file_is_noticed(tmp_path):
    s=H.Store(tmp_path)
    s.save('hourly_20221221','http://example',REPLY)
    assert H.Store(tmp_path).states()[0].shape==(2,)
    s.known['hourly_20221221']['sha256']='0'*64
    with pytest.raises(ValueError): s.load('hourly_20221221')

def test_missing_hours_are_reported():
    t=3600.0*np.array([0,1,2,5,6])
    assert len(H.missing_hours(t))==1

def test_luck_matches_a_direct_simulation():
    rng=np.random.default_rng(1)
    v=rng.normal(size=(40000,9,3))
    miss=np.degrees(np.arcsin(np.abs(v[...,2])/np.linalg.norm(v,axis=2)))
    assert np.mean(np.median(miss,axis=1)<20)==pytest.approx(S.luck(9,20),abs=0.01)
    assert np.median(miss)==pytest.approx(30,abs=0.3)

def test_share_range_brackets_the_share():
    rng=np.random.default_rng(2)
    size=rng.uniform(5,80,60)
    hold=size*rng.uniform(0,1,60)
    low,high=S.share_range(hold,size)
    assert low<S.share(hold,size)<high and S.share_range(hold,size)==(low,high)

def fake_rows(n=30):
    rng=np.random.default_rng(3)
    rows=[]
    for i in range(n):
        size=float(rng.uniform(6,78))
        rows.append({'name':f'OMM-{5+3*i}','kind':'maintenance','time_utc':utc(M.FIFTH+3*i*6.5624*86400),'size_cms':size,'hold_cms':0.6*size,'timing_cms':0.39*size,'neither_cms':0.01*size,'timing_alone_cms':0.7*size,
            'side_deg':12.0,'true_anomaly_deg':199.0,**{f'miss_{k}_deg':[37,37,16,15,8,3,0.3,0.4,1,3][k-1]*1.0 for k in range(1,11)}})
    return rows

def test_summary_on_made_up_burns(tmp_path):
    s=R.summarise(fake_rows())
    assert s['prediction_1_rule']['passed'] and s['prediction_2_distance']['passed'] and s['prediction_2_distance']['best_look_ahead']==7
    f=s['measurement_3_share']
    assert f['share']==pytest.approx(0.6) and f['schedule_first']['share']==pytest.approx(0.29)
    R.save(tmp_path/'s.json',s)
    assert json.loads((tmp_path/'s.json').read_text(encoding='utf-8'))['maintenance_burns']==30

def test_a_burn_that_leaves_the_orbit_is_listed_but_not_split():
    rows=fake_rows()
    whole=R.summarise(rows)['measurement_3_share']['total_ms']
    for k in rows[-1]:
        if k[:4] in('hold','timi','neit','miss') and k!='time_utc': rows[-1][k]=None
    s=R.summarise(rows)
    assert s['maintenance_burns']==30 and s['left_the_orbit']==[rows[-1]['name']]
    assert s['measurement_3_share']['total_ms']==pytest.approx(whole-rows[-1]['size_cms']/100)

def test_error_messages_and_short_replies_are_not_saved():
    check=H.complete('2022-Dec-21','2022-Dec-22')
    with pytest.raises(ValueError): check('No ephemeris for target "CAPSTONE" after A.D. 2026')
    with pytest.raises(ValueError): check(REPLY)

def test_too_few_burns_stay_undecided(): assert R.rule(fake_rows(5))['passed'] is None

def test_predictions_can_fail():
    rows=fake_rows()
    for r in rows: r['miss_7_deg']=r['miss_8_deg']=40.0
    s=R.summarise(rows)
    assert not s['prediction_1_rule']['passed'] and not s['prediction_2_distance']['passed']

def test_catalogue_file_round_trip(tmp_path):
    rows=fake_rows(4)
    C.write(tmp_path/'b.csv',rows)
    back=C.read(tmp_path/'b.csv')
    assert back[2]['name']==rows[2]['name'] and back[2]['size_cms']==pytest.approx(rows[2]['size_cms'],abs=1e-3)
