"""Paired Monte Carlo experiment for a synthetic home portfolio."""
import argparse
import csv
from pathlib import Path
import shutil
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CASES = ["Base", "Severity +20%", "Elevated 45%"]
GROUPS = ["Standard", "Elevated", "All"]


def config():
    a = {}
    for f in ("assumptions.csv", "portfolio.csv"):
        with (ROOT/f).open() as stream:
            for r in csv.DictReader(stream):
                k = r["parameter"]
                if f=="portfolio.csv" or k.startswith("deductible_") or k=="payment_cap":
                    a[k] = float(r["value"])
    for k in ("seed", "policies", "runs"):
        a[k] = int(a[k])
    if a["target"]+a["variable"] >= 1:
        raise ValueError("Target and expenses leave no room for claims")
    return a


def generate(a, seed, share):
    rng = np.random.default_rng(seed)
    high = rng.random(a["policies"]) < share
    n = rng.poisson(np.where(high, a["freq_e"], a["freq_s"]))
    ids = np.repeat(np.arange(len(n)), n)
    mu = np.log(np.where(high[ids], a["sev_e"], a["sev_s"])) - a["sigma"]**2/2
    return high, n, ids, rng.lognormal(mu, a["sigma"])


def contracts(a, book, factor=1):
    """Settle each occurrence in cents, then sum within household."""
    high, n, ids, amounts = book
    if not np.isfinite(amounts).all() or (amounts<0).any() or factor <= 0:
        raise ValueError("Invalid loss or severity factor")
    x = np.rint(amounts*factor*100).astype("int64")
    def annual(v):
        z = np.zeros(len(n), dtype="int64")
        np.add.at(z, ids, v)
        return z
    ground = annual(x)
    prev = x
    for level in ("low","middle","high"):
        d = int(a["deductible_"+level])
        above = np.maximum(x-d*100,0)
        paid = np.minimum(above,round(a["payment_cap"]*100))
        if (paid>prev).any():
            raise ArithmeticError("Payment increased at higher deductible")
        prev = paid
        p,r = annual(paid),annual(x-paid)
        if not np.array_equal(p+r,ground) or ground.sum()!=x.sum():
            raise ArithmeticError("Loss reconciliation failed")
        premium = np.round(np.where(high,a["price_e"],a["price_s"])*(1-a["discount_"+level]),2)
        yield d,ground/100,p/100,r/100,annual(above)/100,premium


def evaluate(a,book,seed,case,detail=None):
    high,n,_,_ = book
    rows,ref = [],{}
    for d,g,p,r,u,b in contracts(a,book,a["shock"] if case==CASES[1] else 1):
        expenses = a["fixed"] + b*a["variable"]
        for name,m in zip(GROUPS,(~high,high,np.ones(len(n),bool))):
            size = int(m.sum())
            if not size:
                raise ValueError("Empty group")
            paid,gross,prem,exp = (float(x[m].sum()) for x in (p,g,b,expenses))
            profit = prem-exp-paid
            margin = profit/prem
            base = ref.setdefault(name,(profit,margin,prem/size,paid/size))
            row = dict(seed=seed,scenario=case,group=name,deductible=d,policies=size,
                       claims=n[m].sum(),gross=gross,paid=paid,retained=r[m].sum(),
                       premium=prem,expenses=exp,profit=profit,loss_ratio=paid/prem,
                       combined_ratio=(paid+exp)/prem,margin=margin,paid_mean=paid/size,
                       offered=prem/size,required=(paid/size+a["fixed"])/(1-a["variable"]-a["target"]),
                       saving=base[2]-prem/size,extra_retention=base[3]-paid/size,
                       ler=1-u[m].sum()/gross if gross else np.nan,
                       profit_change=profit-base[0],margin_change_pp=100*(margin-base[1]))
            for tag,mask in (("",m),("claimant_",m & (n>0))):
                cost = b[mask]+r[mask]
                row[tag+"count"] = len(cost)
                row[tag+"mean_cost"] = cost.mean() if len(cost) else np.nan
                row[tag+"p95_cost"] = np.quantile(cost,.95) if len(cost) else np.nan
                for k in ("reserve","large"):
                    row[tag+"over_"+k] = (r[mask]>a[k]).mean() if len(cost) else np.nan
            if abs(gross-paid-row["retained"])>.005:
                raise ArithmeticError("Group reconciliation failed")
            rows.append(row)
        if detail is not None:
            detail.append(pd.DataFrame(dict(household=np.arange(1,len(n)+1),
                group=np.where(high,"Elevated","Standard"),deductible=d,claims=n,
                gross=g,paid=p,retained=r,uncapped=u,premium=b,expenses=expenses,
                profit=b-expenses-p,customer_cost=b+r)))
    return rows


def run(out):
    out.mkdir(parents=True,exist_ok=False)
    a = config()
    rows, detail = [], []
    for seed in range(a["seed"],a["seed"]+a["runs"]):
        book = generate(a,seed,a["share"])
        rows += evaluate(a,book,seed,CASES[0],detail if seed==a["seed"] else None)
        rows += evaluate(a,book,seed,CASES[1])
        rows += evaluate(a,generate(a,seed,a["mix"]),seed,CASES[2])
    df = pd.DataFrame(rows)
    policy = pd.concat(detail,ignore_index=True)
    if policy.duplicated(["household","deductible"]).any() or len(policy)!=3*a["policies"]:
        raise ValueError("Missing or repeated policy options")
    grouped = df.groupby(["scenario","group","deductible"],sort=False)
    summary = grouped[["profit","margin","required","offered","loss_ratio","combined_ratio",
                       "mean_cost","over_reserve","over_large","paid_mean","ler","p95_cost",
                       "margin_change_pp","profit_change","saving","extra_retention"]].mean()
    for k in ("profit","margin","margin_change_pp","profit_change"):
        for q in (.05,.95):
            summary[f"{k}_p{int(q*100):02d}"] = grouped[k].quantile(q)
    summary["share_below_target"] = grouped.margin.apply(lambda x:(x<a["target"]).mean())
    summary = summary.reset_index()
    for name,table in (("policy_results",policy),("runs",df),("sensitivity",summary),
                       ("options",df[(df.seed==a["seed"]) & (df.scenario=="Base")])):
        table.to_csv(out/(name+".csv"),index=False,float_format="%.10f" if name!="policy_results" else "%.2f")
    for f in ("assumptions.csv","portfolio.csv"):
        shutil.copy(ROOT/f,out/f)
    print(f"{len(policy):,} policy options | {len(df):,} group results | {a['runs']} seeds | 3 scenarios")
    print(summary.loc[summary.group=="All",["scenario","deductible","margin","margin_p05","margin_p95","required","offered","mean_cost","over_reserve"]].round(4).to_string(index=False))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,required=True)
    run(parser.parse_args().out)
