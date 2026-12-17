"""Estimate downstream intent-to-treat effects of first-round enrollment defaults."""
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd
from scipy.stats import t
import statsmodels.formula.api as smf

ROOT = Path(__file__).resolve().parent
Y, Z, X = 'takeup_survey', 'default', 'pre_takeup_rate'
COV = ['age', 'agpop', 'male', 'ricearea_2010', 'literacy', 'intensive', 'risk_averse', 'disaster_prob']
FE = 'default + C(village)'
ADJ = FE + ' + ' + ' + '.join(COV)
SEED = 5200

def load():
    d = pd.read_csv(ROOT / 'social_insure.csv')
    assert len(d) == 1410 and not d[[Y,Z,X,'address','village']].isna().any().any()
    assert set(d[Y]) == set(d[Z]) == {0,1} and d[X].between(0,1).all()
    assert d.groupby('address')[[Z,X,'village']].nunique().eq(1).all().all()
    assert d.address.nunique() == 166 and d.village.nunique() == 44
    return d

def fit(d, rhs=Z, outcome=Y, cluster='address'):
    # Small-sample CR1 adjustment and t(G-1); rows in each natural village co-vary.
    return smf.ols(outcome + ' ~ ' + rhs, data=d, missing='raise').fit(
        cov_type='cluster', cov_kwds={'groups':d[cluster], 'use_correction':True,
                                      'df_correction':True}, use_t=True)

def record(m):
    lo, hi = m.conf_int().loc[Z]
    return dict(n=int(m.nobs), g=int(m.df_resid_inference+1), estimate=float(m.params[Z]),
                se=float(m.bse[Z]), lower=float(lo), upper=float(hi), p=float(m.pvalues[Z]))

def arm_diff(d):
    a = d.groupby(Z)[Y].mean()
    return float(a[1]-a[0])

def ar_interval(d):
    """Invert the clustered test of zero instrument effect on Y-bX.

    The coefficient on Z and each cluster score are linear in Y-bX. Recover
    the full variance polynomial at 0, +1, -1. The roots delimit the set here.
    """
    a = fit(d,ADJ)
    b = fit(d,ADJ,X)
    def var(k):
        return float(fit(d.assign(rescaled=d[Y]-k*d[X]),ADJ,'rescaled').bse[Z]**2)
    v0, vp, vm = [var(k) for k in (0,1,-1)]
    r, f = a.params[Z], b.params[Z]
    c2 = t.ppf(.975,a.df_resid_inference)**2
    coefs = [f*f-c2*(.5*(vp+vm)-v0), -2*r*f-c2*.5*(vp-vm), r*r-c2*v0]
    roots = np.roots(coefs)
    if coefs[0] <= 0 or not np.isreal(roots).all():
        raise ValueError('AR set is not a bounded interval for these data. Inspect the quadratic.')
    l,h = sorted(roots.tolist())
    return dict(first_stage=record(b),F=float(b.tvalues[Z]**2),ratio=float(r/f),
                ar95=[l,h],ratio_if_direct_3pp=float((r-.03)/f))

def village_checks(d, reps=9999):
    a = d.groupby(['address', Z])[Y].agg(['sum','size','mean']).reset_index()
    # Bootstrap clusters separately in each arm, preserving joint sizes and counts.
    rng = np.random.default_rng(SEED)
    samples=[]
    for z in [0,1]:
        q=a.loc[a[Z].eq(z), ['sum','size']].to_numpy()
        draw=rng.integers(0,len(q),size=(reps,len(q)))
        totals=q[draw].sum(axis=1)
        samples.append(totals[:,0]/totals[:,1])
    boot=np.quantile(samples[1]-samples[0],[.025,.975])
    loo = [arm_diff(d.loc[d.address.ne(g)]) for g in d.address.unique()]
    # Equal-village estimand: Welch interval with one observation per cluster.
    s=a.groupby(Z)['mean'].agg(['mean','var','size'])
    u=s['var']/s['size']
    df=u.sum()**2 / (u**2/(s['size']-1)).sum()
    val=s['mean'].loc[1]-s['mean'].loc[0]
    gap=t.ppf(.975,df)*np.sqrt(u.sum())
    return dict(bootstrap=boot.tolist(),draws=reps,seed=SEED,loo=[min(loo),max(loo)],
                equal_village=[float(val),float(val-gap),float(val+gap)],welch_df=float(df))

def analyze(d):
    complete=d.dropna(subset=COV)
    estimates={'pooled':record(fit(d)), 'admin_fe':record(fit(d,FE)),
               'complete_only':record(fit(complete)), 'paper':record(fit(complete,ADJ)),
               'broad_cluster':record(fit(d,cluster='village'))}
    assert abs(estimates['pooled']['estimate']-arm_diff(d)) < 1e-12
    arms=[]
    for z,g in d.groupby(Z):
        arms.append(dict(z=int(z), n=len(g), villages=g.address.nunique(),
                         buyers=int(g[Y].sum()),rate=float(g[Y].mean()),complete=len(g.dropna(subset=COV))))
    balance={}
    for v in COV:
        cols=d.groupby(Z)[v]
        means=cols.mean()
        balance[v]={'mean':means.tolist(),'missing':int(d[v].isna().sum()),
                    'smd':float((means[1]-means[0])/np.sqrt(cols.var().mean()))}
    # Ask if a missing fraction m of EACH target arm could explain the gap.
    # Worst case assigns all absent treated outcomes 0 and absent controls 1.
    tau=arm_diff(d)
    literacy_gap=abs(np.diff(balance['literacy']['mean'])[0])
    return {'arms':arms,'balance':balance,'estimates':estimates,'iv':ar_interval(complete),
            'stress':village_checks(d),
            'sensitivity':{'tipping_missing':tau/(1+tau),'lower_at_10pct_missing':.90*tau-.10,
                           'imbalance_for_30pp_driver':tau/.30,
                           'gap_multiple_vs_literacy':tau/.30/literacy_gap,
                           'hurdle_bias':tau-.05},
            'source_sha256':hashlib.sha256((ROOT/'social_insure.csv').read_bytes().replace(b'\r\n',b'\n')).hexdigest()}

if __name__=='__main__':
    findings=analyze(load())
    (ROOT/'results.json').write_text(json.dumps(findings, indent=2, allow_nan=False)+'\n')
    print(json.dumps(findings['estimates']['pooled'], indent=2))
