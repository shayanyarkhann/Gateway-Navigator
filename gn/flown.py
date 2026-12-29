"""Which burns in the record really happened, and what did the engine really do?
JPL's record is made of navigation files joined end to end, and the last part of each file is a forecast. So a burn in it may be no more than a plan.
The next file was made with later tracking, so it knows better. This layer was added after the record was opened. Section 11 of PROTOCOL.md says why."""
import numpy as np
from gn import mission as M
from gn.constants import CM_S,HOUR
from gn.events import Event,meet,natural_rate
from gn.paths import fly
from gn.targets import PUBLISHED_AIM,split,unit
SAME_PLACE=100.0 # metres. Files that meet nearly always disagree by more than this, so an unclear event with a smaller jump is taken as a burn.
GONE=0.2 # a burn never happened if the next file shows less than this share of it, nothing beyond the blur...
CLOSER=5.0 # ...and the path without the burn meets the next file at least this many times more closely
CUT=0.8 # a burn that surely stayed below this share of its plan was cut short
SHARP=0.1 # trust the next file's size only when its blur is below this share of the burn
LATE=600.0 # hours. If the next file starts later than this, too much has happened in between.
BACK,FAR=330,30000.0 # hours to look back from each join, and km from the Moon. Closer in, paths change too fast to compare.
APART=24.0 # hours. A listed burn that came out weaker than planned looks like a second burn close by, so stay a day away from listed ones.
CLEAR=10.0 # a speed change this many times larger than the leftover gap explains must be a burn
STRONG=5.0 # cm/s. Below this, the part of a burn that holds the orbit is too small to compare with the next lap.

def turned(a,b): return float(np.degrees(np.arccos(np.clip(unit(a)@unit(b),-1,1)))) # 0 to 180, because here it matters which way a push points

def second_look(events):
    """The frozen rule called three maintenance burns unclear, because their paths miss each other by 22 to 45 m instead of 2.
    File joins jump by kilometres, so these are burns that were long or came in parts."""
    for e in events:
        e.found_by='rule'
        if e.kind=='unclear' and e.t>M.SETTLED and e.miss<SAME_PLACE: e.kind,e.found_by='maintenance','second look'

def next_start(e,events):
    """Where the next navigation file starts, and the small events before it. None if another burn comes first, because then we can't tell the two apart."""
    small=[]
    for q in sorted((q for q in events if q.t>e.t),key=lambda q: q.t):
        if q.kind=='join' or q.kind=='unclear' and q.miss>=SAME_PLACE: return q,small
        if q.kind!='small': return None
        small.append(q)

def look_back(e,events,t,y,push,sky):
    """Fly back from the start of the next file to the burn, undoing any small events on the way, and compare with the path before the burn."""
    found=next_start(e,events)
    if not found: return None
    j,small=found
    if j.t-e.t>LATE*HOUR: return None
    k=float(np.median(push[max(0,e.before-24):j.after+24]))
    now,s=t[j.after],y[j.after]
    for p in reversed(small):
        s=fly(now,s,p.t,k,sky)
        s[3:]-=p.dv
        now=p.t
    s,a=fly(now,s,e.t,k,sky),fly(t[e.before],y[e.before],e.t,k,sky)
    dv,gap=s[3:]-a[3:],float(np.linalg.norm(s[:3]-a[:3]))
    return {'dv':dv,'size_cms':float(np.linalg.norm(dv)*CM_S),'turned_deg':turned(dv,e.dv),'gap_km':gap,
        # The two files put the spacecraft in slightly different places at the burn. A gap that size usually comes with this much error in speed.
        'blur_cms':float(natural_rate(np.linalg.norm(a[:3]))*gap*CM_S),'hours_to_next_file':float((j.t-e.t)/HOUR)}

def two_ways(e,events,t,y,push,sky):
    """Fly to the start of the next file twice, with the burn as recorded and without it. Returns how far each one misses, in km."""
    j,small=next_start(e,events)
    k=float(np.median(push[max(0,e.before-24):j.after+24]))
    now,s=t[e.before],y[e.before]
    for p in small:
        s=fly(now,s,p.t,k,sky)
        s[3:]+=p.dv
        now=p.t
    without=fly(now,s,t[j.after],k,sky)
    with_it=fly(t[j.before],y[j.before],t[j.after],k,sky)
    return tuple(float(np.linalg.norm(y[j.after,:3]-q[:3])) for q in(with_it,without))

def verdict(e,back,ways):
    """flown, cut short or never flown. Without a usable next file there's no reason to doubt the record."""
    if back is None: return 'flown'
    share,blur=back['dv']@unit(e.dv)/np.linalg.norm(e.dv),back['blur_cms']/e.size
    if share<GONE and share<=2*blur and CLOSER*ways[1]<ways[0]: return 'never flown'
    return 'cut short' if share+2*blur<CUT else 'flown'

def best_guess(e,back,status):
    """Our best estimate of what the engine did, and where it comes from."""
    if status=='never flown': return np.zeros(3),'next file'
    if back is not None and (status=='cut short' or back['blur_cms']<SHARP*e.size): return back['dv'],'next file'
    return e.dv,'record'

def left_out(events,t,y,push,sky):
    """Burns that happened but aren't in the record. If a file's forecast didn't know about a burn, the next file starts somewhere else.
    Fly each new file backward over the old path. If the two cross, with a clear change in speed and no listed burn nearby, that's where the engine fired."""
    late=[e for e in events if e.t>M.SETTLED]
    out=[]
    for j in (e for e in late if e.kind=='join'):
        stop=max((e.t for e in late if e.kind in('maintenance','unclear') and e.t<j.t),default=M.SETTLED)
        small=[e for e in late if e.kind=='small' and e.t<j.t]
        k=float(np.median(push[max(0,j.before-100):j.after+1]))
        now,s,best=t[j.after],y[j.after],None
        for n in range(j.before,max(1,j.before-BACK),-1):
            if t[n]<stop+APART*HOUR: break
            for q in reversed([q for q in small if t[n]<q.t<=now]):
                s=fly(now,s,q.t,k,sky)
                s[3:]-=q.dv
                now=q.t
            s=fly(now,s,t[n],k,sky)
            now,gap=t[n],np.linalg.norm(s[:3]-y[n,:3])
            if np.linalg.norm(y[n,:3])>FAR and (best is None or gap<best[0]): best=(gap,n,s)
        if best is None: continue
        gap,n,s=best
        change=np.linalg.norm(s[3:]-y[n,3:])
        if change*CM_S<M.SMALLEST or change<CLEAR*natural_rate(np.linalg.norm(y[n,:3]))*gap: continue
        a,b=max(0,n-2),min(len(t)-1,n+2)
        when,dv,jump=meet(t[a],y[a],t[b],fly(t[n],s,t[b],k,sky),k,sky)
        out.append(Event(a,b,when,dv,float(np.linalg.norm(jump)*1e3),jump,'maintenance','between files',fly(t[n],s,when,k,sky)))
    # Two joins can point at the same burn. Keep the closer crossing.
    return [e for e in out if not any(q is not e and abs(q.t-e.t)<24*HOUR and q.miss<e.miss for q in out)]

def add_columns(row,e,aims,events,t,y,push,sky):
    """Everything this layer knows about one burn."""
    back=look_back(e,events,t,y,push,sky) if e.state is None else None
    ways=two_ways(e,events,t,y,push,sky) if back else (None,None)
    status=verdict(e,back,ways)
    dv,source=best_guess(e,back,status) if e.state is None else (e.dv,'between files')
    row|={'found_by':e.found_by,'status':status,'flown_cms':float(np.linalg.norm(dv)*CM_S),'flown_from':source,'flown_dvx_cms':float(dv[0]*CM_S),'flown_dvy_cms':float(dv[1]*CM_S),'flown_dvz_cms':float(dv[2]*CM_S)}
    if back: row|={'next_file_cms':back['size_cms'],'next_file_turn_deg':back['turned_deg'],'next_file_blur_cms':back['blur_cms'],'next_file_after_h':back['hours_to_next_file'],'miss_with_burn_km':ways[0],'miss_without_burn_km':ways[1]}
    if aims is not None and aims.comes_round(PUBLISHED_AIM) and status!='never flown':
        cut=split(dv,aims)
        row|={'flown_hold_cms':cut['hold'],'flown_timing_cms':cut['timing'],'flown_neither_cms':cut['neither'],'flown_timing_alone_cms':cut['timing_alone']}
    return dv

def next_lap(rows,aims):
    """What a cancelled burn cost. The error it should have fixed keeps growing, so the burn one lap later has to be bigger.
    grew is how much the orbit-holding part really grew. expected is what the steering calculation says, for the same target at the same closest approach."""
    by={r['name']:r for r in rows}
    out=[]
    for r in rows:
        if r.get('status')!='never flown' or r['kind']!='maintenance': continue
        n=int(r['name'].split('-')[1])
        s=by.get(f'OMM-{n+1}')
        if s is None: continue
        a,b=aims[r['name']],aims[s['name']]
        first=abs(np.array([r[f'dv{q}_cms'] for q in 'xyz'])@unit(a.speed_push[PUBLISHED_AIM])) # one closest approach further, so that both aim at the same one
        out.append({'cancelled':r['name'],'planned_utc':r['time_utc'],'planned_cms':r['size_cms'],'miss_with_burn_km':r['miss_with_burn_km'],'miss_without_burn_km':r['miss_without_burn_km'],
            'next_file_cms':r['next_file_cms'],'next_file_blur_cms':r['next_file_blur_cms'],'one_lap_later':s['name'],'one_lap_later_cms':s['size_cms'],'hold_cms':float(first),'hold_one_lap_later_cms':s['hold_cms'],
            'grew':float(s['hold_cms']/first) if first>STRONG else None,'expected':float(np.linalg.norm(a.speed_push[PUBLISHED_AIM])/np.linalg.norm(b.speed_push[PUBLISHED_AIM-1]))})
    return out
