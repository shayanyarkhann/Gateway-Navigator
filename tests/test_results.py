"""The published files have to agree with each other, and the documents have to quote them correctly."""
import importlib.util,json
import numpy as np
import pytest
from gn import catalogue as C,mission as M,results as R
ROWS=C.read(M.DATA/'capstone_burns.csv')
LAPS=C.read(M.DATA/'cancelled_burns.csv')
FROZEN,RECORD,CHARTS=(json.loads((M.RESULTS/f'{n}.json').read_text(encoding='utf-8')) for n in('summary','flight_record','operators_charts'))

def test_the_results_follow_from_the_catalogue(tmp_path):
    R.save(tmp_path/'a.json',R.summarise([r for r in ROWS if r['found_by']=='rule']))
    R.save(tmp_path/'b.json',R.flight_record(ROWS,LAPS))
    assert (tmp_path/'a.json').read_text(encoding='utf-8')==(M.RESULTS/'summary.json').read_text(encoding='utf-8')
    assert (tmp_path/'b.json').read_text(encoding='utf-8')==(M.RESULTS/'flight_record.json').read_text(encoding='utf-8')

def test_every_row_makes_sense():
    names=[r['name'] for r in ROWS]
    assert all(names) and len(set(names))==len(names)
    t=[C.when(r) for r in ROWS]
    assert t==sorted(t)
    for r in ROWS:
        if r['in_record']=='yes': assert r['size_cms']==pytest.approx(np.linalg.norm([r[f'dv{q}_cms'] for q in 'xyz']),abs=0.002)
        assert r['flown_cms']==pytest.approx(np.linalg.norm([r[f'flown_dv{q}_cms'] for q in 'xyz']),abs=0.002)
        assert (r['flown_cms']==0)==(r['status']=='never flown')
        if r['hold_cms'] is not None: assert r['hold_cms']+r['timing_cms']+r['neither_cms']==pytest.approx(r['size_cms'],abs=0.003)

def test_the_burns_the_operators_call_truncated_are_the_ones_found_cut_short(): assert RECORD['cut_short']==['OMM-81','OMM-82']

def test_a_check_that_shares_no_code_agrees(monkeypatch):
    monkeypatch.chdir(M.ROOT)
    spec=importlib.util.spec_from_file_location('outside',M.ROOT/'examples'/'did_it_happen.py')
    x=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(x)
    record,where=x.states(),x.burns()
    lost=[n for n,q in where.items() if q[2]=='never flown']
    assert len(lost)==9 # eight around the Moon and one on the way there
    for name in lost+['OMM-5','OMM-76','OMM-203']:
        before,later,status=where[name]
        without,with_it=x.misses(record,before,later)
        right,wrong=(without,with_it) if status=='never flown' else (with_it,without)
        assert right<15 and wrong>20,name

def test_the_documents_quote_the_results():
    b,p=RECORD['bill'],FROZEN['prediction_1_rule']
    lost=len(RECORD['never_flown'])
    seen=sum(r['kind']=='maintenance' and r['status']!='never flown' and r['flown_from']=='next file' for r in ROWS)
    m,z,late=CHARTS['marks'],CHARTS['sizes'],CHARTS['hours_later_on_the_chart']['OMM-95']
    words='zero one two three four five six seven eight nine ten'.split()
    want={'README.md':[f"{b['hold_ms']:.1f}",f"{b['total_ms']:.1f} m/s",f"{100*b['share']:.0f}%",f"{p['median_miss_deg']:.1f}°",str(RECORD['flown']),words[lost],f"all {m['planned_burns_on_the_chart']} planned burns",f"the same {m['the_same']}",f"{100*z['median_off']:.1f}% in the median"],
        'docs/REPORT.md':[f"{b['hold_ms']:.2f}",f"{b['total_ms']:.2f} m/s",f"{100*b['share']:.0f}%",f"{100*b['range95'][0]:.0f}% to {100*b['range95'][1]:.0f}%",f"{100*FROZEN['measurement_3_share']['share']:.0f}%",f"{p['median_miss_deg']:.2f}°",words[lost],
            f"{RECORD['after_a_cancelled_burn']['median_grew']:.1f}",f"{100*b['schedule_first']['share']:.0f}%",f"the same {m['the_same']}",f"{late:.0f} hours later",f"{z['total_here_ms']:.2f} m/s here and {z['total_operators_ms']:.2f}",f"{z['total_as_recorded_ms']:.2f} m/s",
            f"{z['within_10_percent']} are within 10%",f"of {z['corrected_burns']} sizes that were corrected from the next file, {z['corrected_within_twice_the_blur']}",f"{100*CHARTS['bill_with_their_sizes']['share']:.1f}%"],
        'docs/METHOD.md':[f"{seen} of the {RECORD['flown']} flown burns"],'docs/EXPLAINED.md':[f"{seen} of the {RECORD['flown']} flown burns"]}
    for name,numbers in want.items():
        text=(M.ROOT/name).read_text(encoding='utf-8').lower()
        missing=[n for n in numbers if n.lower() not in text]
        assert not missing,f'{name} should mention {missing}'
