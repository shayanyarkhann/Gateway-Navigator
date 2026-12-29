"""From raw states to the burn catalogue."""
import csv
from dataclasses import dataclass
import numpy as np
from gn import flown as W,mission as M,targets as T
from gn.clock import seconds_utc,utc
from gn.constants import CM_S,DAY,HOUR
from gn.events import find,meet
from gn.paths import fly
from gn.sky import Sky

@dataclass
class Detail:
    """Things the tables don't hold, but some checks need."""
    aims:dict # burn name to Aims
    dv:dict # burn name to (velocity change as recorded, as flown), km/s

def name_events(events):
    """Say what each event was. Size and date decide, and the limits were fixed before the full record was opened."""
    for e in events:
        if e.kind!='burn': continue
        if e.t<M.ARRIVED: e.kind='transfer' if e.size>=100 else 'small'
        elif e.t<M.SETTLED: e.kind='insertion' if e.size>=100 else 'small'
        else: e.kind='maintenance' if e.size>=M.SMALLEST else 'small'

def refits(e,events,t,y,push,sky):
    """Fit the same burn again from samples further and further away, without reaching into the next event. The spread shows how much the answer depends on that choice."""
    first=max((q.after for q in events if q.t<e.t),default=0)
    last=min((q.before for q in events if q.t>e.t),default=len(t)-1)
    out=[]
    for k in(0,2,5,9):
        i,j=e.before-k,e.after+k
        if k and (i<first or j>last): break
        out.append(meet(t[i],y[i],t[j],y[j],push,sky)[1])
    return np.array(out)

def nearest_join(e,events):
    """Hours from this burn to the last file join before it and the next one after it."""
    d=[(q.t-e.t)/HOUR for q in events if q.kind=='join']
    return max([q for q in d if q<=0],default=None),min([q for q in d if q>0],default=None)

def build(t,y,log=print):
    """Find every event, then work out what each maintenance burn was for."""
    sky=Sky(t[0],t[-1]+75*DAY)
    events,push=find(t,y,sky)
    name_events(events)
    W.second_look(events)
    log(f'  {len(events)} events: '+', '.join(f'{k} {sum(e.kind==k for e in events)}' for k in sorted({e.kind for e in events})))
    missing=W.left_out(events,t,y,push,sky)
    log(f'  {len(missing)} burns found between files that the record leaves out')
    big=sorted([e for e in events if e.kind in('transfer','insertion','maintenance')]+missing,key=lambda e: e.t)
    keep=[e for e in big if e.kind=='maintenance']
    near=[float(np.median(push[max(0,e.before-24):e.after+24])) for e in keep]
    start=[fly(t[e.after],y[e.after],e.t,k,sky) if e.state is None else e.state for e,k in zip(keep,near)]
    log(f'  following {len(keep)} maintenance burns through their next {T.LOOK} closest approaches')
    aims=T.look_ahead([e.t for e in keep],start,near,sky) if keep else []
    rows,extra=[],{id(e):(k,s,a) for e,k,s,a in zip(keep,near,start,aims)}
    names,flown,aims_by_name={},{},{}
    for e in big:
        k=float(np.median(push[max(0,e.before-24):e.after+24]))
        listed=e.state is None
        before,after=nearest_join(e,events)
        name=f'OMM-{M.orbit_number(e.t)}' if e.kind=='maintenance' else M.NAMES.get(utc(e.t)[:10],'')
        names[name]=names.get(name,0)+1
        if name and names[name]>1: name+=' bcd'[names[name]-1] # a second burn on the same lap
        row={'name':name,'kind':e.kind,'in_record':'yes' if listed else 'no','time_utc':utc(e.t),'paths_miss_m':e.miss,'join_before_h':before,'join_after_h':after}
        if listed:
            again=refits(e,events,t,y,k,sky)
            sizes=np.linalg.norm(again,axis=1)*CM_S
            row|={'dvx_cms':e.dv[0]*CM_S,'dvy_cms':e.dv[1]*CM_S,'dvz_cms':e.dv[2]*CM_S,'size_cms':e.size,'size_spread_cms':float(np.ptp(sizes)/2),'direction_spread_deg':max(T.degrees_between(q,e.dv) for q in again)}
        if id(e) in extra:
            _,s,a=extra[id(e)]
            R=sky.rotating(e.t)[0]
            arriving=fly(t[e.before],y[e.before],e.t,k,sky) # just before the engine fires
            row|={'hours_to_perilune':(a.t[0]-e.t)/HOUR if np.isfinite(a.t[0]) else None,'true_anomaly_deg':T.true_anomaly(s[:3],s[3:]),'rotating_anomaly_deg':T.rotating_anomaly(e.t,arriving,sky),
                'side_deg':float(np.degrees(np.arcsin(abs(R[1]@T.unit(e.dv)))))}
            # A burn that sends the spacecraft out of this orbit has no later closest approach to aim at, so its split stays blank.
            if a.comes_round(T.PUBLISHED_AIM):
                cut=T.split(e.dv,a)
                if listed: row|={'hold_cms':cut['hold'],'timing_cms':cut['timing'],'neither_cms':cut['neither'],'timing_alone_cms':cut['timing_alone']}
                row|={'stability_angle_deg':T.degrees_between(e.dv,a.speed_push[T.PUBLISHED_AIM-1]),'arrival_shift_min':cut['shift_min'],'speed_change_ms':cut['speed_change_ms']}
                row|={f'miss_{i+1}_deg':float(m) if np.isfinite(m) else None for i,m in enumerate(T.misses(e.dv,a))}
        flown[id(e)]=W.add_columns(row,e,extra[id(e)][2] if id(e) in extra else None,events,t,y,push,sky)
        if id(e) in extra: aims_by_name[name]=extra[id(e)][2]
        row['note']=M.NOTES.get(name,'')
        rows.append(row)
    events=sorted(events+missing,key=lambda e: e.t)
    return rows,events,push,Detail(aims_by_name,{r['name']:(e.dv,flown[id(e)]) for r,e in zip(rows,big) if r['name']})

DIGITS={'size_spread_cms':4,'direction_spread_deg':4,'paths_miss_m':2,'join_before_h':1,'join_after_h':1,'hours_to_perilune':2,'true_anomaly_deg':1,'rotating_anomaly_deg':2,'arrival_shift_min':1,'speed_change_ms':1,'next_file_turn_deg':1,'next_file_after_h':1}

FIRST=('name','kind','status','in_record','time_utc','size_cms','flown_cms','flown_from','dvx_cms','dvy_cms','dvz_cms','flown_dvx_cms','flown_dvy_cms','flown_dvz_cms') # the columns most people want
LAST=('found_by','note')

def write(path,rows,first=(),last=()):
    path.parent.mkdir(parents=True,exist_ok=True)
    names=list(dict.fromkeys(k for r in rows for k in r))
    names=[*first,*(k for k in names if k not in first+last),*last]
    def show(k,v): return '' if v is None else v if isinstance(v,str) else f'{v:.{DIGITS.get(k,3)}f}' if isinstance(v,float) else v
    with open(path,'w',newline='',encoding='utf-8') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(names)
        w.writerows([show(k,r.get(k)) for k in names] for r in rows)

def read(path):
    def value(q):
        if q=='': return None
        try: return float(q)
        except ValueError: return q
    with open(path,encoding='utf-8') as f: return [{k:value(v) for k,v in r.items()} for r in csv.DictReader(f)]

def event_rows(events): return [{'time_utc':utc(e.t),'kind':e.kind if e.state is None else 'left out','size_cms':e.size,'paths_miss_m':e.miss} for e in events]

def when(row): return seconds_utc(row['time_utc'].replace('T',' ').replace('Z',''))
