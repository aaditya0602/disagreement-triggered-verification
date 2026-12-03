import unittest

from dtv.analysis import auroc, mcnemar
from dtv.data import Example, stratified_sample


class TestStats(unittest.TestCase):
    def test_mcnemar(self):
        a = [{"id": i, "seed": 0, "correct": True} for i in range(10)]
        b = [{"id": i, "seed": 0, "correct": i < 5} for i in range(10)]
        n_ab, n_ba, p = mcnemar(a, b)
        self.assertEqual((n_ab, n_ba), (5, 0))
        self.assertAlmostEqual(p, 2 / 32)

    def test_auroc(self):
        self.assertEqual(auroc([3, 2, 1, 1], [True, True, False, False]), 1.0)
        self.assertEqual(auroc([1, 1], [True, False]), 0.5)

    def test_stratified_sample_is_proportional_and_deterministic(self):
        exs = [Example(id=str(i), dataset="d", question=str(i), answer="1", answer_kind="number",
                       difficulty_bin="easy" if i < 60 else "hard") for i in range(100)]
        s1 = stratified_sample(exs, 10, seed=1)
        self.assertEqual(sum(e.difficulty_bin == "easy" for e in s1), 6)
        self.assertEqual([e.id for e in s1], [e.id for e in stratified_sample(exs, 10, seed=1)])


if __name__ == "__main__":
    unittest.main()
