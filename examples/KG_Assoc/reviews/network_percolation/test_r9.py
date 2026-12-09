"""R9 synthetic CPU tests. No production data are read."""
from collections import Counter
import csv
from pathlib import Path
import struct
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from theory import cm, finite_components, flory, heterogeneous

HERE = Path(__file__).resolve().parent


class Theory(unittest.TestCase):
    def test_fixed_points(self):
        for p,status in [(0,'no_edges'),(.2,'subcritical'),(.5,'critical')]:
            result=flory(3,p)
            self.assertEqual((result.u,result.giant,result.status),(1,0,status))
        result=flory(3,.75)
        self.assertAlmostEqual(result.u,1/3)
        self.assertAlmostEqual(result.giant,26/27)
        self.assertEqual(flory(4,1).giant,1)
        self.assertEqual(cm([10,0,0]).status,'no_edges')
        self.assertEqual(cm([3,0,7]).status,'deterministic_one_child')
        self.assertEqual(heterogeneous([9,0,0],0)[0],0)
        with self.assertRaises(ValueError):
            heterogeneous([9,0,0],1)

    def test_finite_distribution(self):
        distributions=[[0,1,0,0],[1,0,0,0],[0,0,0,1],[0,.5,0,.5],[1,0,2,0]]
        star,number,mass,density=finite_components(distributions,[cm(d) for d in distributions],40)
        np.testing.assert_array_equal(star[0,:3],[0,1,0])
        np.testing.assert_array_equal(number[0,:3],[0,.5,0])
        self.assertEqual((star[1,0],mass[2],density[0]),(1,0,.5))
        self.assertTrue(np.all(np.isnan(star[-1])))
        self.assertLessEqual(star[3].sum(),mass[3]+1e-12)
        self.assertLessEqual(number[3].sum(),density[3]+1e-12)


class Integration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.work=tempfile.TemporaryDirectory()
        where=Path(cls.work.name)
        cls.addClassCleanup(cls.work.cleanup)
        cls.scanner=where/'scanner'
        native=where/'tests'
        for source,binary in [('scan.cpp',cls.scanner),('tests.cpp',native)]:
            subprocess.run(['g++','-std=c++17','-O2',str(HERE/source),'-o',str(binary),'-lz'],
                           check=True)
        subprocess.run([native],check=True)
        cls.where=where

    def fixture(self,name,malformed=None):
        output=self.where/name
        output.mkdir()
        bead=output/'beads.bin'
        topology=output/'topology'
        # Three f=3 one-segment stars, one of them crosses the primary-cell boundary.
        stars=[[(4.8,0,0),(-4.8,0,0),(4.8,.7,0),(4.8,0,.7)],
               [(-4.1,0,0),(-4.4,0,0),(-4.1,.7,0),(-4.1,0,.7)],
               [(0,3,0),(0,3.6,0),(0,3,.6),(.6,3,0)]]
        flat=[point for group in stars for point in group]
        with bead.open('wb') as stream:
            stream.write(struct.pack('<16sIQQ6d',b'KG_BEADS_BIN_V2',2,12,9,*([-5,5]*3)))
            for row in range(12):
                stream.write(struct.pack('<iii',row+1,row//4+1,1 if row%4==0 else 2))
            for star in range(3):
                for tip in (2,3,4):
                    stream.write(struct.pack('<ii',4*star+1,4*star+tip))
            for t in (100000,200000):
                stream.write(struct.pack('<Iqd',0x4652414d,t+(malformed=='bead_step'),t*.01))
                for point in flat:
                    stream.write(struct.pack('<3f',*point))
        with topology.open('w') as stream:
            stream.write('# FRAME step time active_pairs; pairs: atom_i atom_j molecule_i molecule_j\n')
            for n in range(1,21):
                stream.write(f'FRAME {10000*n} {100*n} 1\n')
                stream.write('2 6 1 1\n' if malformed=='molecule' and n==10 else '2 6 1 2\n')
        if malformed=='truncated':
            with bead.open('r+b') as stream:
                stream.truncate(bead.stat().st_size-1)
        args=[self.scanner,bead,topology,0,200000,3,3,4,8,200,2,1,.05,972,1]
        run=subprocess.run(list(map(str,args)),cwd=output,text=True,capture_output=True)
        return run,output

    def test_aligned_output(self):
        import gzip

        result,path=self.fixture('valid')
        self.assertEqual(result.returncode,0,result.stderr)
        with (path/'snapshots.csv').open() as stream:
            records=list(csv.DictReader(stream))
        self.assertEqual([int(r['step']) for r in records],[100000,200000])
        self.assertTrue(all(int(r['wrap_any'])==0 and int(r['inter'])==1 for r in records))
        with gzip.open(path/'lattice.csv.gz','rt') as stream:
            lattice=list(csv.DictReader(stream))
        self.assertEqual([(r['kind'],r['nx']) for r in lattice],[('inter','1')]*2)

        from results import analyze_history

        key=('fixture','r001')
        previous=({key:dict(retained_frames=500,intrastar_bonds=0,inter_bonds=1,
                           simple_edges=1,largest_fraction=2/3)},
                  {(*key,'degree'):Counter({0:500,1:1000}),
                   (*key,'intrastar_bonds'):Counter({0:1500})},
                  {key:dict(largest_fraction=2/3)},{key:dict(largest_fraction=2/3)})
        job=dict(system=key[0],replica=key[1],stars=3,f=3,start=0,end=200000,matched_frames=2)
        with patch('results.references',return_value=previous):
            analyze_history(path,job,16)
        with (path/'predictions.csv').open() as stream:
            summary=list(csv.DictReader(stream))
        self.assertEqual(len(summary),15)
        self.assertTrue(all(float(r['predicted_giant'])==0 for r in summary if r['model']=='CM'))

    def test_bad_joins(self):
        for mode,diagnostic in [('bead_step','frame step/time'),('molecule','atom/molecule'),
                                ('truncated','truncated')]:
            result,_=self.fixture(mode,mode)
            self.assertNotEqual(result.returncode,0)
            self.assertIn(diagnostic,result.stderr)


if __name__=='__main__':
    unittest.main()
