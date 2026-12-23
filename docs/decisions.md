# How the contracts were compared

## Matching claims across deductibles

Each trial represents 10,000 households insured for one year. I generated the claims once, then settled them under each deductible. If I had generated a fresh portfolio for each option, an unusually severe year could have made one discount look less profitable purely by chance.

Seeds 42 through 141 define the 100 trials. Each household has a 30% probability of entering the elevated group. The first portfolio has 6,957 standard and 3,043 elevated risks.

| Assumption | Standard | Elevated |
| --- | ---: | ---: |
| Mean annual claim count | 0.08 | 0.16 |
| Mean claim amount | $5,000 | $8,000 |
| Expected loss before insurance | $400 | $1,280 |
| Base annual premium | $850 | $1,950 |

Claim counts follow a Poisson distribution. Individual losses follow a lognormal distribution with a log standard deviation of 1. The log location equals the natural log of the arithmetic mean less half the log variance. The two groups differ in both frequency and severity.

## Settlement and pricing

Each claim is rounded to cents. The insurer pays the portion above the deductible up to $100,000 per occurrence. The household pays the remainder. For example, two claims of $300 and $2,000 at a $500 deductible leave the household with $800 of loss. Applying one deductible to the year's combined losses would understate that amount by $300.

The three annual discounts are 0%, 8% and 18% at $500, $1,000 and $2,500 respectively. Expenses equal $80 per policy plus 15% of premium. Underwriting margin is profit after claims and expenses divided by premium. To earn 5%, the required premium equals mean paid loss plus $80, divided by 0.80.

The loss elimination ratio isolates the deductible. It measures the share of gross loss removed before the payment cap applies. It is undefined when total loss is zero. The savings test counts annual retained losses strictly above each balance. Premium is budgeted separately.

## Uncertainty and sensitivity

I calculated ratios from total dollars within each group and trial. Each trial receives equal weight in the reported averages. The paired changes compare each option with $500 within the same trial. The middle 90% spans the 5th and 95th percentiles of those changes.

The severity scenario scales each gross loss by 1.2 before settlement. The mix scenario regenerates the portfolio with a 45% probability of elevated risk. Each scenario keeps premiums fixed. Neither includes claim inflation over multiple years, catastrophe clustering, behavioral responses or changes in demand.

The [verification results](verification.txt) compare simulated payments with an independent calculation. For a claim amount X, deductible d and payment cap c, the expected payment is E[(X − d)⁺] − E[(X − d − c)⁺]. Multiplying by annual frequency gives the expected cost per policy. The largest relative difference across the six comparisons was 0.39%.
