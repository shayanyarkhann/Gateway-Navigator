"""Questions the protocol asks without predicting an answer. This was written before the record was opened, so the data couldn't shape how they're asked."""
import numpy as np
from gn import mission as M
from gn.catalogue import when
from gn.constants import CM_S,DAY,HOUR
from gn.events import natural_rate
from gn.paths import fly
from gn.results import col
MOVED=8.0 # degrees. A group of burns this far from the usual place on the orbit counts as a change of plan.
GROUP=5 # burns in a row needed before we call it a change
FITS=5.0 # degrees. A look-ahead explains a group if the median miss is below this.
PUBLISHED_ERROR={'size_cms':4.57,'size_share':0.13,'pointing_deg':6.08} # the operators' own averages, SmallSat 2025

def ranks(a): return np.argsort(np.argsort(a)).astype(float)

def size_and_purpose(rows,rounds=10000,seed=2027):
    """Are bigger burns more about holding the orbit? Rank correlation, plus how often shuffled data would look at least as strong."""
    size,part=col(rows,'size_cms'),col(rows,'hold_cms')/col(rows,'size_cms')
    link=lambda a,b: float(np.corrcoef(ranks(a),ranks(b))[0,1])
    real=link(size,part)
    rng=np.random.default_rng(seed)
    by_luck=np.mean([abs(link(size,rng.permutation(part)))>=abs(real) for _ in range(rounds)])
    big=size>=np.median(size)
    return {'burns':len(rows),'rank_correlation':real,'chance_by_luck':float(by_luck),'median_hold_share_bigger_half':float(np.median(part[big])),'median_hold_share_smaller_half':float(np.median(part[~big]))}

def plan_changes(rows):
    """Groups of burns after July 2025 that don't look like the ones before. The limits come from section 8 of the protocol."""
    early,late=[r for r in rows if when(r)<M.RULE_ENDS],[r for r in rows if when(r)>=M.RULE_ENDS]
    usual=float(np.median(col(early,'true_anomaly_deg')))
    found=[]
    for i in range(len(late)):
        for j in range(i+GROUP,len(late)+1):
            g=late[i:j]
            place=float(np.median(col(g,'true_anomaly_deg')))
            miss={k:float(np.nanmedian(col(g,f'miss_{k}_deg'))) for k in(2,3,4,7)}
            closer=[k for k in(2,3,4) if miss[k]<FITS<miss[7]]
            if abs(place-usual)>MOVED or closer: found.append({'first':g[0]['name'],'last':g[-1]['name'],'burns':len(g),'median_position_deg':place,'closer_target':closer,'median_miss_7_deg':miss[7]})
    # Many overlapping groups can qualify, so keep only the longest ones.
    names=[r['name'] for r in late]
    span=lambda g: (names.index(g['first']),names.index(g['last']))
    top=[g for g in found if not any(h is not g and span(h)[0]<=span(g)[0] and span(h)[1]>=span(g)[1] and h['burns']>g['burns'] for h in found)]
    return {'usual_position_deg':usual,'later_burns':len(late),'groups':top}

def next_file(e,events,t,y,push,sky):
    """What the next navigation file says a burn did. If the record only holds the plan, the file after it was made with tracking from after the burn, so it knows better.
    Fly back from the start of that file to the burn, undoing any small events on the way, and compare with the path before the burn."""
    small=[]
    for q in sorted((q for q in events if q.t>e.t),key=lambda q: q.t):
        if q.kind=='join': break
        if q.kind!='small': return None # another burn, or something unclear, comes first
        small.append(q)
    else: return None
    k=float(np.median(push[max(0,e.before-24):q.after+24]))
    now,s=t[q.after],y[q.after]
    for p in reversed(small):
        s=fly(now,s,p.t,k,sky)
        s[3:]-=p.dv
        now=p.t
    s,a=fly(now,s,e.t,k,sky),fly(t[e.before],y[e.before],e.t,k,sky)
    dv,gap=s[3:]-a[3:],float(np.linalg.norm(s[:3]-a[:3]))
    return {'size_cms':float(np.linalg.norm(dv)*CM_S),'turned_deg':float(np.degrees(np.arccos(np.clip(dv@e.dv/np.linalg.norm(dv)/np.linalg.norm(e.dv),-1,1)))),'gap_km':gap,
        # The two files put the spacecraft in slightly different places at the burn. A gap that size usually comes with this much error in speed.
        'blur_cms':float(natural_rate(np.linalg.norm(a[:3]))*gap*CM_S),'hours_to_next_file':float((q.t-e.t)/HOUR)}

def later_view(events,t,y,push,sky):
    """next_file for every maintenance burn, and a comparison with what the operators say about their engine."""
    out=[]
    for e in events:
        if e.kind!='maintenance': continue
        v=next_file(e,events,t,y,push,sky)
        if v: out.append({'name':f'OMM-{M.orbit_number(e.t)}','recorded_cms':e.size}|v)
    pub={p['name']:p['rebuilt'] for p in M.published()}
    known=[{'name':v['name'],'recorded_cms':v['recorded_cms'],'next_file_cms':v['size_cms'],'blur_cms':v['blur_cms'],'operators_cms':pub[v['name']],
        'passed':bool(abs(v['size_cms']-pub[v['name']])<=max(0.05*pub[v['name']],v['blur_cms']))} for v in out if v['name'] in('OMM-10','OMM-13','OMM-22')]
    off=np.array([abs(v['size_cms']-v['recorded_cms']) for v in out])
    typical={'burns':len(out),'mean_size_change_cms':float(off.mean()),'mean_size_change_share':float(np.mean(off/[v['recorded_cms'] for v in out])),'mean_turn_deg':float(np.mean([v['turned_deg'] for v in out])),
        'median_blur_cms':float(np.median([v['blur_cms'] for v in out])),'operators_say':PUBLISHED_ERROR} if out else None
    return {'known_burns':known,'usable':len(known)==3 and all(k['passed'] for k in known),'typical':typical,'burns':out}

def counts(events,rows):
    """How many of everything, and how the small events sit around the orbit."""
    kinds=sorted({e.kind for e in events})
    small=[e for e in events if e.kind=='small' and e.t>M.SETTLED]
    joins=[e for e in events if e.kind=='join']
    years=(max(e.t for e in events)-M.SETTLED)/(365.25*DAY)
    close=[r for r in rows if r['kind']=='maintenance' and any(q is not None and abs(q)<2 for q in(r['join_before_h'],r['join_after_h']))]
    return {'events':{k:sum(e.kind==k for e in events) for k in kinds},'small_after_insertion':len(small),'small_total_cms':float(sum(e.size for e in small)),'small_median_cms':float(np.median([e.size for e in small])) if small else None,
        'small_per_year':len(small)/years,'join_median_jump_m':float(np.median([e.miss for e in joins])) if joins else None,'burns_within_two_hours_of_a_join':[r['name'] for r in close]}

def explore(rows,events,t,y,push,sky):
    can=[r for r in rows if r['kind']=='maintenance' and r['hold_cms'] is not None]
    late=[r for r in can if when(r)>=M.RULE_ENDS]
    return {'size_and_purpose':size_and_purpose(can),'plan_changes':plan_changes(can) if late and len(late)<len(can) else None,'counts':counts(events,rows),'next_file':later_view(events,t,y,push,sky)}
