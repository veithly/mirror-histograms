import random
import unittest
from mirror_histograms import PairIndex


class PairTest(unittest.TestCase):
    def test_absolute(self):
        i = PairIndex(9, [1, 2, 2, 5, 6], [0, 1, 4, 5])
        self.assertEqual(i.counts(6, [1, 3, 6, 9], 3),
                         ((0, 1, 1), (0, 0, 1), (1, 0, 0)))

    def test_edge(self):
        i = PairIndex(1, [0], [0])
        self.assertEqual(i.mask(0), 1)
        self.assertEqual(i.counts(0, [0, 0, 1, 1]), ((0,), (1,), (0,)))
        for t in [1, 10**100, -10**100]:
            self.assertEqual(i.mask(t), 0)

    def test_every_pair(self):
        for n in range(1, 6):
            for x in range(1 << n):
                for y in range(1 << n):
                    A = [i for i in range(n) if (x>>i)&1]
                    B = [i for i in range(n) if (y>>i)&1]
                    i = PairIndex(n, iter(A), iter(B))
                    for t in range(2*n-1):
                        self.assertEqual(i.mask(t), sum(1 << k for k in A if t-k in B))

    def test_windows(self):
        rng = random.Random(812)
        for n in (3,7,8,9,31,63,64,65,127,128,129,257):
            for _ in range(120):
                A = {i for i in range(n) if rng.randrange(3)}
                B = {i for i in range(n) if rng.randrange(3)}
                t = rng.randrange(-1,2*n)
                period = rng.randint(1, min(n, 31))
                edges = sorted(rng.choices(range(n+1), k=10))
                i = PairIndex(n, A, B)
                want = []
                for a, b in zip(edges, edges[1:]):
                    row = [0]*period
                    for k in A:
                        if a <= k < b and t-k in B:
                            row[k%period] += 1
                    want.append(tuple(row))
                self.assertEqual(i.counts(t,iter(edges),period), tuple(want))

    def test_invalid(self):
        for n,A,B in [(0,[],[]),(3,[-1],[]),(3,[],[3])]:
            with self.assertRaises(ValueError):
                PairIndex(n,A,B)
        i = PairIndex(4,[],[])
        for edges,p in [([0],1),([2,1],3),([0,5],1),([0,1],0),([0,1],5)]:
            with self.assertRaises(ValueError):
                i.counts(0,edges,p)
        for bad in [True,4.0,"1"]:
            with self.assertRaises(TypeError):
                i.mask(bad)
            with self.assertRaises(TypeError):
                PairIndex(4,[],[bad])


if __name__ == "__main__":
    unittest.main()
