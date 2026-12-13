/* Browser equivalent of reun_core.py. Keep conversion behavior in sync. */
(() => {
  'use strict';
  const en = "`1234567890-=qwertyuiop[]\\asdfghjkl;'zxcvbnm,./" +
    '~!@#$%^&*()_+QWERTYUIOP{}|ASDFGHJKL:"ZXCVBNM<>?';
  const ru = "ё1234567890-=йцукенгшщзхъ\\фывапролджэячсмитьбю." +
    'Ё!"№;%:?*()_+ЙЦУКЕНГШЩЗХЪ/ФЫВАПРОЛДЖЭЯЧСМИТЬБЮ,';
  const enToRu = new Map(Array.from(en, (char, index) => [char, ru[index]]));
  const ruToEn = new Map(Array.from(ru, (char, index) => [char, en[index]]));
  const script = char => /[a-z]/i.test(char) ? 'en' : /[\u0400-\u04ff№]/u.test(char) ? 'ru' : null;

  globalThis.reunConvert = text => {
    const chars = Array.from(text);
    const scripts = chars.map(script);
    const latin = scripts.filter(value => value === 'en').length;
    const cyrillic = scripts.filter(value => value === 'ru').length;
    const fallback = cyrillic > latin ? 'ru' : 'en';
    const previous = [];
    const following = [];
    let last = null;
    for (let index = 0; index < chars.length; index += 1) {
      if (scripts[index]) last = index;
      previous[index] = last;
    }
    last = null;
    for (let index = chars.length - 1; index >= 0; index -= 1) {
      if (scripts[index]) last = index;
      following[index] = last;
    }
    return chars.map((char, index) => {
      let direction = scripts[index];
      if (!direction) {
        const before = previous[index];
        const after = following[index];
        if (before !== null && (after === null || index - before <= after - index)) direction = scripts[before];
        else if (after !== null) direction = scripts[after];
        else direction = fallback;
      }
      return (direction === 'en' ? enToRu : ruToEn).get(char) ?? char;
    }).join('');
  };
})();
