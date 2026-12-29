"""Real CAPSTONE states that every test can share, so the tests run without a network."""
from pathlib import Path
import numpy as np
import pytest
from gn.clock import seconds
from gn.constants import DAY,EPOCH_JD
from gn.sky import Sky
HERE=Path(__file__).parent/'data'

@pytest.fixture(scope='session')
def windows():
    """Four short stretches, sampled every six hours, each holding one burn whose size the operators published."""
    out={}
    for line in (HERE/'six_hourly_windows.txt').read_text(encoding='utf-8').splitlines():
        if line[:1]!='W': continue
        p=line.split()
        out.setdefault('OMM-'+p[0][1:],[]).append([round((float(p[1])-EPOCH_JD)*DAY)]+[float(q) for q in p[2:]])
    return {k:(np.array(v)[:,0],np.array(v)[:,1:]) for k,v in out.items()}

@pytest.fixture(scope='session')
def hourly():
    """Two hourly stretches: one with a file join just after a close pass by the Moon, one with burn OMM-5."""
    rows=[q.split() for q in (HERE/'hourly_sample.txt').read_text(encoding='utf-8').splitlines()]
    t=np.array([seconds(r[0]+' '+r[1]) for r in rows])
    y=np.array([[float(q) for q in r[2:]] for r in rows])
    cut=int(np.flatnonzero(np.diff(t)>3600)[0])+1
    return {'join':(t[:cut],y[:cut]),'burn':(t[cut:],y[cut:])}

@pytest.fixture(scope='session')
def sky(windows):
    t=np.concatenate([w[0] for w in windows.values()])
    return Sky(t.min()-10*DAY,t.max()+80*DAY)
