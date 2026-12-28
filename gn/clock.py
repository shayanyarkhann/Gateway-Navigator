"""Turning dates into seconds and back. Horizons speaks TDB, people speak UTC."""
from datetime import datetime,timedelta
from gn.constants import DAY,EPOCH_JD,TDB_MINUS_UTC
START=datetime(2022,1,1)
FORMATS=('%Y-%b-%d %H:%M:%S.%f','%Y-%b-%d %H:%M:%S','%Y-%b-%d %H:%M','%Y-%m-%d %H:%M:%S','%Y-%m-%d %H:%M','%Y-%m-%dT%H:%M:%SZ','%Y-%b-%d','%Y-%m-%d')

def seconds(text):
    """'2022-Dec-21 10:00' (TDB) to seconds since the start of 2022."""
    for f in FORMATS:
        try: return (datetime.strptime(text.strip(),f)-START).total_seconds()
        except ValueError: continue
    raise ValueError(f"can't read the date {text!r}")

def seconds_utc(text): return seconds(text)+TDB_MINUS_UTC

def _stamp(t,fmt): return (START+timedelta(seconds=float(t))).strftime(fmt)

def tdb(t,fmt='%Y-%b-%d %H:%M'): return _stamp(t,fmt)

def utc(t,fmt='%Y-%m-%dT%H:%M:%SZ'): return _stamp(round(float(t)-TDB_MINUS_UTC),fmt)

def julian(t): return EPOCH_JD+t/DAY
