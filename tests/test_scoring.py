import unittest

from dtv.scoring import canonical, extract_answer, is_correct, map_choice, parse_number, same_answer


class TestExtract(unittest.TestCase):
    def test_answer_line(self):
        self.assertEqual(extract_answer("2+2=4\nAnswer: 4"), "4")

    def test_last_answer_wins(self):
        self.assertEqual(extract_answer("Answer: 3\nWait, recheck.\nAnswer: 5."), "5")

    def test_repeated_marker_and_bold(self):
        self.assertEqual(extract_answer("**Answer: Answer: 12**"), "12")
        self.assertEqual(extract_answer("Final Answer: <42>"), "42")
        self.assertEqual(extract_answer("\\[ \\text{Answer: 1630} \\]"), "1630")
        self.assertEqual(extract_answer("Answer: \\( \\boxed{12} \\)"), "12")

    def test_boxed(self):
        self.assertEqual(extract_answer("so \\boxed{18} cookies"), "18")

    def test_fallback_last_number(self):
        self.assertEqual(extract_answer("she has 3 apples then 7"), "7")

    def test_empty(self):
        self.assertIsNone(extract_answer(""))
        self.assertIsNone(extract_answer("no digits here"))


class TestNumbers(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(parse_number("$1,234.50"), 1234.5)
        self.assertEqual(parse_number("45%"), 45.0)
        self.assertAlmostEqual(parse_number("3/4"), 0.75)
        self.assertEqual(parse_number("-2 degrees"), -2.0)
        self.assertIsNone(parse_number("none"))

    def test_correct(self):
        self.assertTrue(is_correct("18 cookies", "18", "number"))
        self.assertTrue(is_correct("0.420", "0.42", "number"))
        self.assertFalse(is_correct("2", "-2", "number"))
        self.assertFalse(is_correct(None, "5", "number"))


class TestText(unittest.TestCase):
    choices = ["Monday", "Tuesday", "Wednesday"]

    def test_letter_and_phrase(self):
        self.assertEqual(map_choice("B", self.choices), "Tuesday")
        self.assertEqual(map_choice("The answer is Monday", self.choices), "Monday")

    def test_correct_text(self):
        self.assertTrue(is_correct("tuesday.", "Tuesday", "text", self.choices))
        self.assertTrue(is_correct("yes", "Yes", "text", ["yes", "no"]))
        self.assertFalse(is_correct("no", "yes", "text", ["yes", "no"]))

    def test_none_never_agrees(self):
        self.assertFalse(same_answer(None, None, "text"))
        self.assertFalse(same_answer(canonical(None, "number"), 3.0, "number"))


if __name__ == "__main__":
    unittest.main()
