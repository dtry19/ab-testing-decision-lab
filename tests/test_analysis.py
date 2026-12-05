from pathlib import Path
import sys
import unittest
import numpy as np
from statsmodels.stats.multitest import multipletests
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from analyze import contrast,peeking_simulation

class ExperimentTests(unittest.TestCase):
    def test_identical_arms_are_null(self):
        a=np.tile([0,0,0,1],100);r=contrast(a,a)
        self.assertEqual(r['difference'],0);self.assertEqual(r['p_value'],1)
    def test_reversing_arms_reverses_effect_and_interval(self):
        a=np.tile([0,1],100);b=np.tile([0,0,0,1],50)
        x,y=contrast(a,b),contrast(b,a)
        self.assertAlmostEqual(x['difference'],-y['difference']);self.assertAlmostEqual(x['lower'],-y['upper'])
        self.assertAlmostEqual(x['p_value'],y['p_value'])
    def test_familywise_interval_is_wider(self):
        a=np.tile([0,1],100);b=np.tile([0,0,0,1],50)
        self.assertLess(contrast(a,b,.025)['lower'],contrast(a,b,.05)['lower'])
    def test_holm_known_two_test_case(self):
        np.testing.assert_allclose(multipletests([.01,.04],method='holm')[1],[.02,.04])
    def test_no_events_is_defined(self):
        self.assertEqual(contrast(np.zeros(50),np.zeros(50))['p_value'],1)
    def test_repeated_peeking_inflates_false_positives(self):
        r=peeking_simulation();self.assertGreater(r['any_day_false_positive_rate'],r['fixed_end_false_positive_rate']+.05)
        self.assertLess(r['fixed_end_false_positive_rate'],.07)
if __name__=='__main__':unittest.main()
