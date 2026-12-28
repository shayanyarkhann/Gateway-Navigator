"""The numbers frozen in PROTOCOL.md. If one of these fails, the rules were changed after the data was opened."""
from gn import events as E,mission as M,results as R,targets as T
from gn.clock import utc

def test_frozen_numbers():
    assert (E.SPEED_FLAG,E.PLACE_FLAG,E.CLEAN_MISS,E.CLEAN_SHARE,E.HIDDEN_SIZE,E.HIDDEN_FACTOR)==(0.10,5.0,2.0,0.002,4.0,5.0)
    assert (M.FIRST_DAY,M.LAST_DAY,M.SMALLEST)==('2022-Jul-05','2026-Jul-15',4.0)
    assert (utc(M.ARRIVED),utc(M.SETTLED),utc(M.RULE_ENDS))==('2022-11-14T00:00:00Z','2022-11-19T00:00:00Z','2025-07-01T00:00:00Z')
    assert M.TESTED==('OMM-5','OMM-10','OMM-13','OMM-22')
    assert (R.RULE_LIMIT,R.COUNT_SLACK,R.SIZE_SLACK,R.ENOUGH)==(5.0,1,0.03,10)
    assert (T.LOOK,T.PUBLISHED_AIM)==(10,7)
