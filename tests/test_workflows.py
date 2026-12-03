import unittest

from dtv.data import Example
from dtv.llm import LLMResponse
from dtv.workflows import Agents, always, sc3, single, triggered, triggered_vote


class FakeClient:
    def __init__(self, answers, verifier_answer="7"):
        self.answers, self.verifier_answer, self.calls = answers, verifier_answer, []

    def generate(self, model, prompt, system=None, temperature=0.0, seed=0, max_tokens=512):
        self.calls.append(seed)
        if "independent solutions" in prompt:
            text = f"checked\nAnswer: {self.verifier_answer}"
        else:
            text = f"work\nAnswer: {self.answers[seed % 1000]}"
        return LLMResponse(text, prompt_tokens=10, completion_tokens=5, latency_s=1.0)


EX = Example(id="t1", dataset="gsm8k", question="q", answer="7", answer_kind="number")


def agents(answers, verifier="7"):
    return Agents(FakeClient(answers, verifier), "m")


class TestWorkflows(unittest.TestCase):
    def test_single(self):
        r = single(agents(["7", "3", "3"]), EX, 0)
        self.assertEqual((r.pred, r.n_calls), ("7", 1))

    def test_triggered_skips_verifier_on_agreement(self):
        r = triggered(agents(["5", "5.0", "1"], verifier="7"), EX, 0)
        self.assertFalse(r.disagreement)
        self.assertFalse(r.verifier_called)
        self.assertEqual((r.pred, r.n_calls), ("5", 2))

    def test_triggered_calls_verifier_on_disagreement(self):
        r = triggered(agents(["5", "7", "1"], verifier="7"), EX, 0)
        self.assertTrue(r.disagreement and r.verifier_called)
        self.assertEqual((r.pred, r.n_calls), ("7", 3))
        self.assertEqual(r.latency_s, 2.0)

    def test_always_uses_verifier_even_on_agreement(self):
        r = always(agents(["5", "5", "1"], verifier="7"), EX, 0)
        self.assertTrue(r.verifier_called)
        self.assertEqual((r.pred, r.n_calls), ("7", 3))

    def test_sc3_majority_and_tiebreak(self):
        self.assertEqual(sc3(agents(["3", "7", "7"]), EX, 0).pred, "7")
        self.assertEqual(sc3(agents(["3", "7", "9"]), EX, 0).pred, "3")

    def test_triggered_vote(self):
        r = triggered_vote(agents(["5", "7", "7"]), EX, 0)
        self.assertEqual((r.pred, r.n_calls, r.verifier_called), ("7", 3, False))
        r = triggered_vote(agents(["7", "7", "1"]), EX, 0)
        self.assertEqual((r.pred, r.n_calls), ("7", 2))

    def test_seeds_pair_samples_across_workflows(self):
        c = FakeClient(["1", "2", "3"])
        ag = Agents(c, "m")
        single(ag, EX, 2)
        triggered(ag, EX, 2)
        self.assertEqual(c.calls[:3], [2000, 2000, 2001])


if __name__ == "__main__":
    unittest.main()
