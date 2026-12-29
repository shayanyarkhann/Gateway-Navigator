"""Command line: python -m gn <command>"""
import argparse,time
from gn import mission as M

def fetch(a):
    from gn.horizons import fetch_mission
    print('Asking JPL Horizons for CAPSTONE, one block at a time...')
    s=fetch_mission(M.RAW,M.FIRST_DAY,M.LAST_DAY)
    print(f'{len(s.known)} replies saved in {M.RAW}')

def verify(a):
    """Ask JPL for everything again and make sure the stored copy still says the same."""
    from gn.horizons import Store,ask,body
    s=Store(M.RAW)
    names=[n for n in sorted(s.known) if n!='about']
    changed=[n for n in names if body(ask(s.known[n]['url']))!=body(s.load(n))]
    print(f'{len(names)} blocks checked, {len(changed)} changed'+(': '+', '.join(changed) if changed else ''))
    if changed: raise SystemExit(1)

def rebuild(a):
    from gn import catalogue as C,flown as W,results as R
    from gn.horizons import Store,missing_hours
    from gn.clock import tdb
    from gn.figures import draw_all
    start=time.time()
    t,y=Store(M.RAW).states()
    gaps=missing_hours(t)
    print(f'{len(t)} hourly states, {tdb(t[0])} to {tdb(t[-1])}, gaps: {gaps or "none"}')
    rows,events,push,detail=C.build(t,y)
    C.write(M.DATA/'capstone_burns.csv',rows,C.FIRST,C.LAST)
    C.write(M.DATA/'capstone_events.csv',C.event_rows(events))
    rows=C.read(M.DATA/'capstone_burns.csv') # from here on, use exactly what's in the published file
    C.write(M.DATA/'cancelled_burns.csv',W.next_lap(rows,detail.aims))
    R.save(M.RESULTS/'summary.json',R.summarise([r for r in rows if r['found_by']=='rule']))
    R.save(M.RESULTS/'flight_record.json',R.flight_record(rows,C.read(M.DATA/'cancelled_burns.csv')))
    R.save(M.RESULTS/'other_ways.json',R.other_ways(rows,detail))
    draw_all(t,y,rows,events,push)
    print(f'done in {(time.time()-start)/60:.1f} minutes')
    check(a)

def explore(a):
    """The protocol's open questions: size against purpose, changes of plan, small events, and what the next navigation file says about each burn."""
    from gn import catalogue as C
    from gn.constants import DAY
    from gn.events import find
    from gn.explore import explore as look
    from gn.horizons import Store
    from gn.results import save
    from gn.sky import Sky
    t,y=Store(M.RAW).states()
    sky=Sky(t[0],t[-1]+10*DAY)
    events,push=find(t,y,sky)
    C.name_events(events)
    rows=[r for r in C.read(M.DATA/'capstone_burns.csv') if r['found_by']=='rule'] # these questions were written for the frozen rules
    out=look(rows,events,t,y,push,sky)
    save(M.RESULTS/'exploratory.json',out)
    s,n=out['size_and_purpose'],out['next_file']
    print(f"Bigger burns and holding the orbit: rank correlation {s['rank_correlation']:+.2f}, chance by luck {s['chance_by_luck']:.3f}")
    print(f"Changes of plan after July 2025: {out['plan_changes']['groups'] or 'none found' if out['plan_changes'] else 'no later burns'}")
    for k in n['known_burns']: print(f"{k['name']}: record {k['recorded_cms']:.2f}, next file {k['next_file_cms']:.2f} (blur {k['blur_cms']:.2f}), operators' reconstruction {k['operators_cms']:.2f} cm/s")
    print('The next file can be used to revise burn sizes' if n['usable'] else 'The next file does not match the operators well enough to revise burn sizes')

def simulate(a):
    """Plant burns in made-up flights that start from real states, and count what the finder gets right. The protocol asks for this."""
    from gn.constants import DAY
    from gn.events import fit_sunlight
    from gn.fake import campaign
    from gn.horizons import Store
    from gn.results import save
    from gn.sky import Sky
    t,y=Store(M.RAW).states()
    sky=Sky(t[0],t[-1]+10*DAY)
    push=fit_sunlight(t,y,sky)
    here=t[:-1]>M.SETTLED
    out,_=campaign(t[:-1][here],y[:-1][here],push[here],sky)
    save(M.RESULTS/'simulation.json',out)
    b=out['five_cm_s_or_more']
    print(f"Found {b['found']} of {b['planted']} planted burns of 5 cm/s or more. The worst size was off by {100*b['worst_size_error']:.1f}%.")
    print(f"{out['false_burns_above_2_cm_s']} false burns above 2 cm/s in {out['quiet_days']} quiet days. {'pass' if out['passed'] else 'FAIL'}")

def alone(a):
    """Fly the smallest burn that only holds the orbit, for the largest burns in the catalogue, and compare its size with the quick estimate."""
    import numpy as np
    from gn import catalogue as C,targets as T
    from gn.constants import CM_S,DAY
    from gn.events import fit_sunlight
    from gn.horizons import Store
    from gn.paths import fly
    from gn.results import save
    from gn.sky import Sky
    t,y=Store(M.RAW).states()
    sky=Sky(t[0],t[-1]+75*DAY)
    push=fit_sunlight(t,y,sky)
    rows=sorted((r for r in C.read(M.DATA/'capstone_burns.csv') if r['kind']=='maintenance' and r['hold_cms'] is not None),key=lambda r:-r['size_cms'])[:a.burns]
    when=[C.when(r) for r in rows]
    dv=np.array([[r[f'dv{q}_cms'] for q in 'xyz'] for r in rows])/CM_S
    i=[int(np.searchsorted(t,q)) for q in when]
    k=[float(np.median(push[max(0,q-24):q+24])) for q in i]
    after=[fly(t[q],y[q],w,p,sky) for q,w,p in zip(i,when,k)]
    print(f'Flying the speed-only burn for the {len(rows)} largest burns. This takes a while...')
    flown=np.linalg.norm(T.alone(when,after,dv,k,sky),axis=1)*CM_S
    for r,f in zip(rows,flown): print(f"  {r['name']:8s} {r['size_cms']:7.2f} cm/s in all. Holding the orbit alone: {f:7.2f} flown, {r['hold_cms']:7.2f} estimated")
    off=[r['hold_cms']/f-1 for r,f in zip(rows,flown)]
    save(M.RESULTS/'split_check.json',{'limit':0.05,'worst':float(max(map(abs,off))),'passed':bool(max(map(abs,off))<=0.05),'burns':[{'name':r['name'],'size_cms':r['size_cms'],'hold_estimated_cms':r['hold_cms'],'hold_flown_cms':float(f)} for r,f in zip(rows,flown)]})

def check(a):
    import json
    s,w=(json.loads((M.RESULTS/f'{n}.json').read_text(encoding='utf-8')) for n in('summary','flight_record'))
    say=lambda ok: 'pass' if ok else 'FAIL'
    print('\nTHE PROTOCOL, AS FROZEN BEFORE THE RECORD WAS OPENED\nSizes against the operators:')
    for q in s['published_sizes']: print(f"  {q['name']:7s} "+(f"{q['size_cms']:9.2f} cm/s, planned {q['planned_cms']:9.2f}, rebuilt {q['rebuilt_cms']:9.2f}, {100*q['off_by']:+.2f}% from {q['closest_to']}" if q['found'] else 'not found')+f"  {say(q['passed'])}")
    print('Counts against the operators:')
    for q in s['published_counts']: print(f"  by {q['date']}: found {q['found']}, published {q['published']}  {say(q['passed'])}")
    p,d,f=s['prediction_1_rule'],s['prediction_2_distance'],s['measurement_3_share']
    print(f"Rule: median miss {p['median_miss_deg']:.2f} degrees over {p['burns']} burns  {say(p['passed'])}")
    print(f"Distance: best look-ahead is closest approach number {d['best_look_ahead']}  {say(d['passed'])}")
    print(f"Share: holding the orbit alone needed {f['hold_ms']:.2f} of the {f['total_ms']:.2f} m/s, or {100*f['share']:.0f}% ({100*f['range95'][0]:.0f}% to {100*f['range95'][1]:.0f}%)")
    o=f['schedule_first']
    print(f"The other way round: arriving on time alone needed {o['timing_alone_ms']:.2f} m/s, which leaves {100*o['share']:.0f}% for the orbit")
    f,g=w['bill'],w['after_a_cancelled_burn']
    print(f"\nWHAT REALLY FLEW, WORKED OUT AFTERWARDS\n{w['burns_in_the_record']} maintenance burns in the record. {w['flown']} flown, counting those it leaves out: {', '.join(w['left_out_of_the_record']) or 'none'}. Never flown: {', '.join(w['never_flown'])}. Cut short: {', '.join(w['cut_short'])}")
    print('Counts against the operators: '+', '.join(f"{q['found']}/{q['published']}" for q in w['published_counts']))
    print('Extra sizes: '+', '.join(f"{q['name']} {100*q['off_by']:+.2f}%" for q in w['published_sizes_extra']))
    print(f"Bill for {f['burns']} burns: holding the orbit alone {f['hold_ms']:.2f} of {f['total_ms']:.2f} m/s, or {100*f['share']:.0f}% ({100*f['range95'][0]:.0f}% to {100*f['range95'][1]:.0f}%)")
    for q in w['aim_by_period']: print(f"Aim, {q['period']}: best look-ahead {q['best_look_ahead']}, {q['burns']} burns, {len(q['fit_only_3'])} fit only the 3rd, {q['fit_only_7']} only the 7th, {q['fit_both']} both, {len(q['fit_neither'])} neither")
    print(f"After a cancelled burn, holding the orbit cost {g['median_grew']:.2f} times more one lap later. Expected: {g['median_expected']:.2f} ({g['pairs']} cases)")

def main():
    p=argparse.ArgumentParser(prog='python -m gn',description=__doc__)
    sub=p.add_subparsers(dest='command',required=True)
    for f,text in((fetch,'download the raw trajectory from JPL'),(verify,'ask JPL again and check that the stored copy still matches'),(rebuild,'rebuild the catalogue, results and figures from the raw trajectory'),(check,'compare the results with what the operators published'),
        (explore,"answer the protocol's open questions"),
        (simulate,'plant burns in made-up flights and count how many are found'),
        (alone,'fly the orbit-only burns properly, as a check on the split (slow)')):
        q=sub.add_parser(f.__name__,help=text)
        q.set_defaults(run=f)
        if f is alone: q.add_argument('--burns',type=int,default=5,help='how many of the largest burns to fly')
    a=p.parse_args()
    a.run(a)

if __name__=='__main__': main()
