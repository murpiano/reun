"""Check that the browser demo matches the desktop conversion algorithm."""

import json
from pathlib import Path
import random
import shutil
import subprocess
import unittest

from reun_core import convert, _EN_KEYS, _RU_KEYS


@unittest.skipUnless(shutil.which('node'), 'Node.js is required for browser parity tests')
class BrowserConversionTests(unittest.TestCase):
    def test_browser_matches_desktop(self):
        cases = [
            '', 'Ghbdtn? vbh!', 'руддщ привет', 'Hello, world.',
            'Привет, мир.', _EN_KEYS, _RU_KEYS,
            '🙂Ghbdtn? мир\n123 😀', '№ / ?',
        ]
        randomizer = random.Random(13)
        alphabet = _EN_KEYS + _RU_KEYS + '\n\t🙂😀—中文'
        cases.extend(
            ''.join(randomizer.choices(alphabet, k=randomizer.randrange(200)))
            for _ in range(1000)
        )
        javascript = """
            require('./web/demo/converter.js');
            let input = '';
            process.stdin.setEncoding('utf8');
            process.stdin.on('data', chunk => { input += chunk; });
            process.stdin.on('end', () => {
                process.stdout.write(JSON.stringify(JSON.parse(input).map(reunConvert)));
            });
        """
        result = subprocess.run(
            ['node', '-e', javascript],
            input=json.dumps(cases), text=True, encoding='utf-8', capture_output=True,
            check=True, timeout=30, cwd=Path(__file__).resolve().parent,
        )
        actual = json.loads(result.stdout)
        self.assertEqual(len(actual), len(cases))
        for source, converted in zip(cases, actual):
            with self.subTest(source=source):
                self.assertEqual(converted, convert(source))


if __name__ == '__main__':
    unittest.main()
