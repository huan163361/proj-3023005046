"""由脚本和 Notebook 共用。图中数值取自内存中的分析表。"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt, font_manager
from .analysis import ROOT

INK, SEA, RUST, GREY, FAINT = '#162F45', '#00796E', '#B64B28', '#486076', '#E1E9ED'


def setup():
    faces = {f.name for f in font_manager.fontManager.ttflist}
    font = next((f for f in ['Microsoft YaHei','Noto Sans CJK SC','Noto Sans SC',
                              'Source Han Sans SC','PingFang SC','SimHei'] if f in faces), None)
    if not font:
        raise RuntimeError('请先安装中文字体，例如 Noto Sans CJK SC，再重新运行。')
    plt.rcParams.update({'font.family': [font, 'DejaVu Sans'], 'font.size': 12,
                         'text.color': INK, 'xtick.color': GREY, 'ytick.color': INK,
                         'axes.labelcolor': INK, 'axes.unicode_minus': True})


def axis(ax, labels, limits, ticks):
    ax.set(xlim=limits, ylim=(len(labels)-.5, -.5), yticks=range(len(labels)),
           yticklabels=labels, xticks=ticks)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(axis='x', color=FAINT, lw=.9)
    ax.tick_params(length=0, pad=7)
    ax.tick_params(axis='x', labelsize=11)
    ax.tick_params(axis='y', labelsize=12.5)


def save(fig, name, folder):
    folder = Path(folder)
    folder.mkdir(exist_ok=True, parents=True)
    path = folder / (name+'.png')
    fig.savefig(path, dpi=240, facecolor='white', metadata={'Software':'Matplotlib'})
    plt.close(fig)
    return path


def destinations(a, folder=ROOT/'figures'):
    setup()
    fig, (left, right) = plt.subplots(1, 2, figsize=(9.6, 3.85), gridspec_kw={'width_ratios':[1.21,1]})
    fig.subplots_adjust(left=.05,right=.984,top=.81,bottom=.118,wspace=.15)
    axis(left, a.index, (0,40), [0,10,20,30,40])
    axis(right, a.index, (0,80), [0,20,40,60,80])
    for i,r in enumerate(a.itertuples()):
        f,m,v = 100*r.flow_f,100*r.flow_m,100*r.pooled
        left.axhline(i+.5, color='#EDF1F3', lw=.7, zorder=0)
        for val,dy,c,style in [(f,-.16,SEA,'o'),(m,.16,RUST,'s')]:
            left.plot(val,i+dy,style,color=c,ms=7)
            left.text(val+1.1,i+dy,f'{val:.1f}',color=c,va='center',fontsize=10.8)
        right.barh(i,v,.43,color=INK)
        right.text(v+1.8,i,f'{v:.1f}',va='center',fontsize=11.5)
    left.set_title('各组申请流向（%）',loc='left',pad=12,fontsize=14,weight='bold',color=INK)
    right.set_title('院系合并录取率（%）',loc='left',pad=12,fontsize=14,weight='bold',color=INK)
    for marker,c,label in [('o',SEA,'女'),('s',RUST,'男')]:
        left.plot([],[],marker,color=c,ms=7,label=label)
    left.legend(loc='lower right',bbox_to_anchor=(1.02,1.011),frameon=False,ncol=2,
                handlelength=.7,columnspacing=1.1,handletextpad=.4,fontsize=12)
    return save(fig,'01_destinations',folder)


def gaps(a, six, folder=ROOT/'figures'):
    setup()
    rows = [dict(label=k,**v) for k,v in a.to_dict('index').items()] + [dict(label='合计',**six)]
    fig,ax=plt.subplots(figsize=(9.6,4.35))
    fig.subplots_adjust(left=.18,right=.727,top=.845,bottom=.128)
    axis(ax,[f"{r['label']}    n={r['n']:,.0f}" for r in rows],(-21,30),[-20,-10,0,10,20,30])
    ax.axvline(0,color=INK,lw=1.15)
    ax.axhspan(5.5,6.5,color='#EBF2F5',zorder=-1)
    for i,r in enumerate(rows):
        g,l,h=r['gap_pp'],r['low_pp'],r['high_pp']
        c=INK if i==6 else (SEA if g>0 else RUST)
        ax.errorbar(g,i,xerr=[[g-l],[h-g]],fmt='D' if i==6 else 'o',color=c,
                    elinewidth=1.9,ms=8,capsize=4)
        ax.text(1.04,i,f'{g:+.2f}',transform=ax.get_yaxis_transform(),color=c,weight='bold',va='center')
        ax.text(1.212,i,f'[{l:.2f}, {h:.2f}]',transform=ax.get_yaxis_transform(),fontsize=11,va='center')
    ax.text(0,1.073,'女性减男性录取率差（百分点）',transform=ax.transAxes,weight='bold',fontsize=13)
    ax.text(1.04,1.073,'率差',transform=ax.transAxes,weight='bold')
    ax.text(1.212,1.073,'95% 置信区间',transform=ax.transAxes,weight='bold')
    return save(fig,'02_gaps',folder)


def influence(s, folder=ROOT/'figures'):
    setup()
    fig,ax=plt.subplots(figsize=(9.6,3.85))
    fig.subplots_adjust(left=.106,right=.848,top=.83,bottom=.14)
    labels=['完整样本' if k=='All' else '移除 '+k for k in s.index]
    axis(ax,labels,(-.2,6.7),np.arange(7))
    ax.axvline(0,color=INK,lw=1.1)
    ax.axvline(s.loc['All','std_pp'],color=GREY,ls=(0,(4,3)),lw=1.35)
    key=s.change_pp.abs().idxmax()
    for i,r in enumerate(s.itertuples()):
        c=INK if i==0 else RUST if r.Index==key else SEA
        ax.hlines(i,0,r.std_pp,color=c,linewidth=2.5)
        ax.plot(r.std_pp,i,marker='D' if i==0 else 's' if r.Index==key else 'o',ms=8.5,color=c)
        ax.text(1.06,i,f'{r.std_pp:+.2f}',va='center',color=c,weight='bold',transform=ax.get_yaxis_transform())
    ax.text(0,1.082,'共同权重下的录取率差（女减男，百分点）',transform=ax.transAxes,weight='bold',fontsize=13)
    ax.text(1.06,1.082,'率差',transform=ax.transAxes,weight='bold')
    return save(fig,'03_influence',folder)
