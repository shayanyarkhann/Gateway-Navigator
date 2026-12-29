"""Every picture in the repository, drawn from the catalogue."""
import json
from datetime import datetime,timedelta
import matplotlib
matplotlib.use('Agg')
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
from gn import mission as M
from gn.catalogue import when
from gn.charts import charts,number
from gn.clock import START
from gn.constants import DAY,MOON_RADIUS
from gn.sky import Sky
from gn.targets import LOOK
HOLD,TIMING,THIRD,NEITHER='#257de0','#f47230','#00b894','#9c9c9c'
INK,QUIET,GRID='#191919','#666666','#e6e6e6'
plt.rcParams|={'font.size':10,'axes.edgecolor':GRID,'axes.labelcolor':QUIET,'xtick.color':QUIET,'ytick.color':QUIET,'axes.spines.top':False,'axes.spines.right':False,
    'axes.grid':True,'grid.color':GRID,'grid.linewidth':0.8,'axes.axisbelow':True,'figure.dpi':160,'savefig.facecolor':'white','font.family':'DejaVu Sans','text.color':INK}

def date(t): return START+timedelta(seconds=float(t))

def day(b):
    d=datetime.strptime(b['time_utc'][:10],'%Y-%m-%d')
    return f'{d.day} {d:%b %Y}'

def frame(title,note,size=(9,4.6)):
    f,ax=plt.subplots(figsize=size)
    f.subplots_adjust(top=0.82,left=0.09,right=0.97,bottom=0.12)
    f.text(0.02,0.955,title,fontsize=13.5,fontweight='bold',va='top')
    f.text(0.02,0.885,note,fontsize=9.5,color=QUIET,va='top')
    return f,ax

def keep(f,name):
    M.FIGURES.mkdir(parents=True,exist_ok=True)
    # No software name or date in the file, so the same data gives the same picture byte for byte.
    f.savefig(M.FIGURES/f'{name}.png',metadata={'Software':None})
    plt.close(f)

def calendar(ax):
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=(1,7)))
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
    ax.xaxis.set_minor_locator(mdates.MonthLocator(bymonth=(4,10)))

def fuel_split(burns,w):
    b3=w['bill']
    f,ax=frame(f"Holding the orbit alone would have taken {b3['hold_ms']:.1f} of CAPSTONE's {b3['total_ms']:.1f} m/s",
        f"Each bar is one of {b3['burns']} burns that kept the orbit. Outlines are {len(w['never_flown'])} planned burns that never happened.",(9.6,4.8))
    stay=[b for b in burns if b['flown_hold_cms'] is not None]
    base=np.zeros(len(stay))
    for key,colour,name in(('flown_hold_cms',HOLD,'holding the orbit'),('flown_timing_cms',TIMING,'added to arrive on time'),('flown_neither_cms',NEITHER,'neither')):
        h=np.array([b[key] for b in stay])
        ax.bar([date(when(b)) for b in stay],h,width=5.5,bottom=base,color=colour,label=name)
        base+=h
    lost=[b for b in burns if b['status']=='never flown']
    ax.bar([date(when(b)) for b in lost],[b['size_cms'] for b in lost],width=5.5,fill=False,edgecolor='#8a8a8a',linewidth=0.9,linestyle=(0,(2,1.5)),label='never happened')
    ax.set_ylabel('size, cm/s')
    ax.set_ylim(0,1.18*max(base))
    ax.grid(axis='x',visible=False)
    calendar(ax)
    ax.legend(frameon=False,ncol=4,loc='upper right',fontsize=9,borderaxespad=0,columnspacing=1.4)
    keep(f,'fuel_split')

def look_ahead(s,w):
    """Which closest approach were the burns aimed at? One line for the years before July 2025, one for the half year after."""
    first,second=s['prediction_2_distance'],next((q for q in w['aim_by_period'] if q['period'].startswith('July')),None)
    f,ax=frame('The burns reveal how far ahead the operators were aiming','Median angle between the burns and the plane that each look-ahead predicts. Lower fits better.',(9,4.8))
    k=np.arange(1,LOOK+1)
    ax.axhline(30,color=QUIET,linewidth=1,linestyle=(0,(4,4)))
    ax.text(LOOK+0.35,31,'random directions: 30°',ha='right',va='bottom',fontsize=9,color=QUIET)
    for d,colour,name in((first,HOLD,'to June 2025'),(second,TIMING,'July to December 2025')):
        if d is None: continue
        m=d['median_miss_by_look_ahead_deg']
        best=int(np.argmin(m))
        ax.plot(k,m,color=colour,linewidth=2,label=f"{name}, {d['burns']} burns",zorder=2)
        ax.scatter(k,m,s=[120 if q==best else 38 for q in range(LOOK)],color=colour,zorder=3,edgecolor='white',linewidth=1.5)
        ax.annotate(f'{m[best]:.1f}° at number {best+1},\n{best+0.5} orbits ahead',(best+1,m[best]),xytext=(0,-18),textcoords='offset points',ha='center',va='top',fontsize=9)
    ax.set(xlim=(0.6,LOOK+0.4),ylim=(-15,70),xticks=k,yticks=[0,20,40,60],xlabel='closest approach the burn is assumed to aim at, counted from the burn',ylabel='degrees')
    ax.set_yticklabels([f'{q}°' for q in(0,20,40,60)])
    ax.legend(frameon=False,loc='upper right',fontsize=9)
    f.subplots_adjust(bottom=0.14)
    keep(f,'look_ahead')

def counts(burns,w):
    c=w['published_counts']
    f,ax=frame(f"Without the burns that never happened, {sum(q['exact'] for q in c)} of {len(c)} counts match exactly",'Lines: maintenance burns in this catalogue. Rings: how many the operators said they had done, on the day they said it.')
    until=datetime(2024,7,15)
    for q,colour,width,name in(([b for b in burns if b['in_record']=='yes'],'#bdbdbd',1.6,'every burn in the record'),([b for b in burns if b['status']!='never flown'],HOLD,2.2,'burns that were flown')):
        x=[date(when(b)) for b in q if date(when(b))<until]
        ax.step([date(M.SETTLED),*x,until],[*range(len(x)+1),len(x)],where='post',color=colour,linewidth=width,label=name)
    ax.scatter([datetime.strptime(q['date'],'%Y-%m-%d') for q in c],[q['published'] for q in c],s=85,facecolor='white',edgecolor=TIMING,linewidth=2,zorder=3,label="operators' count")
    for q in c: ax.annotate(str(q['published']),(datetime.strptime(q['date'],'%Y-%m-%d'),q['published']),xytext=(10,-11),textcoords='offset points',ha='left',fontsize=9.5)
    ax.set_ylabel('maintenance burns so far')
    ax.set(ylim=(0,None),xlim=(date(M.SETTLED),until))
    calendar(ax)
    ax.legend(frameon=False,loc='upper left',fontsize=9)
    keep(f,'burn_counts')

def never_flown(burns,w):
    """Both versions of the path, with and without each burn, against the place where the next navigation file really starts."""
    lost,short=([b for b in burns if b['status']==q] for q in('never flown','cut short'))
    fine=[b for b in burns if b['status']=='flown' and b.get('miss_with_burn_km') is not None and b['next_file_after_h']<100]
    f,ax=frame(f"{('Zero One Two Three Four Five Six Seven Eight Nine Ten'.split()+['Many'])[min(len(lost),11)]} burns in the public record never happened",'How far each version of the path ends up from the place where the next navigation file starts. The closer one is right.',(9,5.4))
    rows=[(b['name'],day(b),b['miss_without_burn_km'],b['miss_with_burn_km']) for b in lost]
    rows+=[(b['name'],'cut short',b['miss_without_burn_km'],b['miss_with_burn_km']) for b in short]
    rows.append((f'{len(fine)} flown burns','median',float(np.median([b['miss_without_burn_km'] for b in fine])),float(np.median([b['miss_with_burn_km'] for b in fine]))))
    y=np.array([len(rows)-i-(0.6 if i>=len(lost) else 0)-(0.6 if i>=len(lost)+len(short) else 0) for i in range(len(rows))])
    without,with_it=(np.array([r[k] for r in rows]) for k in(2,3))
    ax.hlines(y,np.minimum(without,with_it),np.maximum(without,with_it),color='#d0d0d0',linewidth=2,zorder=1)
    ax.scatter(without,y,s=75,color=HOLD,zorder=3,edgecolor='white',linewidth=1.5,label='path without the burn')
    ax.scatter(with_it,y,s=70,color=TIMING,marker='D',zorder=3,edgecolor='white',linewidth=1.5,label='path with the burn, as recorded')
    ax.set_xscale('log')
    ax.set_xticks([1,10,100],['1 km','10 km','100 km'])
    ax.set_yticks(y,[f'{a}   {b}' for a,b,_,_ in rows])
    ax.tick_params(axis='y',length=0,labelcolor=INK)
    ax.grid(axis='y',visible=False)
    f.subplots_adjust(left=0.235,top=0.79,bottom=0.08)
    ax.legend(frameon=False,ncol=2,loc='lower left',bbox_to_anchor=(0,1.0),fontsize=9,borderaxespad=0)
    keep(f,'never_flown')

def published(s,w):
    q=[r for r in w['published_sizes_extra']+s['published_sizes'] if r['found']]
    q.sort(key=lambda r: r['time_utc'])
    f,ax=frame(f"{sum(abs(r['off_by'])<0.01 for r in q)} of {len(q)} recovered sizes are within 1% of a value the operators printed",'Zero is the size recovered from the public trajectory. The marks show where the published values fall.',(9,5.4))
    y=np.arange(len(q))[::-1]
    ax.axvline(0,color=INK,linewidth=1)
    for key,colour,name,mark in(('planned_cms',HOLD,'planned by the operators','o'),('rebuilt_cms',TIMING,'reconstructed by the operators','D')):
        ax.scatter([100*(r[key]/r['size_cms']-1) for r in q],y,s=60,color=colour,marker=mark,label=name,zorder=3,edgecolor='white',linewidth=1.5)
    ax.set_yticks(y,[f"{r['name']}   {r['size_cms']/100:.2f} m/s" if r['size_cms']>=100 else f"{r['name']}   {r['size_cms']:.1f} cm/s" for r in q])
    ax.tick_params(axis='y',length=0,labelcolor=INK)
    ax.set_xlabel('difference from the recovered size, %')
    f.subplots_adjust(left=0.2,bottom=0.14,top=0.78)
    ax.legend(frameon=False,ncol=2,loc='lower left',bbox_to_anchor=(0,1.0),fontsize=9,borderaxespad=0)
    keep(f,'published_sizes')

def detection(t,y,events,push):
    from gn.events import SPEED_FLAG,leftovers
    sky=Sky(t[0],t[-1])
    speed=np.linalg.norm(leftovers(t,y,sky,push)[1],axis=1)
    f,ax=frame('Engine burns stand far above everything else',"Speed change that gravity and sunlight can't explain, for every hour since July 2022",(9.6,4.8))
    marked=np.zeros(len(speed),bool)
    for e in events: marked[e.before:e.after]=True
    ax.scatter([date(q) for q in t[:-1][~marked]],np.maximum(speed[~marked],1e-4),s=1,color='#cfcfcf',rasterized=True,linewidth=0,label='quiet hours')
    groups=((('maintenance','insertion','transfer'),HOLD,'burns in the record',34),(('small',),TIMING,'small events',14),(('join','unclear'),THIRD,'navigation files joined',14))
    for kinds,colour,name,size in groups:
        e=[q for q in events if q.kind in kinds]
        ax.scatter([date(q.t) for q in e],[max(q.size,1e-4) for q in e],s=size,color=colour,label=f'{name} ({len(e)})',zorder=3,edgecolor='white',linewidth=0.5)
    ax.axhline(SPEED_FLAG,color=QUIET,linewidth=1,linestyle=(0,(4,4)))
    ax.text(date(t[0]-20*DAY),SPEED_FLAG*1.25,'flag level',fontsize=8.5,color=QUIET)
    ax.set_yscale('log')
    ax.set_ylabel('cm/s')
    calendar(ax)
    f.subplots_adjust(top=0.78)
    ax.legend(frameon=False,ncol=4,loc='lower left',bbox_to_anchor=(0,1.0),fontsize=8.5,borderaxespad=0)
    keep(f,'detection')

def orbit(t,y,burns):
    """One loop of the real path, seen from the side in the frame that turns with the Moon."""
    sky=Sky(t[0],t[-1])
    f,ax=plt.subplots(figsize=(5.4,7.2))
    f.subplots_adjust(top=0.86,left=0.16,right=0.96,bottom=0.09)
    f.text(0.03,0.965,'Where on the orbit the burns happen',fontsize=13,fontweight='bold',va='top')
    f.text(0.03,0.925,'Side view that turns with the Moon. Bigger dots are bigger burns.',fontsize=9.5,color=QUIET,va='top')
    late=np.flatnonzero(t>M.SETTLED)
    turn=lambda i: np.array([sky.rotating(t[q])[0]@y[q,:3] for q in i])/1e3
    p=turn(late[::3])
    ax.plot(p[:,0],p[:,2],color='#d9d9d9',linewidth=0.5,zorder=1)
    for b in burns:
        i=int(np.argmin(abs(t-when(b))))
        q=turn([i])[0]
        ax.scatter(q[0],q[2],s=6+2.2*b['flown_cms'],color=HOLD,alpha=0.75,edgecolor='white',linewidth=0.6,zorder=3)
    ax.add_patch(plt.Circle((0,0),MOON_RADIUS/1e3,color='#8a8a8a',zorder=2))
    ax.annotate('Moon',(1.7,0.6),xytext=(9,2),textcoords='data',fontsize=9,color=QUIET)
    ax.set_aspect('equal')
    ax.set(xlabel='away from the Earth, thousand km',ylabel='north, thousand km')
    keep(f,'orbit')

def operators_marks(burns,h):
    """Three rows, one column per planned burn: what JPL's record shows, what this list says, and what the operators marked on their own chart."""
    m=h['marks']
    theirs={number(n):q['marked']=='executed' for n,q in charts().items() if q['angle_deg'] is not None}
    ours={number(b['name']):b for b in burns}
    n=np.array(sorted(theirs))
    record,flown,done=(np.array(q) for q in([k in ours and ours[k]['in_record']=='yes' for k in n],[k in ours and ours[k]['status']!='never flown' for k in n],[theirs[k] for k in n]))
    f,ax=frame(f"This list agrees with the operators on all {m['planned_burns_on_the_chart']} planned burns on their chart",
        f"Each column is one planned burn, from OMM-1 to {m['chart_ends_at']}. We looked at the operators' chart only after the list was public.",(9.6,3.5))
    for y,has,name in((2,record,"JPL's public record"),(1,flown,'this list'),(0,done,"the operators' chart")):
        wrong=has!=done
        ax.vlines(n[has&~wrong],y-0.3,y+0.3,color=HOLD,linewidth=3.4)
        ax.vlines(n[has&wrong],y-0.3,y+0.3,color=TIMING,linewidth=3.4)
        ax.scatter(n[~has&~wrong],np.full((~has&~wrong).sum(),y),s=4,color='#c4c4c4',linewidth=0)
        ax.scatter(n[~has&wrong],np.full((~has&wrong).sum(),y),s=52,facecolor='white',edgecolor=TIMING,linewidth=1.8,zorder=3)
        ax.text(-3,y,name,ha='right',va='center',fontsize=10)
    for k in n[record!=done]: ax.text(k+{69:-1.6,70:1.6}.get(int(k),0),2.42,str(k),ha='center',fontsize=8.5,color=QUIET)
    ax.set(xlim=(-1.5,139),ylim=(-0.55,2.75),yticks=[],xlabel='number of the planned burn')
    ax.spines['left'].set_visible(False)
    ax.grid(visible=False)
    f.subplots_adjust(left=0.195,right=0.985,top=0.71,bottom=0.15)
    key=[plt.Line2D([],[],color=HOLD,linewidth=3.4,label='burn'),plt.Line2D([],[],color='#c4c4c4',marker='o',markersize=3,linewidth=0,label='no burn'),
        plt.Line2D([],[],color=TIMING,linewidth=3.4,label='recorded, but never flown'),plt.Line2D([],[],color='white',marker='o',markersize=7,markeredgecolor=TIMING,markeredgewidth=1.8,linewidth=0,label='flown, but not recorded')]
    ax.legend(handles=key,frameon=False,ncol=4,loc='lower left',bbox_to_anchor=(0,1.0),fontsize=9,borderaxespad=0,handlelength=1.1,columnspacing=1.8)
    keep(f,'operators_marks')

def operators_sizes(h):
    """The size in JPL's record and the size in this list, against what the operators worked out from tracking."""
    z,top=h['sizes'],36
    f,ax=frame("Corrected sizes land close to the operators' own",
        f"Zero is the size the operators worked out from tracking, read from their 2025 charts. {z['within_10_percent']} of {z['burns']} sizes in this list are within 10%.",(9.6,4.9))
    x=np.array([number(b['name']) for b in h['burns']])
    rec=np.array([100*(b['record_cms']/b['outcome_cms']-1) if b['record_cms'] else np.nan for b in h['burns']])
    here=np.array([100*b['off'] for b in h['burns']])
    ax.axhspan(-10,10,color='#f3f3f3',zorder=0)
    ax.axhline(0,color=INK,linewidth=1)
    ax.vlines(x,here,np.minimum(rec,top),color='#cfcfcf',linewidth=1.6,zorder=1)
    ax.scatter(x,rec,s=44,color=TIMING,marker='D',edgecolor='white',linewidth=1.2,zorder=2,label="as JPL's record has it")
    ax.scatter(x,here,s=52,color=HOLD,edgecolor='white',linewidth=1.2,zorder=3,label='in this list')
    for k,v in zip(x,rec):
        if v>top: ax.annotate(f'+{v:.0f}%',(k,top),xytext=(k+(-1.5 if k==81 else 1.5),top-1.2),ha='right' if k==81 else 'left',va='top',fontsize=8.5,color=QUIET)
    for b,k,v in zip(h['burns'],x,here):
        if abs(v)>20: ax.annotate(b['name'],(k,v),xytext=(8,0),textcoords='offset points',va='center',fontsize=8.5,color=QUIET)
    ax.set(ylim=(-top,top),xlim=(0,146),xlabel='number of the planned burn',ylabel="difference from the operators' size, %")
    ax.grid(axis='x',visible=False)
    f.subplots_adjust(top=0.79)
    ax.legend(frameon=False,ncol=2,loc='lower left',bbox_to_anchor=(0,1.0),fontsize=9,borderaxespad=0)
    keep(f,'operators_sizes')

def draw_all(t,y,rows,events,push):
    s,w=(json.loads((M.RESULTS/f'{n}.json').read_text(encoding='utf-8')) for n in('summary','flight_record'))
    burns=[r for r in rows if r['kind']=='maintenance']
    stay=[b for b in burns if b['flown_hold_cms'] is not None]
    fuel_split(burns,w)
    look_ahead(s,w)
    counts(burns,w)
    never_flown(burns,w)
    published(s,w)
    against=M.RESULTS/'operators_charts.json'
    if against.exists(): # a made-up flight in the tests has nothing to compare with
        h=json.loads(against.read_text(encoding='utf-8'))
        operators_marks(burns,h)
        operators_sizes(h)
    detection(t,y,events,push)
    orbit(t,y,stay)
