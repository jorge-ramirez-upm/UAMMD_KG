"""Focused CPU tests. Run manually on titan."""
import unittest

import numpy as np

from memory import confidence, count_quantile, fold, group_counts, resample, weights


class MemoryTest(unittest.TestCase):
    def test_signed_interpolation_and_unknown_tail(self):
        result = fold(np.array([0,1,3,10]),np.array([2,3,1,2]),
                      np.array([0,2,4]),np.array([1.,0.,-.5]),2.,4.)
        self.assertAlmostEqual(result['memory'],3.25/6)
        self.assertAlmostEqual(result['coverage'],6/8)
        self.assertAlmostEqual(result['lower'],1.25/8)
        self.assertAlmostEqual(result['upper'],5.25/8)
        self.assertAlmostEqual(result['p_after_tau'],3/8)
        self.assertAlmostEqual(result['subgrid_fraction'],3/8)
        self.assertEqual(result['event_median'],1)

    def test_censoring_and_absent_categories(self):
        groups = group_counts(np.array([[2,1,0,1,90],[0,2,0,0,90]]))
        np.testing.assert_array_equal(groups['all'],[4,2])
        np.testing.assert_array_equal(groups['different_partner'],[2,2])
        np.testing.assert_array_equal(groups['intrastar_different_sticker'],[1,0])
        self.assertTrue(np.isnan(count_quantile(np.array([0,1]),groups['different_star'],.5)))
        result = fold(np.array([100]),np.array([2]),np.array([0,1]),np.array([1,0]),None,1)
        self.assertTrue(np.isnan(result['memory']))
        self.assertEqual((result['lower'],result['upper']),(-1,1))

    def test_two_independent_replica_dimensions(self):
        hd,bd,*_ = weights()
        values = np.arange(9.).reshape(3,3)
        expected = np.array([values[np.ix_(np.repeat(np.arange(3),h),
                                np.repeat(np.arange(3),b))].mean() for h,b in zip(hd[:20],bd[:20])])
        np.testing.assert_allclose(resample(values,hd[:20],bd[:20]),expected)
        lo,hi = confidence(resample(values,hd,bd))
        self.assertLess(lo,4)
        self.assertGreater(hi,4)


if __name__=='__main__':
    unittest.main()
