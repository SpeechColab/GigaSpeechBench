import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from text_norm.PHL import normalize


class PHLNormalizerTests(unittest.TestCase):
    def assert_same(self, *spellings):
        for spelling in spellings[1:]:
            with self.subTest(a=spellings[0], b=spelling):
                self.assertEqual(normalize(spellings[0]), normalize(spelling))

    def test_apostrophes_do_not_change_the_word(self):
        self.assert_same("yung bahay", "'yung bahay", "’yung bahay")
        self.assert_same("I don't know", "I don’t know", "I dont know")
        self.assert_same("iba't ibang", "iba’t ibang")
        self.assertNotEqual(normalize("'yung bahay"), normalize("ang bahay"))

    def test_two_spellings_of_one_word_are_equal(self):
        self.assert_same("siya", "sya", "Siya.")
        self.assert_same("niyo", "nyo", "n'yo")
        self.assert_same("puwede", "pwede")
        self.assert_same("ganoon", "ganun", "ganon", "gano'n")
        self.assert_same("doon", "dun", "do'n")
        self.assert_same("yun", "yon", "'yon")

    def test_common_spacing_variants_are_equal(self):
        self.assert_same("diba", "di ba", "'di ba")
        self.assert_same("Okay na lang", "ok nalang")
        self.assert_same("pag ibig", "pag-ibig", "pagibig")
        self.assert_same("nag enjoy", "nag-enjoy")
        self.assert_same("pag gawa", "pag-gawa", "paggawa")
        self.assert_same("pag uwi", "pag-uwi")
        self.assert_same("sakaniya", "sa kaniya", "sa kanya")

    def test_upper_case_does_not_matter(self):
        self.assert_same("Oo", "oo", "OO")
        self.assert_same("Aalis", "aalis")

    def test_different_words_stay_different(self):
        for a, b in [("ito", "to"), ("hindi", "di"), ("ako", "ko"), ("siya", "niya"), ("iyon", "yon"), ("Oo", "O")]:
            with self.subTest(a=a, b=b):
                self.assertNotEqual(normalize(a), normalize(b))


if __name__ == "__main__":
    unittest.main()
