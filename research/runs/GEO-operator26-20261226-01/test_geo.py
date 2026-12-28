"""Small synthetic tests. No private inputs."""
from collections import Counter
import unittest
import numpy as np
from geo import (Meta, design, evaluate, groups, metadata_weights, period,
                 permutation_labels, tokenize, windows)
from verify import sparse


class Pilot(unittest.TestCase):
    def setUp(self):
        self.docs = list('abcdef')
        self.meta = {i:Meta('print','L','east' if i in 'ace' else 'west',1501,True)
                     for i in self.docs}
        self.family = groups(self.docs,[['a','b'],['c','d']])
        self.keys = [(i,'ort') for i in self.docs]

    def test_calendar(self):
        self.assertEqual(period('1500'),1451)
        self.assertEqual(period('1501'),1501)
        self.assertEqual(period('1501 - 50'),1501)
        for label in ('1499/1501','1550/49','ca. 1491',''):
            self.assertIsNone(period(label))

    def test_character_and_boundary(self):
        self.assertEqual(tokenize('A\u0308_42,ſchieß\u200den'),['ä','42','schießen'])
        self.assertEqual(list(windows(tokenize('ort a b c d e f'))),[])
        term,guard,neighbors = next(windows(tokenize('a b c Ort d e f')))
        self.assertEqual((term,guard),('ort',('b','c','ort','d','e')))
        self.assertEqual(neighbors,list('abcdef'))

    def test_guard_transitive(self):
        g=groups(self.docs,[['b','d'],['a','d'],['e','f']])
        self.assertEqual(g['b'],g['a'])
        self.assertNotEqual(g['a'],g['c'])

    def test_group_weights_and_blocking(self):
        base=design(self.keys,self.meta,self.family,False)
        np.testing.assert_allclose(base[0],[0,0,1/6,1/6,1/3,1/3])
        labels=np.array([[i%2,0] for i in range(6)])
        weighted=metadata_weights(base,labels)
        self.assertEqual(weighted[0,1],0)
        self.assertAlmostEqual(weighted[0,2]/weighted[0,3],2/1.5)
        np.testing.assert_allclose(weighted.sum(1),1)

    def test_ineligible(self):
        self.meta['a']=Meta('manuscript','L','east',1501,True)
        self.meta['b']=Meta('print','R','west',1501,True)
        self.assertFalse(design(self.keys,self.meta,self.family,True)[:2].any())
        self.assertFalse(design(self.keys[:4],self.meta,self.family,False).any())

    def test_permutation(self):
        self.meta['e']=Meta('manuscript','L','east',1501,True)
        for perm in permutation_labels(self.docs,self.meta,self.family,np.random.default_rng(42),10):
            self.assertEqual(perm,dict(zip(self.docs,self.docs)))

    def test_brier_support(self):
        obs={k:Counter({'shared':6}) for k in self.keys}
        self.assertAlmostEqual(evaluate(obs,self.meta,self.family)['baseline'],0)
        obs={k:Counter({k[0]:6}) for k in self.keys}
        m,_=sparse(obs,self.meta,self.family)
        v=evaluate(obs,self.meta,self.family)
        self.assertAlmostEqual(m[3],0)
        self.assertGreater(m[0],1)
        self.assertAlmostEqual(v['gain'],m[0]-m[4])

    def test_input_support(self):
        obs={k:Counter({'q':6}) for k in self.keys[:4]}
        v=evaluate(obs,self.meta,self.family)
        self.assertEqual(v['scored_groups'],0)
        self.assertNotIn('gain',v)


if __name__=='__main__': unittest.main()
