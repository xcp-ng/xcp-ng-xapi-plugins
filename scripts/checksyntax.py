"""
Check the syntax of python files, without writing bytecode files.

Usage: python checksyntax.py file [...]

Works with python 2.7 and python 3.
"""

import sys


def check(path):
    with open(path, 'rb') as f:
        source = f.read()
    try:
        # dont_inherit: the __future__ flags of this script must not apply to the checked file
        compile(source, path, 'exec', dont_inherit=True)
    except SyntaxError as e:
        sys.stderr.write('{}:{}:{}: {}\n'.format(path, e.lineno, e.offset, e.msg))
        return False
    except (TypeError, ValueError) as e:  # null bytes in source
        sys.stderr.write('{}: {}\n'.format(path, e))
        return False
    return True


def main(paths):
    # check every file (no short-circuit) to report all errors
    results = [check(path) for path in paths]
    return 0 if all(results) else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
