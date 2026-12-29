"""Our list against the charts in the operators' own paper.
We only looked at those charts after the list was public, and changed nothing in it to fit them. That makes this the fairest test the list has had."""
import re
from math import fsum # adds decimals exactly. The built-in sum rounds differently before Python 3.12
import numpy as np
from gn import mission as M,stats as S,targets as T
from gn.catalogue import when
from gn.constants import HOUR
READING=0.08 # cm/s, half a pixel on the chart of planned sizes
SAME=0.01 # sizes this close are the same number
FAR=0.5 # degrees, about an hour

def number(name): return int(re.match(r'OMM-(\d+)',name)[1])

def charts():
    """What the charts say, by burn. They don't show the size of the burn as it came out, but that follows from the plan and the error."""
    out={}
    for r in M.table('published_charts.csv'):
        q={k:float(v) if v else None for k,v in r.items() if k not in('name','marked')}
        q['marked']=r['marked']
        q['outcome_cms']=q['planned_cms']*(1+q['error_pct']/100) if q['planned_cms'] else None
        out[r['name']]=q
    return out

def marks(theirs,ours):
    """Which burns were executed. The chart has a mark for nearly every planned burn, so it can catch a burn we missed as well as one we made up."""
    last=max(number(n) for n,q in theirs.items() if q['angle_deg'] is not None) # the chart stops here
    done={n for n,q in theirs.items() if q['marked']=='executed' and number(n)<=last}
    flown={n for n,r in ours.items() if r['status']!='never flown' and number(n)<=last}
    lost=[n for n,r in ours.items() if r['status']=='never flown']
    return {'chart_ends_at':f'OMM-{last}','planned_burns_on_the_chart':sum(q['angle_deg'] is not None for q in theirs.values()),
        'executed':len(done),'flown_in_this_list':len(flown),'the_same':len(done&flown),'only_on_the_chart':sorted(done-flown,key=number),'only_in_this_list':sorted(flown-done,key=number),
        'never_flown_and_marked_cancelled':[n for n in lost if n in theirs and theirs[n]['marked']=='cancelled'],'never_flown_and_not_on_the_chart':[n for n in lost if n not in theirs]}

def places(theirs,ours):
    """Where on the orbit each burn was. The angle grows by about half a degree an hour there, so this is really a test of the times."""
    both=[n for n in ours if n in theirs and theirs[n]['angle_deg'] is not None]
    off=np.array([theirs[n]['angle_deg']-ours[n]['rotating_anomaly_deg'] for n in both])
    far=abs(off)>FAR
    return {'burns':len(both),'median_off_deg':float(np.median(abs(off))),'worst_but_the_far_ones_deg':float(abs(off[~far]).max()),
        'far_off':[{'name':n,'chart_deg':theirs[n]['angle_deg'],'here_deg':ours[n]['rotating_anomaly_deg']} for n,f in zip(both,far) if f]}

def holds(record,plan,outcome):
    """What JPL's record has for a burn: the plan, or what the operators later worked out from tracking?"""
    if record is None: return 'nothing'
    near=lambda a: abs(record-a)<=max(READING,SAME*a)
    if near(plan) and abs(record-plan)<=abs(record-outcome): return 'the plan'
    return 'the outcome' if near(outcome) else 'neither'

def sizes(theirs,ours):
    """One entry for each burn that the charts give a size for."""
    out=[]
    for n,q in theirs.items():
        if not q['planned_cms']: continue
        r,real=ours[n],q['outcome_cms']
        entry={'name':n,'planned_cms':q['planned_cms'],'outcome_cms':real,'record_cms':r['size_cms'],'record_holds':holds(r['size_cms'],q['planned_cms'],real),
            'here_cms':r['flown_cms'],'here_from':r['flown_from'],'off':r['flown_cms']/real-1}
        if r['flown_from']=='next file': # these come with an uncertainty, so see whether it's any good
            theirs_too=q['uncertainty_pct']/300*q['planned_cms']
            entry['within_twice_the_blur']=bool(abs(r['flown_cms']-real)<=2*np.hypot(r['next_file_blur_cms'],theirs_too))
        out.append(entry)
    return out

def size_summary(burns,ours):
    off=np.array([b['off'] for b in burns])
    worst=max(burns,key=lambda b: abs(b['off']))
    sharp=[b['within_twice_the_blur'] for b in burns if 'within_twice_the_blur' in b]
    last=max(number(b['name']) for b in burns)
    raw=[b['record_cms'] or 0 for b in burns]+[r['size_cms'] for n,r in ours.items() if r['status']=='never flown' and number(n)<=last]
    return {'burns':len(burns),'median_off':float(np.median(abs(off))),'within_5_percent':int((abs(off)<=0.05).sum()),'within_10_percent':int((abs(off)<=0.1).sum()),'worst':{'name':worst['name'],'off':worst['off']},
        'total_here_ms':fsum(b['here_cms'] for b in burns)/100,'total_operators_ms':fsum(b['outcome_cms'] for b in burns)/100,'total_as_recorded_ms':fsum(raw)/100,
        'record_holds':{k:sum(b['record_holds']==k for b in burns) for k in('the plan','the outcome','neither','nothing')},'corrected_burns':len(sharp),'corrected_within_twice_the_blur':sum(sharp)}

def turns(burns,theirs,ours):
    """How far the engine pointed from the plan. We can only tell where the record holds the plan and the next file the outcome."""
    q=[{'name':b['name'],'chart_deg':theirs[b['name']]['turn_deg'],'here_deg':ours[b['name']]['next_file_turn_deg']} for b in burns if b['record_holds']=='the plan' and b['here_from']=='next file']
    apart=[abs(b['chart_deg']-b['here_deg']) for b in q]
    return {'burns':len(q),'median_apart_deg':float(np.median(apart)),'more_than_10_deg_apart':[b for b,a in zip(q,apart) if a>10]}

def bill(burns,ours):
    """Holding the orbit against keeping the schedule, with the operators' size for every burn that has one. How each burn splits stays ours."""
    real={b['name']:b['outcome_cms'] for b in burns}
    stay=[r for r in ours.values() if r['status']!='never flown' and r['flown_hold_cms'] is not None]
    size=np.array([real.get(r['name'],r['flown_cms']) for r in stay])
    hold=size*np.array([r['flown_hold_cms']/r['flown_cms'] for r in stay])
    return {'burns':len(stay),'hold_ms':float(hold.sum()/100),'total_ms':float(size.sum()/100),'share':S.share(hold,size)}

def compare(rows):
    theirs,ours=charts(),{r['name']:r for r in rows if r['kind']=='maintenance'}
    burns=sizes(theirs,ours)
    return {'marks':marks(theirs,ours),'place_on_orbit':places(theirs,ours),'sizes':size_summary(burns,ours),'turns':turns(burns,theirs,ours),'bill_with_their_sizes':bill(burns,ours),'burns':burns}

def hours_later(rows,t,y,sky):
    """How long after the time in our list the path reaches the place on the chart, in hours. Only uses hours without a burn in them."""
    theirs,out=charts(),{}
    for r in rows:
        want=theirs[r['name']]['angle_deg'] if r['name'] in theirs else None
        if want is None: continue
        i=int(np.searchsorted(t,when(r)))-1 # the last hour before the burn
        k=np.arange(i-2,i+1 if r['in_record']=='yes' else i+60)
        seen=np.array([T.rotating_anomaly(t[q],y[q],sky) for q in k])
        j=int(np.clip(np.searchsorted(seen,want),1,len(k)-1)) # past the last hour, carry on at the same rate
        rate=(seen[j]-seen[j-1])/HOUR
        out[r['name']]=float((t[k[j-1]]-when(r))/HOUR+(want-seen[j-1])/rate/HOUR)
    return out
