"""The operators' charts against our list. The numbers in the documents about this come from here."""
import json
import pytest
from gn import catalogue as C,charts as H,mission as M,results as R
ROWS=C.read(M.DATA/'capstone_burns.csv')
SAVED=json.loads((M.RESULTS/'operators_charts.json').read_text(encoding='utf-8'))

def test_the_charts_were_read_correctly():
    """The operators printed four of these burns in another paper, so we know what the marks should say."""
    known=[q for q in M.published() if q['name'] in H.charts()]
    assert len(known)==4
    for q in known:
        c=H.charts()[q['name']]
        assert c['planned_cms']==pytest.approx(q['planned'],abs=0.05),q['name']
        assert c['outcome_cms']==pytest.approx(q['rebuilt'],abs=0.05),q['name']

def test_the_operators_mark_the_same_burns_as_executed():
    m=H.compare(ROWS)['marks']
    assert m['executed']==m['flown_in_this_list']==m['the_same']==41
    assert m['never_flown_and_marked_cancelled']==['OMM-19','OMM-25','OMM-69','OMM-70','OMM-80','OMM-85']

def test_burns_are_where_the_chart_puts_them():
    p=H.compare(ROWS)['place_on_orbit']
    assert p['median_off_deg']<0.05 and p['worst_but_the_far_ones_deg']<0.25
    assert [q['name'] for q in p['far_off']]==['OMM-95'] # known to be wrong, and said so in the report

def test_a_missing_or_made_up_burn_would_show():
    fewer=[r for r in ROWS if r['name']!='OMM-60']
    more=[r|{'status':'flown'} if r['name']=='OMM-80' else r for r in ROWS]
    theirs=H.charts()
    assert H.marks(theirs,{r['name']:r for r in fewer if r['kind']=='maintenance'})['only_on_the_chart']==['OMM-60']
    assert H.marks(theirs,{r['name']:r for r in more if r['kind']=='maintenance'})['only_in_this_list']==['OMM-80']

def test_what_the_record_holds():
    assert H.holds(None,10,12)=='nothing'
    assert H.holds(10.05,10,12)=='the plan'
    assert H.holds(11.9,10,12)=='the outcome'
    assert H.holds(11,10,12)=='neither'

def test_the_saved_comparison_follows_from_the_tables(tmp_path):
    later='hours_later_on_the_chart' # this one needs the whole trajectory, so take it from the file
    R.save(tmp_path/'a.json',H.compare(ROWS)|{later:SAVED[later]})
    assert R.same_file(tmp_path/'a.json',M.RESULTS/'operators_charts.json')

def test_rounding_passes_and_real_changes_dont():
    old='OMM-5,2022-12-21T10:06:58Z,63.367,flown\n'
    assert R.changes(old,old)==[]
    assert all(R.harmless(*q) for q in R.changes(old,'OMM-5,2022-12-21T10:07:01Z,63.368,flown\n'))
    assert R.changes(old,old.replace('flown','never flown')) is None
    assert R.changes(old,old+old) is None
    for new in('OMM-5,2022-12-21T10:06:58Z,63.467,flown\n','OMM-6,2022-12-21T10:06:58Z,63.367,flown\n','OMM-5,2022-12-21T10:16:58Z,63.367,flown\n'):
        assert not all(R.harmless(*q) for q in R.changes(old,new)),new
