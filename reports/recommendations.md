# Deductible pricing review

Synthetic home insurance portfolio · Annual amounts in USD

## Pricing decision

Keep the $500 option and review the discount on the $1,000 deductible for elevated risks. The $500 contract generated the most underwriting profit across 100 simulated portfolios. The $2,500 contract earned a higher margin on a smaller premium base.

| Deductible | Mean claims paid | Mean expenses | Mean profit | Loss ratio | Combined ratio | Middle 90% of margins |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| $500 | $6.111m | $2.570m | $3.117m | 51.80% | 73.58% | 21.30–31.61% |
| $1,000 | $5.622m | $2.428m | $2.804m | 51.80% | 74.17% | 20.35–31.36% |
| $2,500 | $4.414m | $2.251m | $3.009m | 45.62% | 68.89% | 25.18–36.70% |

On the same claims, moving from $500 to $1,000 reduced the average underwriting margin by 0.59 percentage points. The middle 90% of paired changes ran from −0.94 to −0.24 points. Moving from $500 to $2,500 raised it by 4.68 points, with a range of 3.87 to 5.53 points.

### A weak spot in the middle option

I tested two changes separately. Raising the elevated-risk share from 30% to 45% reduced portfolio margins to 24.30%, 23.46% and 28.50% in ascending deductible order. Increasing each claim by 20% put more pressure on the book. Margins fell to 15.35%, 13.88% and 18.46%.

The aggregate result masks a shortfall in the elevated-risk group. The table compares the annual price offered to this group with the price needed for a 5% margin.

| Deductible | Offered | Required at base losses | Required at 20% higher losses | Stressed margin | Trials below target under stress |
| ---: | ---: | ---: | ---: | ---: | ---: |
| $500 | $1,950 | $1,595.99 | $1,909.28 | 6.67% | 41 of 100 |
| $1,000 | $1,794 | $1,499.19 | $1,811.46 | 4.22% | 51 of 100 |
| $2,500 | $1,599 | $1,245.39 | $1,546.44 | 7.63% | 39 of 100 |

For the middle contract, average stressed claim payments were $1,369.16 per policy. After the $80 fixed expense, 15% variable expense and 5% target margin, the annual price falls short by $17.46. A 7% discount off $1,950 would charge $1,813.50 and earn about 5.09% on average. This proposal applies only to elevated risks. The workbook's discount input changes both groups.

## Household decision

With a **$1,000 emergency fund**, the $500 deductible leaves more room for a second claim. Moving to $1,000 saves $68 a year for a standard household or $156 for an elevated-risk household. In return, a single large loss can cost another $500 out of pocket.

With **$5,000 available**, I would favor $1,000. Moving up to $2,500 saves another $85 or $195 in premium but exposes the household to an extra $1,500 on a large claim.

The cost difference between those last two options is small. The $1,000 contract cost less in 72 of 100 portfolios. Its advantage ranged from a $4.15 loss to a $9.34 saving per household across the middle 90% of trials.

| Deductible | Mean loss retained | Annual cost at 95th percentile | Mean cost in years with a claim | 95th percentile in years with a claim | Retained loss above $5,000 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| $500 | $53.73 | $1,950.00 | $1,895.35 | $2,455.23 | 0.0057% |
| $1,000 | $102.61 | $1,832.61 | $2,286.26 | $2,803.88 | 0.0057% |
| $2,500 | $223.44 | $3,197.00 | $3,384.23 | $4,492.35 | 0.0260% |

Annual cost includes the premium. Emergency fund comparisons count only losses the household pays. Claim years include losses below the deductible. Each percentile is calculated within a portfolio and then averaged across trials.

Multiple claims or a loss above the $100,000 insurer payment cap can exhaust either fund. A storm that damages many homes at once could also produce much worse underwriting results than these independent simulations suggest.

[Scenario data](study/sensitivity.csv) · [Method and assumptions](../docs/decisions.md)
