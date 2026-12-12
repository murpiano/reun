"""Entry point for the Windows 7 build without WebView2."""

import reun

reun.USE_NATIVE_SETTINGS = True

if __name__ == '__main__':
    reun.main()
