"""Small CPU-only numerical and publication tests for the manual workflow."""
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import numpy as np

from inputs import HERE, reference_lookup
from run import write_csv
from scaling import collapse, interpolate_log_time, msd_frames, normalized, stats, threshold
from scattering import gaussian, r5_status, support_match


class Scaling(unittest.TestCase):
    def test_signed_lag_interpolation_and_absolute_threshold(self):
        y = interpolate_log_time([1, 100], [.5, -.25], [10])[0]
        self.assertAlmostEqual(y, .125)
        self.assertAlmostEqual(interpolate_log_time([1, 100], [.5, -.25], [100])[0], -.25)
        with self.assertRaises(ValueError):
            interpolate_log_time([1, 100], [.5, -.25], [101])
        self.assertAlmostEqual(threshold([10, 102.4, 200], [.8, .03, -.01]), 151.2)
        self.assertIsNone(threshold([10, 102.4, 200], [.8, -.03, -.01]))

    def test_signed_superposition_and_support(self):
        t = np.geomspace(1, 40000, 501)
        y = np.exp(-t/300) - .18
        ref = (t, y)
        target = (t*3, y/2)
        result = collapse(ref, target, (100, 2000), optimize=True, vertical=True)
        self.assertAlmostEqual(result['shift'], 3, places=5)
        self.assertAlmostEqual(result['vertical_factor'], 2, places=5)
        self.assertLess(result['nrmse'], 1e-6)
        self.assertGreater(result['negative_fraction'], 0)
        self.assertEqual(collapse(ref, target, (100, 2000), 100.)['status'],
                         'outside_measured_window')

    def test_replica_stats_and_density_units(self):
        result = stats([1, 2, 3])
        self.assertEqual((result['n'], result['mean'], result['sd']), (3, 2, 1))
        self.assertAlmostEqual(result['ci_high'], 2+4.30265272975/math.sqrt(3))
        self.assertIsNone(stats([None, 2, None])['ci_low'])
        row = dict(n_star=.1, n_inter=.2, kBT=1., tau_bond=10., tau_partner=20.)
        normalized(row, -4., 'eta_test')
        self.assertAlmostEqual(row['eta_test_inter_bond'], -2.)
        self.assertAlmostEqual(row['eta_test_star_partner'], -2.)

    def test_e1_family_join_follows_family_not_replica_label(self):
        systems = {'a': dict(category='associating', geometry='f'),
                   'b': dict(category='nonassociating', geometry='f', system_id='b')}
        histories = {('a','r001'): dict(system_id='a', replica='r001', e1_family='family'),
                     ('b','r002'): dict(system_id='b', replica='r002', e1_family='family')}
        self.assertEqual(reference_lookup(systems, histories)['a','r001']['replica'], 'r002')

    def test_gaussian_frames_sampling_and_resolution(self):
        frames = msd_frames(dict(msd='11', collective_msd='5'))
        self.assertEqual(frames, dict(lab=11, com_subtracted=6))
        self.assertAlmostEqual(gaussian(2, frames['com_subtracted']), math.exp(-4))
        com = dict(com_stride='100', frames='10000', stars='200')
        self.assertTrue(support_match(com, 500, 9995, 200))
        self.assertFalse(support_match(com, 500, 9999, 200))
        self.assertFalse(support_match(com, 501, 9995, 200))
        self.assertEqual(r5_status([100, 1000], [.2, -.1], 70),
                         ('too_fast', None, 100))
        self.assertEqual(r5_status([100, 1000], [.9, .8], None),
                         ('too_slow', 1000, None))


class Output(unittest.TestCase):
    def test_colocated_plot_from_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root/'tables'
            data.mkdir()
            where = root/'figures'/'R10c_scattering'
            where.mkdir(parents=True)
            out = where/'gaussian_residuals.py'
            shutil.copyfile(HERE/'figure.py', out)
            write_csv(data/'gaussian_summary.csv', [
                dict(system_id='F04_N010_RP080_EE08_EA04', source='R5b',
                     frame='lab', q=.333, metric='difference', time=100, mean=-.12)
            ])
            subprocess.run([sys.executable, str(out)], check=True, timeout=60, cwd='/tmp')
            for ext in ('.pdf','.png'):
                self.assertGreater(out.with_suffix(ext).stat().st_size, 0)
