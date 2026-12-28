"""Dates and published facts about CAPSTONE that the rest of the code leans on."""
import csv
from pathlib import Path
from gn.clock import seconds,seconds_utc
from gn.constants import DAY,ORBIT_DAYS
ROOT=Path(__file__).resolve().parent.parent
RAW,DATA,RESULTS,FIGURES=ROOT/'data'/'raw',ROOT/'data',ROOT/'results',ROOT/'docs'/'figures'
FIRST_DAY,LAST_DAY='2022-Jul-05','2026-Jul-15' # JPL: the file starts on 4 July 2022, and is pure forecast after 15 July 2026
ARRIVED=seconds_utc('2022-11-14') # insertion was at about 00:40 UTC that day
SETTLED=seconds_utc('2022-11-19') # the two clean-up burns are over by then, so what follows is maintenance
RULE_ENDS=seconds_utc('2025-07-01') # the operators' last paper describing the rule came out in August 2025
SMALLEST=4.0 # cm/s. The operators don't plan burns under 5, and small burns can come out about a fifth weaker than planned.
TESTED=('OMM-5','OMM-10','OMM-13','OMM-22') # the four burns we looked at before the rules were frozen
FIFTH=seconds_utc('2022-12-21 10:07') # OMM-5. The operators number burns by orbit, skipped ones included, so one date fixes them all.

def orbit_number(t): return 5+round((t-FIFTH)/(ORBIT_DAYS*DAY))

def table(name):
    lines=[q for q in (DATA/name).read_text().splitlines() if q and q[0]!='#']
    return list(csv.DictReader(lines))

def published(): return [{'name':r['name'],'near':seconds(r['near']),'planned':float(r['planned'])*100,'rebuilt':float(r['rebuilt'])*100} for r in table('published_burns.csv')]

def counts(): return [{'date':r['date'],'t':seconds_utc(r['date'])+DAY,'count':int(r['count']),'source':r['source']} for r in table('published_counts.csv')]
