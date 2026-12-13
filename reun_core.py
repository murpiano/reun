"""Keyboard-layout conversion shared by the desktop and terminal interfaces."""

_EN_LOWER = r"qwertyuiop[]asdfghjkl;'zxcvbnm,./"
_RU_LOWER = "йцукенгшщзхъфывапролджэячсмитьбю."
_EN_UPPER = 'QWERTYUIOP{}ASDFGHJKL:"ZXCVBNM<>?'
_RU_UPPER = "ЙЦУКЕНГШЩЗХЪФЫВАПРОЛДЖЭЯЧСМИТЬБЮ,"
_SPECIAL = {'`': 'ё', '~': 'Ё', '@': '\u201c', '#': '№', '$': ';', '^': ':', '&': '?'}

EN_TO_RU = {}
for _e, _r in zip(_EN_LOWER, _RU_LOWER):
    EN_TO_RU[_e] = _r
for _e, _r in zip(_EN_UPPER, _RU_UPPER):
    EN_TO_RU[_e] = _r
EN_TO_RU.update(_SPECIAL)
RU_TO_EN = {v: k for k, v in EN_TO_RU.items() if ord(v) > 127}


def detect_direction(text: str) -> str:
    latin = sum(1 for c in text if c.isascii() and c.isalpha())
    cyrillic = sum(1 for c in text if '\u0400' <= c <= '\u04ff')
    return 'ru_to_en' if cyrillic > latin else 'en_to_ru'


def convert(text: str) -> str:
    mapping = EN_TO_RU if detect_direction(text) == 'en_to_ru' else RU_TO_EN

    def latin_letter(char: str) -> bool:
        return char.isascii() and char.isalpha()

    def convert_char(index: int, char: str) -> str:
        if latin_letter(char):
            return EN_TO_RU.get(char, char)
        if '\u0400' <= char <= '\u04ff':
            return RU_TO_EN.get(char, char)
        if char in ',.':
            # Inside a Latin word these keys stand for б/ю. At a word
            # boundary they are ordinary punctuation and must stay put.
            before = index > 0 and latin_letter(text[index - 1])
            after = index + 1 < len(text) and latin_letter(text[index + 1])
            return EN_TO_RU[char] if before and after else char
        return mapping.get(char, char)

    return ''.join(convert_char(index, char) for index, char in enumerate(text))
