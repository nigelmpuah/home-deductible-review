import math
import unittest
import numpy as np
from src.simulate import config, generate, contracts, evaluate, CASES
from src.contracts import settle


class SimulationTests(unittest.TestCase):
    def setUp(self):
        self.a = config()
        self.book = generate(self.a,42,self.a["share"])

    def test_reproducible(self):
        for x,y in zip(self.book,generate(self.a,42,self.a["share"])):
            np.testing.assert_array_equal(x,y)

    def test_independent_payment_replay(self):
        # Compare the NumPy calculation to the independent per-claim settlement function.
        _,count,ix,x = self.book
        for factor in (1,1.2):
            for d,g,p,r,u,b in contracts(self.a,self.book,factor):
                expected = np.zeros(len(count),dtype="int64")
                for i,amount in zip(ix,x):
                    expected[i]+=settle(round(float(amount)*factor*100),d*100,10000000)[0]
                np.testing.assert_array_equal(expected,np.rint(100*p))
                np.testing.assert_allclose(g,p+r,atol=1e-8)
                self.assertTrue((p[count==0]==0).all())

    def test_price_edit(self):
        a = dict(self.a,discount_middle=.10)
        x,y = (evaluate(cfg,self.book,42,CASES[0]) for cfg in (self.a,a))
        for old,new in zip(x,y):
            self.assertEqual(old["paid"],new["paid"])
            delta = new["premium"]-old["premium"]
            self.assertAlmostEqual(new["profit"]-old["profit"],.85*delta)
            self.assertAlmostEqual(new["mean_cost"]-old["mean_cost"],delta/old["policies"])
            self.assertEqual(delta<0,old["deductible"]==1000)

    def test_cap_and_claim_free(self):
        book = (np.array([True,False]),np.array([2,0]),np.array([0,0]),np.array([150000.,4000.]))
        _,_,paid,retained,uncapped,_=next(contracts(self.a,book))
        self.assertEqual(paid.tolist(),[103500.,0.])
        self.assertEqual(retained.tolist(),[50500.,0.])
        self.assertEqual(uncapped[0],153000.)

    def test_all_zero_book(self):
        empty=(np.array([True,False]),np.array([0,0]),np.array([],int),np.array([]))
        for rec in evaluate(self.a,empty,42,CASES[0]):
            self.assertTrue(math.isnan(rec["ler"]))
            self.assertTrue(math.isnan(rec["claimant_p95_cost"]))
            self.assertEqual(rec["over_reserve"],0)

    def test_bad_loss(self):
        with self.assertRaises(ValueError):
            list(contracts(self.a,(*self.book[:3],np.array([np.nan]))))


if __name__=="__main__":
    unittest.main()
