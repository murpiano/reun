"""Convert text between the standard US QWERTY and Russian keyboard layouts."""

from typing import Optional

# Characters in each pair occupy the same physical key, with the same Shift state.
_EN_UNSHIFTED = r"`1234567890-=qwertyuiop[]\asdfghjkl;'zxcvbnm,./"
_RU_UNSHIFTED = r"ё1234567890-=йцукенгшщзхъ\фывапролджэячсмитьбю."
_EN_SHIFTED = '~!@#$%^&*()_+QWERTYUIOP{}|ASDFGHJKL:"ZXCVBNM<>?'
_RU_SHIFTED = 'Ё!"№;%:?*()_+ЙЦУКЕНГШЩЗХЪ/ФЫВАПРОЛДЖЭЯЧСМИТЬБЮ,'

_EN_KEYS = _EN_UNSHIFTED + _EN_SHIFTED
_RU_KEYS = _RU_UNSHIFTED + _RU_SHIFTED
assert len(_EN_KEYS) == len(_RU_KEYS)
assert len(set(_EN_KEYS)) == len(_EN_KEYS)
assert len(set(_RU_KEYS)) == len(_RU_KEYS)

EN_TO_RU = dict(zip(_EN_KEYS, _RU_KEYS))
RU_TO_EN = dict(zip(_RU_KEYS, _EN_KEYS))


def _script(char: str) -> Optional[str]:
    if char.isascii() and char.isalpha():
        return 'en_to_ru'
    if '\u0400' <= char <= '\u04ff' or char == '№':
        return 'ru_to_en'
    return None


def detect_direction(text: str) -> str:
    """Choose a fallback for text without a nearby alphabetic character."""
    latin = sum(_script(char) == 'en_to_ru' for char in text)
    cyrillic = sum(_script(char) == 'ru_to_en' for char in text)
    return 'ru_to_en' if cyrillic > latin else 'en_to_ru'


def convert(text: str) -> str:
    """Flip letters individually and symbols using the nearest letter's layout."""
    fallback = detect_direction(text)
    previous = []
    last = None
    for index, char in enumerate(text):
        if _script(char):
            last = index
        previous.append(last)

    following = [None] * len(text)
    last = None
    for index in range(len(text) - 1, -1, -1):
        if _script(text[index]):
            last = index
        following[index] = last

    result = []
    for index, char in enumerate(text):
        direction = _script(char)
        if direction is None:
            before, after = previous[index], following[index]
            if before is not None and (after is None or index - before <= after - index):
                direction = _script(text[before])
            elif after is not None:
                direction = _script(text[after])
            else:
                direction = fallback
        mapping = EN_TO_RU if direction == 'en_to_ru' else RU_TO_EN
        result.append(mapping.get(char, char))
    return ''.join(result)
