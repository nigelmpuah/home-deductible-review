"""Independent expected values for the fixed ten-household portfolio."""
import unittest
from src.contracts import calculate, cents, settle
from src.check_contracts import check, inputs


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.hh, self.claims, self.spec = inputs()
        self.detail, self.annual = calculate(self.hh, self.claims, self.spec)

    def test_two_claims_apply_two_deductibles(self):
        rows = [r for r in self.annual if r[0] == "H02" and r[2] == 50000]
        self.assertEqual(rows, [("H02", "standard", 50000, 2, 230000, 150000, 80000)])

    def test_claim_free_households_survive(self):
        self.assertEqual(len(self.hh), 10)
        self.assertEqual(len(self.claims), 10)
        self.assertEqual((len(self.detail), len(self.annual)), (30, 30))
        empty = [r for r in self.annual if r[3] == 0]
        self.assertEqual(len(empty), 6)
        self.assertEqual({r[0] for r in empty}, {"H01", "H07"})
        self.assertTrue(all(r[4:] == (0, 0, 0) for r in empty))

    def test_payment_boundaries(self):
        cap = cents("100000")
        for d in (50000, 100000, 250000):
            for loss, expected in ((d-1,0),(d,0),(d+1,1),(d+cap,cap),(d+cap+1,cap)):
                self.assertEqual(settle(loss,d,cap), (expected,loss-expected))
        self.assertEqual(settle(15000000,50000,cap), (10000000,5000000))

    def test_each_claim_and_annual_totals(self):
        # Expected per-claim insurer payments, ordered C01 through C10 in cents.
        expected = {
            50000: [0,150000,0,50000,200000,1,10000000,10000000,350000,10000000],
            100000: [0,100000,0,0,150000,0,10000000,9950000,300000,10000000],
            250000: [0,0,0,0,0,0,10000000,9800000,150000,10000000],
        }
        for d, values in expected.items():
            actual = sorted((r[0],r[4]) for r in self.detail if r[2]==d)
            self.assertEqual(actual, [(f"C{i:02d}", v) for i,v in enumerate(values,1)])
        self.assertEqual(check(self.hh,self.claims,self.detail,self.annual), [
            (50000,36380002,30750001,5630001,0),
            (100000,36380002,30500000,5880002,0),
            (250000,36380002,29950000,6430002,0)])

    def test_higher_deductible_cannot_increase_payment(self):
        for c in self.claims:
            rows = sorted((r[2],r[4]) for r in self.detail if r[0]==c["claim_id"])
            self.assertEqual(len(rows), 3)
            self.assertGreaterEqual(rows[0][1], rows[1][1])
            self.assertGreaterEqual(rows[1][1], rows[2][1])

    def test_invalid_amounts(self):
        for bad in ("-0.01", "", "not money", "NaN", "Infinity", "10.001"):
            with self.assertRaises(ValueError):
                cents(bad)

    def test_orphan_and_duplicate_claims(self):
        for extra in (self.claims[0], dict(self.claims[0],claim_id="C11",household_id="unknown")):
            with self.assertRaises(ValueError):
                calculate(self.hh,self.claims+[extra],self.spec)


if __name__ == "__main__":
    unittest.main()
