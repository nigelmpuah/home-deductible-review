"""Check saved results, including a closed-form comparison of expected losses."""
import sys
from math import log, sqrt, exp, erf
from pathlib import Path
import pandas as pd
import numpy as np
from src.simulate import config


def stop_loss(mean,sd,d):
    # E[(X-d)+] for a lognormal X with given arithmetic mean.
    def phi(z):
        return .5*(1+erf(z/sqrt(2)))
    z=(log(mean/d)-sd**2/2)/sd
    return mean*phi(z+sd)-d*phi(z)


def verify(path):
    a=config()
    df=pd.read_csv(path/'runs.csv')
    opt=pd.read_csv(path/'options.csv')
    p=pd.read_csv(path/'policy_results.csv')
    assert len(p)==30000 and len(df)==2700 and len(opt)==9
    assert not p.duplicated(["household","deductible"]).any()
    assert not df.duplicated(["scenario","seed","group","deductible"]).any()
    assert (p.groupby("household").deductible.nunique()==3).all()
    for obj in [df,p]:
        np.testing.assert_allclose(obj.gross,obj.paid+obj.retained,rtol=0,atol=.005)
        np.testing.assert_allclose(obj.profit,obj.premium-obj.paid-obj.expenses,rtol=0,atol=.005)
    np.testing.assert_allclose(df.margin,1-df.combined_ratio,atol=1e-9)
    assert (df.groupby(["seed","scenario","group"]).gross.nunique()==1).all()
    assert (df.groupby(["seed","scenario","group"]).paid.diff().fillna(0)<=0).all()
    assert (df[df.group=='All'].policies==10000).all()
    for rec in opt.itertuples():
        q=p[p.deductible==rec.deductible]
        if rec.group!="All":
            q=q[q.group==rec.group]
        for field in ('gross','paid','retained','profit','expenses','premium','claims'):
            assert abs(q[field].sum()-getattr(rec,field))<.005
        assert abs(q.customer_cost.quantile(.95)-rec.p95_cost)<.005
        assert abs((q.retained>a['reserve']).mean()-rec.over_reserve)<1e-8
    print('PASS: policy totals, customer costs, claim counts, option pairing and underwriting identities')
    for name,k in [('Standard','s'),('Elevated','e')]:
        sub=df[(df.scenario=='Base') & (df.group==name)]
        mean,sd,freq=a['sev_'+k],a['sigma'],a['freq_'+k]
        for d,part in sub.groupby('deductible'):
            theory=freq*(stop_loss(mean,sd,d)-stop_loss(mean,sd,d+a['payment_cap']))
            observed=part.paid.sum()/part.policies.sum()
            print(f'{name:8} {d:4}   theory {theory:.2f}   simulated {observed:.2f}   difference {observed/theory-1:+.2%}')
            # Broad diagnostic for the fixed 100 seeds, not a confidence interval.
            assert abs(observed/theory-1)<.05
    print('PASS: all six pooled loss costs within 5% of closed-form values')


if __name__=='__main__':
    verify(Path(sys.argv[1]))
