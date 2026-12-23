# Reproducing the deductible study

Python 3.12.16 was used for the simulation. The inputs are [portfolio.csv](../portfolio.csv) and [assumptions.csv](../assumptions.csv). All policies and claims are synthetic.

## Run from a fresh clone

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python tests/check_example.py
python -m unittest discover -s tests -v
python -m src.check_contracts --out runs/fixture
python -m src.simulate --out runs/review
python -m src.verify runs/review
python -m src.plot runs/review
python -m src.check_workbook model/Home_Deductibles.xlsx runs/review
diff -r reports/contract_checks runs/fixture
diff -r -x tradeoff.png reports/study runs/review
```

Both generators require unused output folders. The last two commands compare regenerated CSVs with the saved results. Text line endings and floating-point precision may vary by platform.

## Interpreting the files

- [Contract checks](../reports/contract_checks/synthetic_conservation.csv) reconcile each settlement in cents on a fixed portfolio of ten households.
- [Policy results](../reports/study/policy_results.csv) contain three alternatives for each of the same 10,000 households. [Options](../reports/study/options.csv) summarizes seed 42. The All row already includes both groups.
- [Runs](../reports/study/runs.csv) contains one row per seed, scenario, group and deductible. [Sensitivity](../reports/study/sensitivity.csv) summarizes those 100 trials per combination.

## Excel reconciliation

The yellow inputs reprice the first portfolio. For example, changing Inputs C12 from 8% to 10% reduces total premium in Summary D27 from $10,899,516 to $10,662,570. Paid losses in E27 remain $5,660,741.11. The Sensitivities tab retains the original prices.

The saved workbook opens directly in Excel. The optional [export script](../src/workbook.mjs) requires the private Node package `@oai/artifact-tool` 2.8.268. Where available, `node src/workbook.mjs runs/review runs/excel` exports the original design. All pricing calculations, CSVs, plots and the workbook reconciliation run with the Python dependencies alone.
