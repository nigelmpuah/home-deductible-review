"""Compare changes in household cost against the $500 contract."""
from pathlib import Path
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter
import pandas as pd


def plot(folder):
    df = pd.read_csv(folder / 'sensitivity.csv')
    base = df[df.scenario == 'Base']
    ink, teal, rust = '#16324B', '#007E77', '#C55F37'
    fig, ax = plt.subplots(figsize=(10, 5.7))
    fig.subplots_adjust(left=.235, bottom=.16, right=.93, top=.76)
    fig.text(.045,.91,'What does a higher deductible save?',size=20,weight='bold',color=ink)
    fig.text(.045,.85,'Annual change per household compared with a $500 deductible, in USD',size=12,color=ink)
    ax.set_axisbelow(True)
    ax.grid(axis='x', color='#DEE6EC')
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=7, colors=ink)
    labels=[]
    for j, group in enumerate(['Standard','Elevated','All']):
        sub = base[base.group == group].sort_values('deductible').iloc[1:]
        for k,row in enumerate(sub.itertuples()):
            y = 6-2.4*j-k
            labels.append((y,f"{group}   /   ${row.deductible:,}"))
            for delta, v, col, label in [
                    (.17, row.saving, teal, 'Premium saved'),
                    (-.17, row.extra_retention, rust, 'Extra loss paid by household')]:
                ax.barh(y+delta,v,height=.30,color=col,label=label if j==k==0 else None)
                ax.text(v+5,y+delta,f'${v:.2f}',va='center',color=ink,size=10)
    ax.set_yticks(*zip(*labels),fontsize=11)
    ax.set_xlim(0,410)
    ax.xaxis.set_major_formatter(StrMethodFormatter('${x:,.0f}'))
    ax.legend(loc='lower left',bbox_to_anchor=(-.01,.985),frameon=False,ncol=2,labelcolor=ink)
    fig.text(.045,.035,'Synthetic home insurance   /   Mean of 100 paired books of 10,000 households each',size=10,color='#425F74')
    with (folder/'tradeoff.png').open('xb') as f:
        fig.savefig(f, dpi=170, format='png')
    plt.close(fig)
    print('Saved',folder/'tradeoff.png')


if __name__ == '__main__':
    plot(Path(sys.argv[1]))
