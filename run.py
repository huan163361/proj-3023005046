"""python run.py 在本地从两张原始表重建所有分析表及图。"""
from src.analysis import export
from src.figures import destinations, gaps, influence

if __name__ == '__main__':
    c, a, six, h, s = export()
    destinations(a)
    gaps(a, six)
    influence(s)
    print(f"Campus N={c['n']} Pearson={c['pearson']:.6f} Yates={c['yates']:.6f}")
    print(f"Six N={six['n']} E={h['expected']:.6f} CMH={h['chi2']:.6f} p={h['p']:.6f}")
    print(s[['n','raw_pp','std_pp','change_pp']].round(4))
