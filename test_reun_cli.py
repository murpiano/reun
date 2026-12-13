"""Exercise the terminal entry point with real subprocess input/output."""

import io
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

import reun_cli


class CliTests(unittest.TestCase):
    def run_cli(self, *args, input_text=''):
        result = subprocess.run(
            [sys.executable, str(Path(__file__).with_name('reun_cli.py')), *args],
            input=input_text, capture_output=True, text=True, encoding='utf-8',
            env=dict(os.environ, PYTHONIOENCODING='utf-8'), timeout=10,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, '')
        return result.stdout

    def test_arguments_are_joined_and_end_with_newline(self):
        self.assertEqual(self.run_cli('Hello', 'world'), 'Руддщ цщкдв\n')

    def test_stdin_preserves_multiline_text_and_trailing_newline(self):
        self.assertEqual(self.run_cli(input_text='Ghbdtn\nvbh\n'), 'Привет\nмир\n')

    def test_stdin_does_not_add_newline(self):
        self.assertEqual(self.run_cli(input_text='Привет'), 'Ghbdtn')

    def test_empty_stdin(self):
        self.assertEqual(self.run_cli(), '')

    def test_json_argument_is_ascii_and_decodes_to_converted_text(self):
        result = self.run_cli('--json', 'Ghbdtn 🙂')
        self.assertTrue(result.isascii())
        self.assertEqual(json.loads(result), 'Привет 🙂')
        self.assertTrue(result.endswith('\n'))

    def test_json_stdin_escapes_control_characters(self):
        self.assertEqual(json.loads(self.run_cli('--json', input_text='Ghbdtn\n\t🙂')), 'Привет\n\t🙂')

    def test_arguments_take_precedence_over_stdin(self):
        self.assertEqual(self.run_cli('Ghbdtn', input_text='ignored'), 'Привет\n')

    def test_interactive_empty_invocation_reports_usage(self):
        with patch.object(sys, 'argv', ['reun_cli.py']), \
                patch.object(sys, 'stdin') as stdin, \
                patch.object(sys, 'stdout', new_callable=io.StringIO) as stdout, \
                patch.object(sys, 'stderr', new_callable=io.StringIO) as stderr:
            stdin.isatty.return_value = True
            self.assertEqual(reun_cli.main(), 2)
            self.assertEqual(stdout.getvalue(), '')
            self.assertIn('Usage:', stderr.getvalue())


if __name__ == '__main__':
    unittest.main()
