#!/usr/bin/env python3
"""Convert keyboard layout in an argument or standard input."""

import json
import sys

from reun_core import convert


def main() -> int:
    args = sys.argv[1:]
    as_json = bool(args and args[0] == '--json')
    if as_json:
        args = args[1:]

    if args:
        result = convert(' '.join(args))
        sys.stdout.write(json.dumps(result, ensure_ascii=True) + '\n' if as_json else result + '\n')
    elif not sys.stdin.isatty():
        result = convert(sys.stdin.read())
        sys.stdout.write(json.dumps(result, ensure_ascii=True) + '\n' if as_json else result)
    else:
        print('Usage: reun_cli.py [--json] TEXT  (or pipe text to standard input)', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
