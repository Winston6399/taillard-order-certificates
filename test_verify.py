"""Small tests independent of both the benchmark and certificate files."""
from itertools import permutations
import unittest
from verify import graph, instance, verify_tree


class TestProofs(unittest.TestCase):
    def test_decision_graph(self):
        for n in range(2, 8):
            for r in range(2, 5):
                count, edges, ways = graph(n, r)
                outgoing = [[] for _ in range(count)]
                for a, z, j, _ in edges:
                    outgoing[a].append((j, z))
                def paths(node, prefix):
                    if node == count - 1:
                        yield prefix
                    for j, z in outgoing[node]:
                        yield from paths(z, prefix + (j,))
                by_definition = {
                    seq for seq in permutations(range(n))
                    if all(seq.index(i) < seq.index(j)
                           for i in range(n) for j in range(i + r, n))
                }
                self.assertEqual(ways, len(by_definition))
                self.assertEqual(set(paths(0, ())), by_definition)

    def test_small_jobshop(self):
        raw = b'2 2\n0 3 1 2\n1 2 0 4\n'
        orders = [[0, 3], [2, 1]]
        problem = instance(raw, orders, 7)
        self.assertTrue(verify_tree(problem, orders, 2, 7, None))
        self.assertEqual(verify_tree(problem, orders, 2, 6, {"leaf": True}), (0, 1, 2))
        with self.assertRaises(ValueError):
            verify_tree(problem, orders, 2, 7, {"leaf": True})
        with self.assertRaises(ValueError):
            verify_tree(problem, orders, 2, 7, {"failed": [[0, 0, 1]], "leaf": True})
        with self.assertRaises(ValueError):
            verify_tree(problem, orders, 2, 6,
                        {"split": [0, 0, 1], "children": [{"leaf": True}]})
        with self.assertRaises(ValueError):
            instance(raw, [[3, 0], [1, 2]], 7)


if __name__ == "__main__":
    unittest.main()
