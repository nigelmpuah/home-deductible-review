# Home insurance deductibles and the cost of a claim

Moving from a $500 deductible to $1,000 saved the average household **$94.38 in annual premium**. Households paid an extra $48.88 toward claims, leaving them $45.50 ahead for the year. Raising the deductible again to $2,500 erased $2.85 of that saving.

Those averages hide the cost of a bad year. Among households with a claim, the $2,500 option cost about **$1,098 more** than the $1,000 option, including premium.

[Pricing review](reports/recommendations.md) · [Excel model](model/Home_Deductibles.xlsx) · [Simulation methods](docs/decisions.md)

## What the premium buys

I simulated 100 portfolios of 10,000 households and applied all three contracts to the same claims in each portfolio. This held claim experience constant while the deductible and discount changed. The prices and claims are synthetic. All amounts are in US dollars.

| Deductible per claim | Annual premium | Household cost including claims | Chance of paying over $1,000 toward claims | Insurer margin |
| ---: | ---: | ---: | ---: | ---: |
| $500 | $1,179.74 | $1,233.47 | 0.0279% | 26.42% |
| $1,000 | $1,085.36 | $1,187.97 | 0.5779% | 25.83% |
| $2,500 | $967.39 | $1,190.82 | 8.8805% | 31.11% |

The $1,000 deductible had the lowest average cost in both risk groups. A household with only $1,000 set aside might still prefer $500. One large claim at the middle deductible could use the entire reserve.

![Annual premium savings and extra losses paid by households, relative to a $500 deductible](reports/study/tradeoff.png)

## Where the discount falls short

The $2,500 option earned the highest percentage margin, but the $500 option generated about $108,000 more underwriting profit per portfolio. The larger discount gave up more premium than the insurer saved on claims and expenses.

When I increased each loss by 20%, the $1,000 option still earned a 13.88% margin overall. Among elevated risks it earned **4.22%**, below the 5% target. Reducing the discount for that group from 8% to 7% would cover the target on the stressed average. The [pricing review](reports/recommendations.md) shows how often individual portfolios missed it.

## Supporting analysis

The [workbook](model/Home_Deductibles.xlsx) shows a single portfolio on the Summary and Customer tabs. The Sensitivities tab covers all 100 trials at the original prices. The [scenario results](reports/study/sensitivity.csv) and [individual runs](reports/study/runs.csv) support the figures above.

The [reproduction guide](docs/reproduction.md) covers the Python simulation, independent loss estimates and Excel reconciliation. The study holds buying behavior fixed and omits correlated storm losses. Both could change which contract performs best in a real portfolio.
