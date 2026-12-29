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

# Burns before the maintenance phase, by date. The operators' table lists TCM-1a and TCM-1c but no 1b, so that name is a guess.
NAMES={'2022-07-07':'TCM-1a','2022-07-09':'TCM-1b','2022-07-12':'TCM-1c','2022-07-26':'TCM-2','2022-09-08':'TCM-3','2022-10-27':'TCM-4','2022-11-14':'NIM','2022-11-16':'ICM-1','2022-11-18':'ICM-2'}
UNCLEAR='Unclear by the frozen rule. The paths miss each other by more than 2 m, so the burn was long or came in parts.'
ODD="Doesn't fit the steering rule at any look-ahead. Possibly a test."
NOTES={'TCM-1b':'The name is a guess. The operators list 1a and 1c only.','NIM':'The record seems to hold an early version of this burn. The next file gives 17.85 m/s, but with a blur of 1.6 m/s.',
    'OMM-45':UNCLEAR,'OMM-56':UNCLEAR+' The operators say it was cut short.','OMM-95':"Not in the record. Found where two navigation files cross, which gives the size well but not the time. The operators' chart puts it about a day later, on 2 August.",'OMM-124':UNCLEAR,'OMM-70':'The next file also holds about 10 cm/s that no event in the record explains.','OMM-81':'The operators say it was cut short too.','OMM-82':'The operators say it was cut short too.',
    'OMM-193b':ODD,'OMM-199':ODD,'OMM-199b':ODD,'OMM-203':'Takes the spacecraft out of this orbit, so there is nothing to split.'}

def orbit_number(t): return 5+round((t-FIFTH)/(ORBIT_DAYS*DAY))

def table(name):
    lines=[q for q in (DATA/name).read_text(encoding='utf-8').splitlines() if q and q[0]!='#']
    return list(csv.DictReader(lines))

def published(name='published_burns.csv'): return [{'name':r['name'],'near':seconds(r['near']),'planned':float(r['planned'])*100,'rebuilt':float(r['rebuilt'])*100} for r in table(name)]

def counts(): return [{'date':r['date'],'t':seconds_utc(r['date'])+DAY,'count':int(r['count']),'source':r['source']} for r in table('published_counts.csv')]
