"""Plot posterior price responses and their paired difference."""
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
out = Path(__file__).resolve().parents[1] / 'results'
df = pd.read_csv(out/'baseline.csv')
fig,axs=plt.subplots(2,1,figsize=(8,7.5),sharex=True)
fig.subplots_adjust(left=.10,right=.95,top=.82,bottom=.14,hspace=.36)
ink='#162e46'
fig.text(.025,.947,'The Nasdaq-100 falls further behind by month six',fontsize=16,weight='bold',color=ink)
fig.text(.025,.894,'Response to a 25 bp rise in the two-year Treasury yield  •  Shading covers 90% of draws',fontsize=10.8,color=ink)
for ax,title in zip(axs,['Price index relative to baseline (%)','Nasdaq-100 minus S&P 500 (percentage points)']):
    ax.set_title(title,loc='left',color=ink,weight='bold',fontsize=12,pad=10)
    ax.axhline(0,color='#5c6d79',lw=1)
    ax.axvline(6,color='#83949b',ls=':',lw=1)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0,pad=6,colors=ink)
    ax.set_xlim(0,12)
    ax.set_axisbelow(True)
    ax.grid(axis='y',color='#e4eaed')
for i,(series,label,c) in enumerate([('SP500','S&P 500','#00766c'),('NASDAQ100','Nasdaq-100','#b44923'),('gap','Gap','#344d88')]):
    ax=axs[int(i==2)]
    d=df[df.series==series].reset_index()
    y=d['median']
    ax.fill_between(d.month,d.low,d.high,color=c,alpha=.15)
    ax.plot(d.month,y,color=c,lw=2.6)
    ax.scatter(6,y[6],s=42,color=c,zorder=5)
    ax.annotate(f'{label}  {y[6]:.2f}'+('%' if i<2 else ' pp'),(6,y[6]),xytext=(9,7 if i!=1 else -17),textcoords='offset points',color=c,weight='bold',fontsize=11)
axs[0].set_yticks([-3,-2,-1,0,1])
axs[1].set_yticks([-2.5,-2,-1.5,-1,-.5,0])
axs[1].set_xlabel('Months since the yield shock',labelpad=10,color=ink)
fig.text(.025,.022,'Source: FRED, Dec 2016–Sep 2025. Lines show posterior medians. The gap is calculated within each draw.',fontsize=9.7,color=ink)
fig.savefig(out/'responses.png',dpi=200)
