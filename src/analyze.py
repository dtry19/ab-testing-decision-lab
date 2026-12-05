"""Retrospective analysis of the randomized three-arm Hillstrom email test."""
from pathlib import Path
import os
ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.cache/matplotlib'))
import json
import math
import sqlite3
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from fetch_data import fetch

CONTROL='No E-Mail'
ARMS=['Mens E-Mail','Womens E-Mail']


def contrast(a,b,alpha=.05):
    """Unpooled CI and pooled two-sided score-test p-value for a risk difference."""
    a,b=np.asarray(a,float),np.asarray(b,float)
    diff=a.mean()-b.mean()
    se=np.sqrt(a.mean()*(1-a.mean())/len(a)+b.mean()*(1-b.mean())/len(b))
    pooled=(a.sum()+b.sum())/(len(a)+len(b))
    null_se=np.sqrt(pooled*(1-pooled)*(1/len(a)+1/len(b)))
    p=2*stats.norm.sf(abs(diff/null_se)) if null_se else 1.0
    z=stats.norm.ppf(1-alpha/2)
    return dict(difference=float(diff),lower=float(diff-z*se),upper=float(diff+z*se),p_value=float(p))


def adjusted_spend(df,arm):
    # Lin-style regression adjustment: centered pre-treatment covariate and
    # treatment interaction, with HC3 heteroskedasticity-robust uncertainty.
    d=df[df.segment.isin([arm,CONTROL])].copy()
    t=(d.segment==arm).astype(float).to_numpy()
    x=np.log1p(d.history.to_numpy())
    x=x-x.mean()
    model=sm.OLS(d.spend.to_numpy(),np.column_stack([np.ones(len(t)),t,x,t*x])).fit(cov_type='HC3')
    interval=model.conf_int()[1]
    return dict(arm=arm,adjusted_spend_difference=float(model.params[1]),
                lower95=float(interval[0]),upper95=float(interval[1]))


def peeking_simulation(seed=19,replications=4000):
    """Synthetic null simulation; separate from the historical experiment."""
    rng=np.random.default_rng(seed)
    a=rng.binomial(200,.05,size=(replications,30)).cumsum(axis=1)
    b=rng.binomial(200,.05,size=(replications,30)).cumsum(axis=1)
    n=np.arange(1,31)*200
    pooled=(a+b)/(2*n)
    z=(a/n-b/n)/np.sqrt(pooled*(1-pooled)*2/n)
    significant=np.abs(z)>stats.norm.ppf(.975)
    return dict(replications=replications,days=30,users_per_arm_day=200,null_probability=.05,
                fixed_end_false_positive_rate=float(significant[:,-1].mean()),
                any_day_false_positive_rate=float(significant.any(axis=1).mean()))


def main():
    fetch(); out=ROOT/'reports'
    df=pd.read_csv(ROOT/'data/raw/hillstrom.csv')
    assert len(df)==64000 and not df.isna().any().any()
    assert set(df.segment)==set(ARMS+[CONTROL])
    for c in ['conversion','visit','mens','womens','newbie']: assert df[c].isin([0,1]).all()
    assert (df.spend>=0).all() and (df.history>=0).all()
    assert (df.visit>=df.conversion).all()
    counts=df.segment.value_counts().sort_index()
    srm=stats.chisquare(counts.to_numpy()) # publisher describes 1:1:1 randomization
    rows=[]
    for arm in ARMS:
        a,b=df[df.segment==arm],df[df.segment==CONTROL]
        # Bonferroni simultaneous intervals for two primary comparisons.
        r=contrast(a.conversion,b.conversion,alpha=.05/2)
        rows.append(dict(arm=arm,treatment_n=len(a),control_n=len(b),
                         treatment_conversion=a.conversion.mean(),control_conversion=b.conversion.mean(),
                         relative_lift=a.conversion.mean()/b.conversion.mean()-1,**r))
    primary=pd.DataFrame(rows)
    primary['holm_p_value']=multipletests(primary.p_value,method='holm')[1]
    primary['exceeds_0_2pp_practical_threshold']=primary.lower>.002
    primary.to_csv(out/'primary_results.csv',index=False)
    # Secondary outcomes are pointwise/descriptive, not additional launch criteria.
    secondary=[]
    for arm in ARMS:
        for outcome in ['visit','spend']:
            a=df.loc[df.segment==arm,outcome]; b=df.loc[df.segment==CONTROL,outcome]
            se=np.sqrt(a.var(ddof=1)/len(a)+b.var(ddof=1)/len(b))
            diff=float(a.mean()-b.mean())
            secondary.append(dict(arm=arm,outcome=outcome,difference=diff,lower95=diff-1.96*se,upper95=diff+1.96*se))
    pd.DataFrame(secondary).to_csv(out/'secondary_results.csv',index=False)
    pd.DataFrame([adjusted_spend(df,a) for a in ARMS]).to_csv(out/'adjusted_spend.csv',index=False)
    balance=[]
    for arm in ARMS:
        for cov in ['recency','history','mens','womens','newbie']:
            a=df.loc[df.segment==arm,cov]; b=df.loc[df.segment==CONTROL,cov]
            sd=np.sqrt((a.var(ddof=1)+b.var(ddof=1))/2)
            balance.append(dict(arm=arm,covariate=cov,smd=(a.mean()-b.mean())/sd))
    pd.DataFrame(balance).to_csv(out/'covariate_balance.csv',index=False)
    # Explicit prospective assumptions, not an observed/post-hoc power claim.
    per_arm=math.ceil(NormalIndPower().solve_power(effect_size=abs(proportion_effectsize(.012,.01)),
                                                 alpha=.025,power=.8,ratio=1,alternative='two-sided'))
    sim=peeking_simulation()
    summary=dict(rows=len(df),arm_counts={k:int(v) for k,v in counts.items()},srm_p_value=float(srm.pvalue),
                 planning_baseline=.01,planning_absolute_mde=.002,planning_per_arm=per_arm,
                 planning_total_three_arms=3*per_arm,planning_power=.8,
                 max_abs_covariate_smd=float(pd.DataFrame(balance).smd.abs().max()),peeking_simulation=sim)
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    with sqlite3.connect(out/'experiment.sqlite') as db:
        df.to_sql('experiment',db,index=False,if_exists='replace')
        db.executescript((ROOT/'sql/experiment.sql').read_text())
        pd.read_sql('SELECT * FROM arm_metrics',db).to_csv(out/'arm_metrics.csv',index=False)
        sql_counts=pd.read_sql('SELECT SUM(users) AS n FROM arm_metrics',db).n.iloc[0]
        assert sql_counts==len(df)
    fig,ax=plt.subplots(figsize=(8,3.5))
    for i,r in primary.iterrows():
        ax.errorbar(r.difference*100,i,xerr=np.array([[r.difference-r.lower],[r.upper-r.difference]])*100,
                    fmt='o',color='#2c7a7b',capsize=5)
    ax.axvline(0,color='gray',ls='--');ax.axvline(.2,color='#c05621',ls=':',label='Illustrative practical threshold')
    ax.set(yticks=range(2),yticklabels=ARMS,xlabel='Conversion lift (percentage points)',
           title='Email versus no email: 95% familywise intervals')
    ax.legend(fontsize=8);fig.tight_layout();fig.savefig(out/'experiment.png',dpi=160);plt.close(fig)
    findings='\n'.join(f"- {r.arm}: {r.difference*100:.3f} percentage-point conversion lift; familywise interval [{r.lower*100:.3f}, {r.upper*100:.3f}]; Holm p={r.holm_p_value:.4g}." for _,r in primary.iterrows())
    (out/'decision_memo.md').write_text(f'''# Experiment decision memo

**Decision:** Both campaigns improve conversion relative to no email under the implemented multiplicity-adjusted analysis. Do not choose a winner between campaigns from these control contrasts. Validate margin and contact costs before recommending a profitable rollout; the Mens E-Mail lower bound exceeds the illustrative +0.2 percentage-point hurdle, while the Womens E-Mail lower bound does not. This is a comparison with the hurdle, not evidence of a head-to-head creative winner.

## Evidence

{findings}

Sample-ratio-mismatch p={srm.pvalue:.3f} for the three arms versus 1:1:1; maximum absolute pre-treatment standardized difference across the audited numeric features is {summary['max_abs_covariate_smd']:.3f}. These checks did not establish perfect implementation: no assignment logs, user identifiers or exposure timestamps are available.

## Measurement and inference

The unit is the released customer record. Primary metric is conversion within the publisher's two-week follow-up; compare each email with no email using intent-to-treat assignment. A pooled two-proportion z test supplies each two-sided p-value; Holm adjusts the two primary tests. Unpooled normal risk-difference intervals use Bonferroni 97.5% individual coverage for at least approximate 95% familywise coverage. Intervals and Holm tests need not invert one another exactly. Large counts support normal approximation.

Visits and spend/customer are secondary, with unadjusted descriptive intervals and no confirmatory launch claim. A separate Lin-style spend regression centers log1p(previous-year spend), includes treatment and interaction terms, and uses HC3 errors. Prior spend is a covariate, not a same-window repeat outcome; this is regression adjustment, without a promised variance reduction. Spend is revenue, not profit. No unsubscribe, latency, retention or content-quality guardrails are present. These would be necessary for a product experiment.

## Planning the next experiment

An illustrative future design assumes 1% baseline conversion, 0.2 percentage-point absolute MDE (20% relative), 80% power per comparison and conservative two-sided alpha=.025. It requires about {per_arm:,} users per arm ({3*per_arm:,} total for three equal arms). This is a normal-approximation planning calculation, not observed power or a statement about the historical design. Power for simultaneously detecting both effects is not guaranteed to be 80%. Estimate traffic and enforce a fixed horizon covering the full follow-up before launching; no calendar duration can be inferred here.

A separate seeded synthetic null simulation gives {sim['fixed_end_false_positive_rate']:.1%} false positives at a fixed day-30 readout versus {sim['any_day_false_positive_rate']:.1%} when declaring success at any daily p<.05. It illustrates repeated-peeking risk, not results from the real experiment. A production team should fix the horizon or use a valid sequential design.

## Limits

This is a retrospective analysis plan written after the public dataset existed, not a preregistration. Random assignment is described by the publisher and cannot be independently reconstructed. Do not remove apparently duplicate rows without identifiers: distinct customers can have identical released attributes. Exploratory segments would require held-out confirmation. The dataset concerns a 2008 retail campaign; TikTok retention, recommendation metrics, network effects and modern email performance do not follow from it.
''')
    print(json.dumps(summary,indent=2))

if __name__=='__main__':
    main()
