import unittest

from reun_core import convert, detect_direction


class ConvertTests(unittest.TestCase):
    def test_empty_whitespace_and_unmapped_unicode_are_preserved(self):
        for text in ['', ' \t\n\r', '🙂中文—é']:
            with self.subTest(text=text):
                self.assertEqual(convert(text), text)

    def test_symbols_without_letters_use_english_fallback(self):
        self.assertEqual(convert('@#$'), '"№;')
        self.assertEqual(detect_direction(''), 'en_to_ru')
        self.assertEqual(detect_direction('abc абв'), 'en_to_ru')
        self.assertEqual(detect_direction('ab абв'), 'ru_to_en')

    def test_nearest_letter_controls_punctuation_and_ties_choose_left(self):
        for source, expected in [('a,я', 'фбz'), ('я,a', 'z?ф'),
                                 ('a  ,я', 'ф  ?z'), (',a', 'бф'), ('я,', 'z?')]:
            with self.subTest(source=source):
                self.assertEqual(convert(source), expected)

    def test_mixed_layout_selection_flips_both_scripts(self):
        original = 'REUN исправляет текст'
        converted = 'КУГТ bcghfdkztn ntrcn'

        self.assertEqual(convert(original), converted)
        self.assertEqual(convert(converted), original)

    def test_single_layout_selection(self):
        self.assertEqual(convert('Hello world'), 'Руддщ цщкдв')
        self.assertEqual(convert('Руддщ цщкдв'), 'Hello world')

    def test_punctuation_round_trip_in_mixed_text(self):
        original = (
            'REUN исправляет текст, случайно набранный в неправильной '
            'раскладке клавиатуры. Работает в обе стороны.'
        )
        converted = convert(original)

        self.assertIn('ntrcn? ckexfqyj yf,hfyysq', converted)
        self.assertIn('rkfdbfnehs/ Hf,jnftn d j,t', converted)
        self.assertEqual(convert(converted), original)

    def test_punctuation_uses_physical_keys_at_word_boundaries(self):
        self.assertEqual(convert('Hello, world.'), 'Руддщб цщкдвю')
        self.assertEqual(convert('Привет, мир.'), 'Ghbdtn? vbh/')
        self.assertEqual(convert('yf,hfyysq j,t'), 'набранный обе')
        self.assertEqual(convert('русский yf,hfyysq текст'), 'heccrbq набранный ntrcn')

    def test_complete_unshifted_keyboard(self):
        english = r"`1234567890-=qwertyuiop[]\asdfghjkl;'zxcvbnm,./"
        russian = r"ё1234567890-=йцукенгшщзхъ\фывапролджэячсмитьбю."
        self.assertEqual(convert(english), russian)
        self.assertEqual(convert(russian), english)

    def test_complete_shifted_keyboard(self):
        english = '~!@#$%^&*()_+QWERTYUIOP{}|ASDFGHJKL:"ZXCVBNM<>?'
        russian = 'Ё!"№;%:?*()_+ЙЦУКЕНГШЩЗХЪ/ФЫВАПРОЛДЖЭЯЧСМИТЬБЮ,'
        self.assertEqual(convert(english), russian)
        self.assertEqual(convert(russian), english)

    def test_user_keyboard_examples(self):
        english = '[] {} `1234567890-= ~!@#$%^&*()_+'
        russian = 'хъ ХЪ ё1234567890-= Ё!"№;%:?*()_+'
        self.assertEqual(convert(english), russian)
        self.assertEqual(convert(russian), english)
        self.assertEqual(convert('№'), '#')


if __name__ == '__main__':
    unittest.main()
