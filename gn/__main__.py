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
    from gn import catalogue as C,results as R
    from gn.horizons import Store,missing_hours
    from gn.clock import tdb
    from gn.figures import draw_all
    start=time.time()
    t,y=Store(M.RAW).states()
    gaps=missing_hours(t)
    print(f'{len(t)} hourly states, {tdb(t[0])} to {tdb(t[-1])}, gaps: {gaps or "none"}')
    rows,events,push=C.build(t,y)
    C.write(M.DATA/'capstone_burns.csv',rows)
    C.write(M.DATA/'capstone_events.csv',C.event_rows(events))
    rows=C.read(M.DATA/'capstone_burns.csv') # from here on, use exactly what's in the published file
    R.save(M.RESULTS/'summary.json',R.summarise(rows))
    draw_all(t,y,rows,events,push)
    print(f'done in {(time.time()-start)/60:.1f} minutes')
    check(a)

def check(a):
    import json
    s=json.loads((M.RESULTS/'summary.json').read_text())
    say=lambda ok: 'pass' if ok else 'FAIL'
    print('\nSizes against the operators:')
    for q in s['published_sizes']: print(f"  {q['name']:7s} "+(f"{q['size_cms']:9.2f} cm/s, planned {q['planned_cms']:9.2f}, rebuilt {q['rebuilt_cms']:9.2f}, {100*q['off_by']:+.2f}% from {q['closest_to']}" if q['found'] else 'not found')+f"  {say(q['passed'])}")
    print('Counts against the operators:')
    for q in s['published_counts']: print(f"  by {q['date']}: found {q['found']}, published {q['published']}  {say(q['passed'])}")
    p,d,f=s['prediction_1_rule'],s['prediction_2_distance'],s['measurement_3_share']
    print(f"Rule: median miss {p['median_miss_deg']:.2f} degrees over {p['burns']} burns  {say(p['passed'])}")
    print(f"Distance: best look-ahead is closest approach number {d['best_look_ahead']}  {say(d['passed'])}")
    print(f"Share: holding the orbit needed {100*f['share']:.0f}% of the {f['total_ms']:.2f} m/s ({100*f['range95'][0]:.0f}% to {100*f['range95'][1]:.0f}%)")

def main():
    p=argparse.ArgumentParser(prog='python -m gn',description=__doc__)
    sub=p.add_subparsers(dest='command',required=True)
    for f,text in((fetch,'download the raw trajectory from JPL'),(verify,'ask JPL again and check that the stored copy still matches'),(rebuild,'rebuild the catalogue, results and figures from the raw trajectory'),(check,'compare the results with what the operators published')):
        sub.add_parser(f.__name__,help=text).set_defaults(run=f)
    a=p.parse_args()
    a.run(a)

if __name__=='__main__': main()
