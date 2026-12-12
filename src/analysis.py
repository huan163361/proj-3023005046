"""所有差均为女减男（百分点），所有 OR 以男为参照。无随机计算。"""
from pathlib import Path
import hashlib
import itertools
import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency, chi2, norm
from statsmodels.stats.contingency_tables import StratifiedTable
from statsmodels.stats.proportion import confint_proportions_2indep

ROOT = Path(__file__).resolve().parents[1]
SEX = ['Female', 'Male']
OUTCOME = ['Admitted', 'Rejected']
DEPTS = list('ABCDEF')
HASHES = {'UCBAdmissions.csv': '92ae5a362fd3a09847ee388823286381b847b48fd1c9a1eca387c987a1b5eba3',
          'campus.csv': '919deca7415dc3376d571f71be0e5f69c87508e3cd006ed865f9ef75f0817b76'}


def load_raw():
    raw = ROOT / 'data/raw'
    for name, digest in HASHES.items():
        assert hashlib.sha256((raw / name).read_bytes()).hexdigest() == digest, name
    campus = pd.read_csv(raw / 'campus.csv').set_index('Gender').loc[SEX, OUTCOME]
    x = pd.read_csv(raw / 'UCBAdmissions.csv')
    assert campus.shape == (2, 2) and campus.to_numpy().sum() == 12763
    assert len(x) == 24 and not x.isna().any().any() and x.rownames.is_unique
    assert set(zip(x.Dept, x.Gender, x.Admit)) == set(itertools.product(DEPTS, SEX, OUTCOME))
    assert pd.api.types.is_integer_dtype(x.Freq) and x.Freq.ge(0).all()
    assert x.Freq.sum() == 4526
    t = x.pivot_table(index='Gender', columns='Admit', values='Freq', aggfunc='sum')
    assert t.loc[SEX, OUTCOME].values.tolist() == [[557, 1278], [1198, 1493]]
    return campus, x


def campus_tests(obs):
    pearson = chi2_contingency(obs, correction=False)
    yates = chi2_contingency(obs, correction=True)
    expected = pearson.expected_freq
    residual = obs - expected
    return pearson, yates, expected, residual


def effects(table):
    # 行为女、男，列为录取、拒绝。先保留频数，再算组内率及独立二项模型区间。
    (fa, fr), (ma, mr) = np.asarray(table, dtype=int).tolist()
    nf, nm = fa + fr, ma + mr
    pf, pm = fa / nf, ma / nm
    lo, hi = confint_proportions_2indep(fa, nf, ma, nm, method='newcomb', compare='diff')
    odds = (fa / fr) / (ma / mr)
    se = np.sqrt(1/fa + 1/fr + 1/ma + 1/mr)
    ol, oh = np.exp(np.log(odds) + norm.ppf([.025, .975]) * se)
    return dict(n=nf+nm, nf=nf, fa=fa, fr=fr, nm=nm, ma=ma, mr=mr,
                pf=pf, pm=pm, pooled=(fa+ma)/(nf+nm), gap_pp=100*(pf-pm),
                low_pp=lo*100, high_pp=hi*100, OR=odds, OR_low=ol, OR_high=oh)


def campus_results(campus):
    obs = campus.loc[SEX, OUTCOME].to_numpy()
    p, y, e, r = campus_tests(obs)
    assert np.isclose(chi2_contingency(obs).statistic, y.statistic)
    assert p.dof == y.dof == 1 and np.allclose(r.sum(axis=0), 0)
    cells = pd.DataFrame([dict(Gender=SEX[i], Admit=OUTCOME[j], observed=obs[i,j],
                               expected=e[i,j], residual=r[i,j])
                          for i,j in itertools.product(range(2), repeat=2)])
    return cells, dict(**effects(obs), df=p.dof, pearson=p.statistic, p_pearson=p.pvalue,
                       yates=y.statistic, p_yates=y.pvalue, female_E=e[0,0], female_diff=r[0,0])


def departmental(x):
    pivot = x.pivot(index=['Dept','Gender'], columns='Admit', values='Freq')
    counts = pivot.loc[:, OUTCOME].reset_index()
    rows = {d: effects(pivot.loc[d].loc[SEX, OUTCOME]) for d in DEPTS}
    a = pd.DataFrame.from_dict(rows, orient='index').rename_axis('Dept')
    a['flow_f'] = a.nf / a.nf.sum()
    a['flow_m'] = a.nm / a.nm.sum()
    a['weight'] = a.n / a.n.sum()
    a['contribution_pp'] = a.weight * a.gap_pp
    a['expected_f'] = a.nf * a.pooled
    a['diff_f'] = a.fa - a.expected_f
    a['variance'] = a.nf*a.nm*(a.fa+a.ma)*(a.fr+a.mr) / (a.n**2 * (a.n-1))
    # 若将各层 O-E 写成概率差的加权和，系数为男女申请量之积除以层总量。
    a['balance'] = a.nf*a.nm/a.n
    assert np.allclose(a.balance * (a.pf-a.pm), a.diff_f)
    assert np.allclose(a[['weight','flow_f','flow_m']].sum(), 1)
    return counts, a


def aggregate(a):
    return effects([[a.fa.sum(), a.fr.sum()], [a.ma.sum(), a.mr.sum()]])


def stratified(a):
    observed, expected = a.fa.sum(), a.expected_f.sum()
    variance = a.variance.sum()
    statistic = (observed - expected)**2 / variance
    p = chi2.sf(statistic, 1)
    tables = np.stack([[[r.fa,r.fr], [r.ma,r.mr]] for r in a.itertuples()], axis=2)
    st = StratifiedTable(tables)
    cmh = st.test_null_odds(correction=False)
    assert np.allclose([statistic,p], [cmh.statistic,cmh.pvalue], atol=1e-12, rtol=1e-12)
    h = st.test_equal_odds(adjust=True)
    return dict(observed=observed, expected=expected, diff=observed-expected,
                variance=variance, chi2=statistic, df=1, p=p,
                library_chi2=cmh.statistic, library_p=cmh.pvalue,
                tarone=h.statistic, het_df=len(a)-1, het_p=h.pvalue)


def standardize(a):
    w = a.n / a.n.sum()
    assert np.isclose(w.sum(), 1)
    female = (w * a.pf).sum()
    male = (w * a.pm).sum()
    return w, female, male, 100 * (female - male)


def scenario(a, omit=None):
    b = a if omit is None else a.drop(index=omit)
    w, f, m, gap = standardize(b)
    # 固定本次权重和各层样本量，层、组相互独立，二项方差代入样本率。
    var = b.pf*(1-b.pf)/b.nf + b.pm*(1-b.pm)/b.nm
    half = 100 * norm.ppf(.975) * np.sqrt((w**2 * var).sum())
    raw = aggregate(b)
    assert np.isclose(gap, w @ b.gap_pp)
    return dict(omit=omit or 'All', n=raw['n'], raw_f=raw['pf'], raw_m=raw['pm'],
                raw_pp=raw['gap_pp'], std_f=f, std_m=m, std_pp=gap,
                low_pp=gap-half, high_pp=gap+half,
                **{'w_'+k: w.get(k, 0.) for k in a.index})


def sensitivity(a):
    s = pd.DataFrame([scenario(a, k) for k in [None, *a.index]]).set_index('omit')
    s['change_pp'] = s.std_pp - s.loc['All', 'std_pp']
    assert np.allclose(s.filter(regex='^w_').sum(axis=1), 1)
    return s


def export():
    campus, x = load_raw()
    cells, c = campus_results(campus)
    counts, a = departmental(x)
    six, cmh, s = aggregate(a), stratified(a), sensitivity(a)
    files = {'data/processed/counts': counts, 'results/campus_cells': cells,
             'results/campus': pd.DataFrame([c]), 'results/departments': a.reset_index(),
             'results/six': pd.DataFrame([six]), 'results/stratified': pd.DataFrame([cmh]),
             'results/sensitivity': s.reset_index()}
    for filename, table in files.items():
        out = ROOT / (filename+'.csv')
        out.parent.mkdir(exist_ok=True, parents=True)
        table.to_csv(out, index=False, lineterminator='\n')
    return c, a, six, cmh, s
