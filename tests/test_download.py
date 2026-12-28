"""The download, run against a stand-in for JPL, so that a real run can't trip over our own code."""
import urllib.parse
import numpy as np
import pytest
from gn import __main__ as cli,horizons as H,mission as M
from gn.clock import seconds,tdb
from gn.constants import DAY

def pretend_jpl(url,date='Mon Jan  4 10:00:00 2027'):
    q={k:v[0].strip("'") for k,v in urllib.parse.parse_qs(urllib.parse.urlparse(url).query).items()}
    assert q['COMMAND']=='-1176' and q['format']=='text'
    if q['MAKE_EPHEM']=='NO': return f'API VERSION: 1.2\nRevised: Jul 20, 2026  asked on {date}\n'
    assert (q['CENTER'],q['REF_SYSTEM'],q['REF_PLANE'],q['OUT_UNITS'],q['STEP_SIZE'],q['VEC_CORR'])==('500@301','ICRF','FRAME','KM-S','1h','NONE')
    rows=[]
    for t in np.arange(seconds(q['START_TIME']),seconds(q['STOP_TIME'])+1,3600.0):
        y=[1e4+t*1e-4,-2e4,3e4,0.1,-0.2,0.3]
        rows.append(f"{2459580.5+t/DAY:.9f}, A.D. {tdb(t,'%Y-%b-%d %H:%M:%S')}.0000, "+', '.join(f'{v: .15E}' for v in y)+',')
    return f'API VERSION: 1.2\nasked on {date}\n$$SOE\n'+'\n'.join(rows)+'\n$$EOE\n'

@pytest.fixture
def jpl(monkeypatch,tmp_path):
    calls=[]
    monkeypatch.setattr(H,'ask',lambda url: calls.append(url) or pretend_jpl(url))
    monkeypatch.setattr(H.time,'sleep',lambda s: None)
    monkeypatch.setattr(M,'RAW',tmp_path/'raw')
    return calls

def test_the_whole_mission_arrives_complete(jpl):
    cli.fetch(None)
    t,y=H.Store(M.RAW).states()
    assert len(t)==(seconds(M.LAST_DAY)-seconds(M.FIRST_DAY))/3600+1 and not H.missing_hours(t)
    assert (tdb(t[0]),tdb(t[-1]))==('2022-Jul-05 00:00','2026-Jul-15 00:00') and y.shape==(len(t),6)
    n=len(jpl)
    cli.fetch(None)
    assert len(jpl)==n # a second run asks for nothing it already has

def test_checking_again_notices_a_change(jpl,monkeypatch,capsys):
    cli.fetch(None)
    monkeypatch.setattr(H,'ask',lambda url: pretend_jpl(url,'Tue Jan  5 11:00:00 2027'))
    cli.verify(None) # a different date in the header doesn't count
    monkeypatch.setattr(H,'ask',lambda url: pretend_jpl(url).replace('3.000000000000000E+04','3.000000100000000E+04'))
    with pytest.raises(SystemExit): cli.verify(None)
