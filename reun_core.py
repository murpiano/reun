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

    def convert_char(char: str) -> str:
        if char.isascii() and char.isalpha():
            return EN_TO_RU.get(char, char)
        if '\u0400' <= char <= '\u04ff':
            return RU_TO_EN.get(char, char)
        return mapping.get(char, char)

    return ''.join(convert_char(char) for char in text)
