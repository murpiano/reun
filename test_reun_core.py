import unittest

from reun_core import convert


class ConvertTests(unittest.TestCase):
    def test_mixed_layout_selection_flips_both_scripts(self):
        original = 'REUN исправляет текст'
        converted = 'КУГТ bcghfdkztn ntrcn'

        self.assertEqual(convert(original), converted)
        self.assertEqual(convert(converted), original)

    def test_single_layout_selection(self):
        self.assertEqual(convert('Hello world'), 'Руддщ цщкдв')
        self.assertEqual(convert('Руддщ цщкдв'), 'Hello world')

    def test_commas_and_periods_round_trip_in_mixed_text(self):
        original = (
            'REUN исправляет текст, случайно набранный в неправильной '
            'раскладке клавиатуры. Работает в обе стороны.'
        )
        converted = convert(original)

        self.assertIn('ntrcn, ckexfqyj yf,hfyysq', converted)
        self.assertIn('rkfdbfnehs. Hf,jnftn d j,t', converted)
        self.assertEqual(convert(converted), original)

    def test_punctuation_at_word_boundaries_stays_punctuation(self):
        self.assertEqual(convert('Hello, world.'), 'Руддщ, цщкдв.')
        self.assertEqual(convert('yf,hfyysq j,t'), 'набранный обе')
        self.assertEqual(convert('русский yf,hfyysq текст'), 'heccrbq набранный ntrcn')


if __name__ == '__main__':
    unittest.main()
