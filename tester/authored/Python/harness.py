# -*- mode: python; coding: utf-8; python-indent-offset: 2; indent-tabs-mode: nil -*-
"""
harness

The command line of the Python tests that check the Testbench, or what the
Testbench is built on, and so cannot use it. A check is a function given no
arguments that returns exactly True when it passes. 'run' runs every check,
prints the name of each that failed, and exits 0 only when all passed.
"""

import sys ,os ,traceback

def run(check_list):
  """Returns the list of (name ,reason) for each check that failed."""
  failed = []
  for check in check_list:
    try:
      value = check()
    except Exception:
      failed.append((check.__name__ ,"raised:\n" + traceback.format_exc()))
      continue
    if value is not True:
      failed.append((check.__name__ ,f"returned {value!r}"))
  return failed

def CLI(check_list ,doc ,argv=None):
  if argv is None: argv = sys.argv[1:]
  program = os.path.basename(sys.argv[0])
  if not argv or argv[0] in ("help" ,"-h" ,"--help"):
    print((doc or "").strip())
    print()
    print(f"Usage: {program} run")
    return 0
  if argv != ["run"]:
    print(f"Error: unknown command '{' '.join(argv)}'; the command is run." ,file=sys.stderr)
    return 1
  failed = run(check_list)
  for name ,reason in failed:
    print(f"failed  {name}  ({reason})")
  return 1 if failed or not check_list else 0
