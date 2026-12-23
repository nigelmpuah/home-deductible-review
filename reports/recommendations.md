# Home insurance pricing and household decisions

Synthetic annual policies in USD • 100 books of 10,000 households • 5% target underwriting margin

## For the insurer

Keep the $500 contract available and review the $1,000 discount for elevated risks. The $500 option yields the most underwriting dollars. The $2,500 option has the strongest margin because claims fall faster in percentage terms than premium. Even after allowing for lower variable expenses, the premium reduction outweighs the claim savings by about $108,000 per book.

| Deductible | Mean paid | Mean expenses | Mean profit | Middle 90% of margins | Paired margin change vs $500 | Middle 90% of paired changes |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| $500 | $6.111m | $2.570m | $3.117m | 21.30–31.61% | Reference | — |
| $1,000 | $5.622m | $2.428m | $2.804m | 20.35–31.36% | −0.59 pp | −0.94 to −0.24 pp |
| $2,500 | $4.414m | $2.251m | $3.009m | 25.18–36.70% | +4.68 pp | +3.87 to +5.53 pp |

Each change compares two contracts on the same simulated year. Ranges use the 5th and 95th percentiles of those changes. One pp means one percentage point.

### Check the elevated segment separately

| Deductible | Offered | Required in base case | Required with 20% larger claims | Stressed margin | Stressed books below 5% |
| ---: | ---: | ---: | ---: | ---: | ---: |
| $500 | $1,950 | $1,595.99 | $1,909.28 | 6.67% | 41 of 100 |
| $1,000 | $1,794 | $1,499.19 | $1,811.46 | 4.22% | 51 of 100 |
| $2,500 | $1,599 | $1,245.39 | $1,546.44 | 7.63% | 39 of 100 |

Only the middle option for elevated risks falls below 5% **on average** under this stress. With mean claims of $1,369.16 per policy, the required price is approximately ($1,369.16 + $80) / 0.80, using unrounded claims. If management wants to cover that stress in expectation, a 7% elevated-risk discount gives $1,813.50 and about a 5.09% margin. This is a separate pricing proposal. The workbook discount adjusts both groups. An expected target still allows individual years to miss it.

Separately increasing the elevated share to 45% yields whole-book margins of 24.30%, 23.46% and 28.50% in deductible order. The higher share shifts the portfolio toward contracts with lower margins. A common storm could make many households claim together and widen these ranges. Actual demand, reporting behavior and capital costs would need review before using these prices.

## For a household

**With $1,000 available for emergencies**, favor $500 if keeping enough cash to cover another loss is the priority. The $1,000 contract saves $68 a year for a standard household or $156 for an elevated household, but one sufficiently large claim could consume the whole fund. A $2,500 deductible leaves a potential $1,500 gap on the deductible alone.

**With $5,000 available**, favor $1,000 under these assumptions. It has the lowest mean annual cost in both risk groups. Moving to $2,500 saves another $85 or $195 in premium but raises the amount due on one large claim by $1,500. The mean advantage of $1,000 over $2,500 was small. It was cheaper across the whole book in 72 of 100 runs, with a middle 90% range for savings of −$4.15 to $9.34 per household.

| Deductible | Mean retained | Annual cost P95 | Mean annual cost if a claim occurs | P95 if a claim occurs | Retained > $5,000 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| $500 | $53.73 | $1,950.00 | $1,895.35 | $2,455.23 | 0.0057% |
| $1,000 | $102.61 | $1,832.61 | $2,286.26 | $2,803.88 | 0.0057% |
| $2,500 | $223.44 | $3,197.00 | $3,384.23 | $4,492.35 | 0.0260% |

Annual cost includes premium and losses the household pays. P95 is the 95th percentile within a book, averaged over books. Claimants include households with any ground-up claim, even if the insurer pays zero. The savings test uses annual retained losses alone and counts only amounts strictly above the fund. Multiple claims and losses beyond the insurer's $100,000 payment cap can exhaust even a large fund.
