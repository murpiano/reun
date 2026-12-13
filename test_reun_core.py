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


if __name__ == '__main__':
    unittest.main()
