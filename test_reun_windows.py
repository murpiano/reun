"""Windows application logic; external input, clipboard and network are isolated."""

import ctypes
import json
import os
import subprocess
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, call, patch

if sys.platform == 'win32':
    import reun


@unittest.skipUnless(sys.platform == 'win32', 'Requires Windows application dependencies')
class WindowsTests(unittest.TestCase):
    def replace(self, target, name, *args, **kwargs):
        patcher = patch.object(target, name, *args, **kwargs)
        result = patcher.start()
        self.addCleanup(patcher.stop)
        return result

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.config = self.root / 'REUN' / 'config.json'
        self.replace(reun, '_CFG_DIR', str(self.config.parent))
        self.replace(reun, '_CFG_FILE', str(self.config))
        self.replace(reun, '_log')
        patcher = patch.dict(os.environ, {'APPDATA': str(self.root)})
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_missing_and_corrupt_config_use_defaults(self):
        self.assertEqual(reun.load_config(), {})
        self.config.parent.mkdir()
        self.config.write_text('{broken', encoding='utf-8')
        self.assertEqual(reun.load_config(), {})

    def test_config_round_trip_creates_directory(self):
        data = {'hotkey': 'ctrl+alt+space', 'startup': False, 'label': 'Русский'}
        reun.save_config(data)
        self.assertEqual(reun.load_config(), data)

    def test_migration_prefers_keyflip_and_keeps_source(self):
        for name, hotkey in [('KeyFlip', 'ctrl+f8'), ('CatFlip', 'ctrl+f7')]:
            path = self.root / name / 'config.json'
            path.parent.mkdir()
            path.write_text(json.dumps({'hotkey': hotkey}), encoding='utf-8')
        reun._migrate_config()
        self.assertEqual(reun.load_config(), {'hotkey': 'ctrl+f8'})
        self.assertTrue((self.root / 'KeyFlip' / 'config.json').exists())

    def test_migration_uses_catflip_and_never_overwrites_current_config(self):
        old = self.root / 'CatFlip' / 'config.json'
        old.parent.mkdir()
        old.write_text('{"hotkey": "ctrl+f7"}', encoding='utf-8')
        reun._migrate_config()
        self.assertEqual(reun.load_config(), {'hotkey': 'ctrl+f7'})
        reun.save_config({'hotkey': 'ctrl+f9'})
        reun._migrate_config()
        self.assertEqual(reun.load_config(), {'hotkey': 'ctrl+f9'})

    def test_native_webview_keeps_settings_on_direct_navigation(self):
        if reun.webview is None:
            self.skipTest('Requires WebView2 settings dependencies')
        script = r"""
import time
import tempfile
from pathlib import Path
import reun

opened = []
result = {}
reun.webbrowser.open = lambda url, **kwargs: opened.append(url) or True
html_dir = tempfile.TemporaryDirectory()
html_path = Path(html_dir.name) / 'settings.html'
html_path.write_text(Path(reun._web_path('settings.html')).read_text(encoding='utf-8'), encoding='utf-8')
window = reun.webview.create_window('REUN navigation check', str(html_path), hidden=True)

def check():
    if result.get('started'):
        return
    result['started'] = True
    try:
        reun._install_settings_navigation_guard(window)
        before = window.evaluate_js('location.href')
        window.evaluate_js("window.location.assign('https://github.com/murpiano')")
        time.sleep(1)
        assert window.evaluate_js('location.href') == before
        assert opened == ['https://github.com/murpiano'], opened
        assert window.evaluate_js("!!document.querySelector('.mp-signature')")
        result['ok'] = True
    finally:
        window.destroy()

window.events.loaded += check
reun.webview.start()
assert result.get('ok'), result
"""
        subprocess.run([sys.executable, '-c', script],
                       cwd=Path(__file__).parent, check=True, timeout=45)

    def test_settings_cancels_direct_external_navigation(self):
        from types import SimpleNamespace
        open_browser = self.replace(reun.webbrowser, 'open', return_value=True)
        args = SimpleNamespace(Uri='https://github.com/murpiano', Cancel=False)
        reun._guard_settings_navigation(args, 'http://127.0.0.1:1234/settings.html')
        self.assertTrue(args.Cancel)
        open_browser.assert_called_once_with('https://github.com/murpiano', new=2)

    def test_settings_allows_its_document_and_blocks_other_protocols(self):
        from types import SimpleNamespace
        open_browser = self.replace(reun.webbrowser, 'open')
        url = 'http://127.0.0.1:1234/settings.html'
        for target, cancelled in [(url, False), (url + '#footer', False),
                                   ('file:///C:/other.html', True), ('javascript:void(0)', True)]:
            args = SimpleNamespace(Uri=target, Cancel=False)
            reun._guard_settings_navigation(args, url)
            self.assertEqual(args.Cancel, cancelled)
        open_browser.assert_not_called()

    def test_settings_profile_opens_system_browser(self):
        open_browser = self.replace(reun.webbrowser, 'open', return_value=True)
        self.assertTrue(reun._SettingsBridge().open_profile())
        open_browser.assert_called_once_with('https://github.com/murpiano', new=2)

    def test_version_comparison(self):
        for new, old, expected in [('2.10.0', '2.9.9', True), ('2.8.10', '2.8.10', False),
                                   ('2.8.9', '2.8.10', False), ('invalid', '2.8.10', False)]:
            with self.subTest(new=new, old=old):
                self.assertEqual(reun._version_gt(new, old), expected)

    def test_installer_matches_windows_and_process_architecture(self):
        for major, minor, bits, target in [(6, 1, 32, 'Win7-SP1-x86'), (6, 1, 64, 'Win7-SP1-x64'),
                                          (10, 0, 32, 'Win7-SP1-x86'), (10, 0, 64, 'Win10-11-x64')]:
            with self.subTest(major=major, minor=minor, bits=bits):
                self.assertEqual(reun._installer_name(major, minor, bits), 'REUN-' + target + '-Setup.exe')

    def test_sendinput_structure_matches_native_abi(self):
        self.assertEqual(ctypes.sizeof(reun._INPUT), 40 if ctypes.sizeof(ctypes.c_void_p) == 8 else 28)

    def test_hotkey_names(self):
        for source, expected in [('CTRL+ALT+SPACE', '<ctrl>+<alt>+<space>'),
                                 ('ctrl+shift+f9', '<ctrl>+<shift>+<f9>'),
                                 ('alt+backslash', '<alt>+\\'), ('ctrl+a', '<ctrl>+a')]:
            with self.subTest(source=source):
                self.assertEqual(reun.to_pynput(source), expected)

    def test_failed_hotkey_registration_uses_fallback(self):
        previous, listener = Mock(), Mock()
        self.replace(reun, '_hk_listener', previous)
        self.replace(reun, 'CURRENT_HOTKEY', reun.DEFAULT_HOTKEY)
        factory = self.replace(reun._kb, 'GlobalHotKeys', side_effect=[ValueError('busy'), listener])
        reun.register_hotkey('ctrl+f8')
        previous.stop.assert_called_once_with()
        listener.start.assert_called_once_with()
        self.assertEqual(reun.CURRENT_HOTKEY, reun.FALLBACK_HOTKEY)
        self.assertEqual(factory.call_count, 2)

    def prepare_clipboard(self, selected):
        self.replace(reun.time, 'sleep')
        self.replace(reun, '_release_modifiers')
        self.replace(reun, '_send_ctrl_c')
        paste_key = self.replace(reun, '_send_ctrl_v')
        self.replace(reun.pyperclip, 'paste', side_effect=['original clipboard', selected])
        copy = self.replace(reun.pyperclip, 'copy')
        thread = self.replace(reun.threading, 'Thread')
        return copy, paste_key, thread

    def test_conversion_pastes_result_then_restores_clipboard(self):
        copy, paste_key, thread = self.prepare_clipboard('Ghbdtn')
        reun.flip()
        paste_key.assert_called_once_with()
        self.assertEqual(copy.call_args_list, [call(reun._SENTINEL), call('Привет')])
        thread.return_value.start.assert_called_once_with()
        thread.call_args.kwargs['target']()
        copy.assert_called_with('original clipboard')

    def test_no_selection_or_unchanged_text_does_not_paste(self):
        for selected in ['', ' \t\n', reun._SENTINEL, '123']:
            with self.subTest(selected=selected):
                copy, paste_key, thread = self.prepare_clipboard(selected)
                reun.flip()
                paste_key.assert_not_called()
                thread.assert_not_called()
                copy.assert_called_with('original clipboard')

    def test_paste_failure_restores_clipboard(self):
        copy, paste_key, thread = self.prepare_clipboard('Ghbdtn')
        paste_key.side_effect = OSError('paste failed')
        reun.flip()
        copy.assert_called_with('original clipboard')
        thread.assert_not_called()

    def test_update_check_handles_offline_and_ignores_wrong_installer(self):
        import urllib.request
        self.replace(reun, '_update_available', None)
        self.replace(reun, '_tray_icon', None)
        request = self.replace(urllib.request, 'urlopen', side_effect=OSError('offline'))
        reun._check_for_updates()
        self.assertIsNone(reun._update_available)
        request.side_effect = None
        request.return_value.__enter__.return_value.read.return_value = json.dumps({
            'tag_name': 'v99.0.0', 'assets': [{'name': 'unrelated.exe', 'browser_download_url': 'https://example.com/unrelated.exe'}],
        }).encode()
        reun._check_for_updates()
        self.assertIsNone(reun._update_available)

    def test_new_matching_update_notifies_tray(self):
        import urllib.request
        self.replace(reun, '_update_available', None)
        tray = self.replace(reun, '_tray_icon')
        os_version = sys.getwindowsversion()
        name = reun._installer_name(os_version.major, os_version.minor, ctypes.sizeof(ctypes.c_void_p) * 8)
        request = self.replace(urllib.request, 'urlopen')
        request.return_value.__enter__.return_value.read.return_value = json.dumps({
            'tag_name': 'v99.0.0', 'assets': [{'name': name, 'browser_download_url': 'https://example.com/update.exe'}],
        }).encode()
        reun._check_for_updates()
        self.assertEqual(reun._update_available, ('99.0.0', 'https://example.com/update.exe'))
        tray.update_menu.assert_called_once_with()
        tray.notify.assert_called_once()


if __name__ == '__main__':
    unittest.main()
