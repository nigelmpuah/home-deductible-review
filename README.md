# Home insurance deductible review

**Which deductible gives a household the best value, and can the insurer afford the discount?** This synthetic pricing study compares three contracts on identical claims. Each of 100 simulated books contains 10,000 one-year policies. All amounts are USD.

**The $1,000 deductible has the lowest average household cost.** Moving up from $500 saves $94.38 in annual premium and shifts $48.88 of expected loss to the household. Moving up again to $2,500 costs an extra $2.85 on average and increases the chance of exhausting a small emergency fund.

[Read the two recommendations](reports/recommendations.md) · [Open the Excel model](model/Home_Deductibles.xlsx) · [Review the assumptions](docs/decisions.md) · [Check the calculations](docs/verification.txt)

## Portfolio results

Each row represents the full book under one contract. Dollar amounts are means per household. Ratios use summed dollars within each book, then average across seeds. The last column increases gross claim sizes 20% before applying contract terms.

| Deductible | Premium | Total household cost | Loss ratio | Combined ratio | Margin | Retained loss > $1,000 | Stressed margin |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| $500 | $1,179.74 | $1,233.47 | 51.80% | 73.58% | 26.42% | 0.028% | 15.35% |
| $1,000 | $1,085.36 | $1,187.97 | 51.80% | 74.17% | 25.83% | 0.578% | 13.88% |
| $2,500 | $967.39 | $1,190.82 | 45.62% | 68.89% | 31.11% | 8.8805% | 18.46% |

![Comparison of premium savings and extra household loss by risk group](reports/study/tradeoff.png)

**Pricing exception.** Under the severity stress, the elevated-risk $1,000 option averages a 4.22% margin. An annual premium of $1,811.46 would cover the modeled 5% target, up $17.46 from $1,794. The portfolio average conceals this gap.

## Try a price change in Excel

Open a copy of the workbook. Yellow cells on Inputs control prices, discounts, expenses and target margin. Check that F15 says Complete. Change C12 from 8% to 10%. Summary D27 should fall from $10,899,516 to $10,662,570. Paid claims in E27 stay at $5,660,741.11. Inspect margin in I27 and standard household cost in Customer F9. Restore 8% afterward.

Summary, PolicyResults and Customer show seed 42. The 30,000 rows represent 10,000 households evaluated three ways. Sensitivities contains fixed 100-seed results at original prices. Rebuild in Python for changes to claims or for new stress results. The workbook opens without code or external links.

## Reproduce the study

Tested in Python 3.12.16. From a fresh clone on macOS or Linux, use a new output directory on every run. The model needs no downloads after dependencies are installed.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python tests/check_example.py
python -m unittest discover -s tests -v
python -m src.run_m1 --out runs/fixture
python -m src.simulate --out runs/review
python -m src.verify runs/review
python -m src.plot runs/review
python -m src.check_workbook model/Home_Deductibles.xlsx runs/review
diff -r reports/milestone_1 runs/fixture
diff -r -x tradeoff.png reports/study runs/review
```

The first test returns $1,500 paid and $800 retained across two losses. Expect 30,000 household-option rows, 2,700 grouped results, and six comparisons with the analytical loss cost. The diff commands print nothing on an exact match. Platform-specific floating point or line endings can affect byte comparisons.

## Find the evidence

- [Ten-household fixture](reports/milestone_1/synthetic_conservation.csv) tests per-claim settlement, multiple claims and claim-free households.
- [Policy results](reports/study/policy_results.csv) and [options](reports/study/options.csv) give seed 42 detail and totals. Each deductible has two group rows plus an All row. Avoid summing those three rows.
- [Runs](reports/study/runs.csv) retains every scenario, seed, group and deductible. [Sensitivity](reports/study/sensitivity.csv) reports averages, paired changes and empirical ranges.
- [Contracts](assumptions.csv) and [portfolio settings](portfolio.csv) specify the inputs. Each run saves both files beside the output.
- [Workbook source](src/workbook.mjs) is optional. It uses the private Node package `@oai/artifact-tool` 2.8.268. In an environment with that dependency, run `node src/workbook.mjs runs/review runs/excel` for the original design. The Python model and workbook checker work independently of this package.

All data are simulated. The model omits catastrophe clustering, customer selection and inflation. It estimates outcomes under fixed assumptions and cannot establish real-world rates or purchase behavior.
