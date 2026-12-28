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
from gn.clock import START,seconds
from gn.constants import DAY,MOON_RADIUS
from gn.sky import Sky
from gn.targets import LOOK,PUBLISHED_AIM
HOLD,TIMING,THIRD,NEITHER='#257de0','#f47230','#00b894','#9c9c9c'
INK,QUIET,GRID='#191919','#666666','#e6e6e6'
plt.rcParams|={'font.size':10,'axes.edgecolor':GRID,'axes.labelcolor':QUIET,'xtick.color':QUIET,'ytick.color':QUIET,'axes.spines.top':False,'axes.spines.right':False,
    'axes.grid':True,'grid.color':GRID,'grid.linewidth':0.8,'axes.axisbelow':True,'figure.dpi':160,'savefig.facecolor':'white','font.family':'DejaVu Sans','text.color':INK}

def date(t): return START+timedelta(seconds=float(t))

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

def fuel_split(burns,s):
    f3=s['measurement_3_share']
    burns=[b for b in burns if b['hold_cms'] is not None]
    f,ax=frame(f"Keeping a schedule raised CAPSTONE's Δv bill from {f3['hold_ms']:.1f} to {f3['total_ms']:.1f} m/s",
        f"Each bar is one of {f3['burns']} maintenance burns. Blue is what holding the orbit alone would have cost, {100*f3['share']:.0f}% of the total.",(9.6,4.8))
    x=[date(when(b)) for b in burns]
    base=np.zeros(len(burns))
    for key,colour,name in(('hold_cms',HOLD,'holding the orbit'),('timing_cms',TIMING,'added to arrive on time'),('neither_cms',NEITHER,'neither')):
        h=np.array([b[key] for b in burns])
        ax.bar(x,h,width=5.5,bottom=base,color=colour,label=name)
        base+=h
    for b,q in zip(burns,x):
        if b['name'] in M.TESTED: ax.annotate(b['name'],(q,b['size_cms']),xytext=(0,4),textcoords='offset points',ha='center',fontsize=8,color=QUIET)
    ax.set_ylabel('size, cm/s')
    ax.set_ylim(0,1.14*max(base))
    ax.grid(axis='x',visible=False)
    calendar(ax)
    ax.legend(frameon=False,ncol=3,loc='upper right',fontsize=9,borderaxespad=0)
    keep(f,'fuel_split')

def look_ahead(s):
    d=s['prediction_2_distance']
    m=d['median_miss_by_look_ahead_deg']
    f,ax=frame('The burns show how far ahead the operators were aiming',f"Median angle between {d['burns']} burns and the plane each look-ahead predicts. These burns played no part in building the method.")
    k=np.arange(1,LOOK+1)
    ax.axhline(30,color=QUIET,linewidth=1,linestyle=(0,(4,4)))
    ax.text(LOOK+0.35,31.5,'random directions: 30°',ha='right',va='bottom',fontsize=9,color=QUIET)
    ax.plot(k,m,color='#c9c9c9',linewidth=2,zorder=2)
    colours=[HOLD if q==PUBLISHED_AIM else NEITHER for q in k]
    ax.scatter(k,m,s=[110 if q==PUBLISHED_AIM else 55 for q in k],c=colours,zorder=3,edgecolor='white',linewidth=1.5)
    for q,v in zip(k,m): ax.annotate(f'{v:.1f}°',(q,v),xytext=(10,8),textcoords='offset points',ha='center',fontsize=9,fontweight='bold' if q==PUBLISHED_AIM else None)
    ax.annotate("the operators' published rule",(PUBLISHED_AIM,m[PUBLISHED_AIM-1]),xytext=(0,-20),textcoords='offset points',ha='center',fontsize=9,color=INK)
    ax.set(xlim=(0.6,LOOK+0.4),ylim=(-6,max(48,max(m)*1.15)),xticks=k,yticks=[0,10,20,30,40],xlabel='closest approach the burn is assumed to aim at, counted from the burn',ylabel='degrees')
    ax.set_yticklabels([f'{q}°' for q in(0,10,20,30,40)])
    f.subplots_adjust(bottom=0.14)
    keep(f,'look_ahead')

def counts(burns,s):
    f,ax=frame("The number of burns found matches the operators' own running counts",'Line: burns in this catalogue. Rings: counts the operators announced, on the dates they announced them.')
    x=[date(when(b)) for b in burns]
    ax.step([date(M.SETTLED),*x,date(seconds(M.LAST_DAY))],[*range(len(x)+1),len(x)],where='post',color=HOLD,linewidth=2)
    for c in s['published_counts']:
        q=datetime.strptime(c['date'],'%Y-%m-%d')
        ax.scatter([q],[c['published']],s=80,facecolor='white',edgecolor=TIMING,linewidth=2,zorder=3)
        ax.annotate(str(c['published']),(q,c['published']),xytext=(-9,5),textcoords='offset points',ha='right',fontsize=9)
    ax.set_ylabel('maintenance burns so far')
    ax.set_ylim(0,None)
    calendar(ax)
    keep(f,'burn_counts')

def published(s):
    q=[r for r in s['published_sizes'] if r['found']]
    f,ax=frame("Recovered burn sizes against the operators' own numbers",'Zero is the size recovered from the public trajectory. The dots show where the published values fall.',(9,4.8))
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
    groups=((('maintenance','insertion','transfer'),HOLD,'burns',34),(('small',),TIMING,'small events',14),(('join','unclear'),THIRD,'navigation files joined',14))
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
    f.text(0.03,0.925,'Side view that turns with the Moon. The Earth is far to the left.',fontsize=9.5,color=QUIET,va='top')
    late=np.flatnonzero(t>M.SETTLED)
    turn=lambda i: np.array([sky.rotating(t[q])[0]@y[q,:3] for q in i])/1e3
    p=turn(late[::3])
    ax.plot(p[:,0],p[:,2],color='#d9d9d9',linewidth=0.5,zorder=1)
    for b in burns:
        i=int(np.argmin(abs(t-when(b))))
        q=turn([i])[0]
        ax.scatter(q[0],q[2],s=6+2.2*b['size_cms'],color=HOLD,alpha=0.75,edgecolor='white',linewidth=0.6,zorder=3)
    ax.add_patch(plt.Circle((0,0),MOON_RADIUS/1e3,color='#8a8a8a',zorder=2))
    ax.annotate('Moon',(1.7,0.6),xytext=(9,2),textcoords='data',fontsize=9,color=QUIET)
    ax.set_aspect('equal')
    ax.set(xlabel='away from the Earth, thousand km',ylabel='north, thousand km')
    keep(f,'orbit')

def draw_all(t,y,rows,events,push):
    s=json.loads((M.RESULTS/'summary.json').read_text())
    burns=[r for r in rows if r['kind']=='maintenance']
    fuel_split(burns,s)
    look_ahead(s)
    counts(burns,s)
    published(s)
    detection(t,y,events,push)
    orbit(t,y,burns)
