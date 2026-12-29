"""The answers. summarise is the frozen protocol, exactly as it was written before the record was opened. flight_record is the picture after taking out burns that never happened."""
import json,re
import numpy as np
from gn import mission as M,stats as S
from gn.catalogue import when
from gn.constants import DAY
from gn.clock import seconds_utc
from gn.targets import LOOK,PUBLISHED_AIM,split
RULE_LIMIT=5.0 # degrees. Prediction 1 passes if the median miss is below this.
COUNT_SLACK=1 # how far a burn count may differ from the operators' and still pass
SIZE_SLACK=0.03 # a recovered size must be this close to the planned or the rebuilt value

def col(rows,name): return np.array([r[name] for r in rows],float)

ENOUGH=10 # with fewer fresh burns than this, predictions 1 and 2 stay undecided

def rule(rows):
    """Prediction 1: burns lie in the plane that the operators' published rule predicts, and closer to it than to the orbit's plane of symmetry."""
    m,side=col(rows,f'miss_{PUBLISHED_AIM}_deg'),col(rows,'side_deg')
    return {'burns':len(m),'median_miss_deg':float(np.median(m)),'worst_miss_deg':float(m.max()),'limit_deg':RULE_LIMIT,'chance_by_luck_at_most':S.luck(len(m),RULE_LIMIT),
        'median_angle_from_symmetry_plane_deg':float(np.median(side)),'passed':bool(np.median(m)<RULE_LIMIT and np.median(m)<np.median(side)) if len(m)>=ENOUGH else None}

def distance(rows):
    """Prediction 2: the 7th or 8th closest approach explains the burns better than any of the first five."""
    med=[float(np.nanmedian(col(rows,f'miss_{k}_deg'))) for k in range(1,LOOK+1)]
    return {'burns':len(rows),'median_miss_by_look_ahead_deg':med,'best_look_ahead':int(np.argmin(med))+1,'passed':bool(min(med[6:8])<min(med[:5])) if len(rows)>=ENOUGH else None}

def fuel(rows,flown=False):
    """Measurement 3: the share of maneuver expenditure that holding the orbit needed on its own.
    schedule_first is the same sum done the other way round: pay for the arrival time first, and see what the orbit adds."""
    names=('flown_hold_cms','flown_timing_cms','flown_neither_cms','flown_timing_alone_cms','flown_cms') if flown else ('hold_cms','timing_cms','neither_cms','timing_alone_cms','size_cms')
    h,g,n,a,s=(col(rows,k) for k in names)
    low,high=S.share_range(h,s)
    left=h+g-a
    return {'burns':len(rows),'total_ms':float(s.sum()/100),'hold_ms':float(h.sum()/100),'timing_ms':float(g.sum()/100),'neither_ms':float(n.sum()/100),
        'share':S.share(h,s),'range95':[low,high],'schedule_first':{'timing_alone_ms':float(a.sum()/100),'orbit_adds_ms':float(left.sum()/100),'share':S.share(left,s),'range95':list(S.share_range(left,s))}}

def compare_sizes(rows,limit_days=4,table='published_burns.csv'):
    """Line up each published burn with the recovered one closest in time."""
    out=[]
    for p in M.published(table):
        close=[r for r in rows if abs(when(r)-p['near'])<limit_days*DAY]
        if not close:
            out.append({'name':p['name'],'found':False,'passed':False})
            continue
        r=min(close,key=lambda q: min(abs(q['size_cms']-p['planned']),abs(q['size_cms']-p['rebuilt'])))
        off={k:r['size_cms']/p[k]-1 for k in('planned','rebuilt')}
        best=min(off,key=lambda k: abs(off[k]))
        out.append({'name':p['name'],'found':True,'time_utc':r['time_utc'],'size_cms':r['size_cms'],'planned_cms':p['planned'],'rebuilt_cms':p['rebuilt'],
            'closest_to':best,'off_by':off[best],'passed':abs(off[best])<=SIZE_SLACK})
    return out

def compare_counts(rows):
    out=[]
    for c in M.counts():
        n=sum(when(r)<c['t'] for r in rows)
        out.append({'date':c['date'],'published':c['count'],'found':n,'passed':abs(n-c['count'])<=COUNT_SLACK})
    return out

def yearly(rows):
    s=col(rows,'size_cms')
    years=(when(rows[-1])-M.SETTLED)/(365.25*DAY)
    return {'burns':len(rows),'years':years,'ms_per_year':float(s.sum()/100/years),'smallest_cms':float(s.min()),'largest_cms':float(s.max()),'mean_cms':float(s.mean()),'median_cms':float(np.median(s))}

def summarise(rows):
    keep=[r for r in rows if r['kind']=='maintenance']
    can=[r for r in keep if r['hold_cms'] is not None]
    fresh=[r for r in can if r['name'] not in M.TESTED]
    early=[r for r in fresh if when(r)<M.RULE_ENDS]
    late=[r for r in can if when(r)>=M.RULE_ENDS]
    out={'maintenance_burns':len(keep),'left_the_orbit':[r['name'] for r in keep if r['hold_cms'] is None],'first':keep[0]['time_utc'],'last':keep[-1]['time_utc'],
        'prediction_1_rule':rule(early),'prediction_2_distance':distance(early),'measurement_3_share':fuel(can),'share_without_tested_burns':fuel(fresh),
        'whole_record':yearly(keep),'published_sizes':compare_sizes(rows),'published_counts':compare_counts(keep)}
    if late: out['after_rule_period']={'burns':len(late),'distance':distance(late),'share':fuel(late),'true_anomaly_deg':[r['true_anomaly_deg'] for r in late]}
    first=[r for r in keep if when(r)<M.counts()[1]['t']]
    out['first_burns_total_ms']={'until':M.counts()[1]['date'],'burns':len(first),'total_ms':float(col(first,'size_cms').sum()/100) if first else 0.0,'published_ms':1.8}
    return out

PERIODS=(('to June 2025','2022-11-19','2025-07-01'),('July to December 2025','2025-07-01','2026-01-01'),('January to June 2026','2026-01-01','2026-07-01'))
FITS=1.5 # degrees. A burn this close to a plane fits it.

def aim_by_period(rows):
    """How far ahead were the operators aiming? For each period, the median miss for every look-ahead, and how many burns fit the 3rd or the 7th closest approach."""
    out=[]
    for name,a,b in PERIODS:
        q=[r for r in rows if seconds_utc(a)<=when(r)<seconds_utc(b) and r['miss_7_deg'] is not None and r['in_record']=='yes']
        if not q: continue
        near,far=(col(q,f'miss_{k}_deg')<FITS for k in(3,7))
        med=[float(np.nanmedian(col(q,f'miss_{k}_deg'))) for k in range(1,LOOK+1)]
        out.append({'period':name,'burns':len(q),'median_miss_by_look_ahead_deg':med,'best_look_ahead':int(np.argmin(med))+1,
            'fit_only_3':[r['name'] for r,x,z in zip(q,near,far) if x and not z],'fit_only_7':int((far&~near).sum()),'fit_both':int((near&far).sum()),'fit_neither':[r['name'] for r,x,z in zip(q,near,far) if not x and not z]})
    return out

def other_ways(rows,detail):
    """The same bill, added up with other choices. If the answer jumped around, it wouldn't be worth much."""
    can=[r for r in rows if r['kind']=='maintenance' and r['miss_7_deg'] is not None]
    real=[r for r in can if r['status']!='never flown']
    aim=lambda r: 3 if r['miss_3_deg']<FITS<5<r['miss_7_deg'] else PUBLISHED_AIM
    def bill(what,q,flown,look):
        cut=[split(detail.dv[r['name']][flown],detail.aims[r['name']],look(r)) for r in q]
        size=np.array([sum(c[k] for k in('hold','timing','neither')) for c in cut])
        hold=np.array([c['hold'] for c in cut])
        return {'counting':what,'burns':len(q),'total_ms':float(size.sum()/100),'hold_ms':float(hold.sum()/100),'share':S.share(hold,size),'range95':list(S.share_range(hold,size))}
    usual=lambda r: PUBLISHED_AIM
    steady=[r for r in real if min(r['miss_3_deg'],r['miss_7_deg'])<FITS]
    return [bill('every burn in the record',[r for r in can if r['in_record']=='yes'],0,usual),bill('flown burns, sizes as recorded',real,0,usual),bill('flown burns, best sizes',real,1,usual),bill('flown burns, best sizes, each judged at the look-ahead it fits',real,1,aim),
        *([bill('flown burns that fit the 3rd or the 7th closest approach',steady,1,aim)] if steady else [])]

def engine(rows):
    """How far the engine strayed from the plan, for burns that the next file measures sharply. The operators' averages are for all burns up to mid-2025."""
    q=[r for r in rows if r['kind']=='maintenance' and r['status']!='never flown' and r['flown_from']=='next file' and when(r)<M.RULE_ENDS]
    off=abs(col(q,'next_file_cms')-col(q,'size_cms'))
    return {'burns':len(q),'mean_size_change_cms':float(off.mean()),'mean_size_change_share':float(np.mean(off/col(q,'size_cms'))),'mean_turn_deg':float(col(q,'next_file_turn_deg').mean()),'operators_say':{'size_cms':4.57,'size_share':0.13,'pointing_deg':6.08}}

def flight_record(rows,laps):
    """What the mission really flew. This part was worked out after the record was opened."""
    every=[r for r in rows if r['kind']=='maintenance']
    real=[r for r in every if r['status']!='never flown']
    stay=[r for r in real if r['flown_hold_cms'] is not None]
    count=compare_counts(real)
    for c in count: c['exact']=c['found']==c['published']
    years=[]
    for k in range(4):
        a,b=M.SETTLED+k*365.25*DAY,M.SETTLED+(k+1)*365.25*DAY
        q=[r for r in stay if a<=when(r)<b]
        years.append({'mission_year':k+1,'burns':len(q),'flown_ms':float(col(q,'flown_cms').sum()/100)})
    grew=[p['grew'] for p in laps if p['grew']]
    return {'burns_in_the_record':sum(r['in_record']=='yes' for r in every),'left_out_of_the_record':[r['name'] for r in every if r['in_record']=='no'],'never_flown':[r['name'] for r in every if r['status']=='never flown'],'never_flown_in_transfer':[r['name'] for r in rows if r['kind']=='transfer' and r['status']=='never flown'],
        'cut_short':[r['name'] for r in every if r['status']=='cut short'],'second_look':[r['name'] for r in every if r['found_by']=='second look'],'left_the_orbit':[r['name'] for r in real if r['flown_hold_cms'] is None],
        'flown':len(real),'bill':fuel(stay,flown=True),'flown_cms':{'smallest':float(col(stay,'flown_cms').min()),'median':float(np.median(col(stay,'flown_cms'))),'mean':float(col(stay,'flown_cms').mean()),'largest':float(col(stay,'flown_cms').max())},
        'position_on_orbit_deg':{'median':float(np.median(col(stay,'true_anomaly_deg'))),'middle_90_percent':[float(q) for q in np.percentile(col(stay,'true_anomaly_deg'),[5,95])]},
        'published_counts':count,'published_sizes_extra':compare_sizes(rows,table='published_extra.csv'),'aim_by_period':aim_by_period(every),'by_mission_year':years,'engine':engine(rows),
        'after_a_cancelled_burn':{'pairs':len(grew),'median_grew':float(np.median(grew)) if grew else None,'median_expected':float(np.median([p['expected'] for p in laps if p['grew']])) if grew else None}}

def save(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    tidy=lambda q: {k:tidy(v) for k,v in q.items()} if isinstance(q,dict) else [tidy(v) for v in q] if isinstance(q,(list,tuple)) else float(f'{q:.6g}') if isinstance(q,float) else q
    path.write_text(json.dumps(tidy(data),indent=1)+'\n',newline='\n',encoding='utf-8')

NUMBER=re.compile(r'\d{4}-\d\d-\d\dT[\d:]+Z|-?\d+(?:\.\d+)?(?:e[-+]?\d+)?')
def changes(old,new):
    """The numbers and times that differ between two versions of a file, or None if anything else does."""
    if NUMBER.split(old)!=NUMBER.split(new): return None
    return [(a,b) for a,b in zip(NUMBER.findall(old),NUMBER.findall(new)) if a!=b]

def harmless(a,b):
    """Processors round differently, and that can move the last printed digit of a number, or the time of a file join by a few seconds."""
    if 'T' in a+b: return 'T' in a and 'T' in b and abs(when({'time_utc':a})-when({'time_utc':b}))<=5
    return abs(float(a)-float(b))<=max(0.002,0.001*abs(float(a)))

def same_file(a,b):
    found=changes(a.read_text(encoding='utf-8'),b.read_text(encoding='utf-8'))
    return found is not None and all(harmless(*q) for q in found)
