# -*- mode: python; coding: utf-8; python-indent-offset: 2; indent-tabs-mode: nil -*-
"""
Mosaic.Testbench

Finds the test functions in a module, runs each, and reports.

A test function is a function defined in the module that is given exactly
one argument, named io. Every such function is a test, and the tests run in
the order they appear in the source. The Testbench gives each its own
Mosaic.IO.IO, redirected for the length of the test. A test passes only
when all of these hold:

  it returns exactly True, not merely a value that is true;
  it raises nothing;
  it leaves nothing on stdout or stderr.

A test that checks the output of the function under test reads it with
io.stdout__read() or io.stderr__read(), then calls io.clear().

A function whose name begins with 'test' but that is not given exactly the
one argument io is reported as a malformed test, and fails, so that a test
with a mistyped argument is not silently skipped.

The work functions return results and print nothing. report prints them,
and writes the output and traceback of each failing test to the test log
(see Mosaic.Logger). CLI is the command line a test module ends with:

  if __name__ == "__main__":
    sys.exit(Mosaic.Testbench.CLI(sys.modules[__name__]))
"""

import sys ,os ,inspect

from .IO import IO
from . import Logger
from . import Quantifier

TAG_WIDTH = 10
VALUE_WIDTH = 60


class Result:
  """The outcome of one test. problem_list says why it failed, and is
  empty when it passed."""

  def __init__(self ,name):
    self.name = name
    self.return_value = None
    self.exception = None
    self.stdout_text = ""
    self.stderr_text = ""
    self.problem_list = []

  def is__passed(self):
    return len(self.problem_list) == 0


# ----------------------------------------
# finding tests

def is__test_function(function):
  """True when function is given exactly one argument, named io."""
  if not inspect.isfunction(function): return False
  try:
    parameter_list = list(inspect.signature(function).parameters.values())
  except (TypeError ,ValueError):
    return False
  if len(parameter_list) != 1: return False
  parameter = parameter_list[0]
  return parameter.name == "io" and parameter.kind in (
    inspect.Parameter.POSITIONAL_ONLY ,inspect.Parameter.POSITIONAL_OR_KEYWORD
  )

def list__module_function(module):
  """The functions defined in the module itself, in source order."""
  found = [
    f for f in vars(module).values()
    if inspect.isfunction(f) and f.__module__ == module.__name__
  ]
  return sorted(found ,key=lambda f: f.__code__.co_firstlineno)

def list__test_function(module):
  """The test functions of the module, in source order."""
  return [f for f in list__module_function(module) if is__test_function(f)]

def list__candidate(module):
  """The test functions, and the malformed ones, in source order."""
  return [
    f for f in list__module_function(module)
    if is__test_function(f) or f.__name__.startswith("test")
  ]


# ----------------------------------------
# running tests

def value_text(value):
  text = repr(value)
  return text if len(text) <= VALUE_WIDTH else text[:VALUE_WIDTH - 3] + "..."

def run_test(function ,io=None):
  """Runs one test function and returns its Result. The function is given
  io, or a new IO at the descriptor level."""
  result = Result(function.__name__)
  if not is__test_function(function):
    result.problem_list.append("malformed: a test is given exactly one argument, named io")
    return result
  if io is None: io = IO()
  try:
    io.redirect()
  except Exception as e:
    result.exception = e
    result.problem_list.append(f"could not redirect its I/O: {type(e).__name__}: {e}")
    return result
  try:
    result.return_value = function(io)
  except KeyboardInterrupt:
    raise
  except BaseException as e:
    result.exception = e
  finally:
    io.restore()
  result.stdout_text = io.stdout__read()
  result.stderr_text = io.stderr__read()

  if result.exception is not None:
    result.problem_list.append(f"raised {type(result.exception).__name__}: {result.exception}")
  elif result.return_value is not True:
    result.problem_list.append(f"returned {value_text(result.return_value)}, not True")
  if result.stdout_text: result.problem_list.append("left output on stdout")
  if result.stderr_text: result.problem_list.append("left output on stderr")
  return result

def run(module ,name_list=None):
  """Runs the tests of a module, or those of them named in name_list, and
  returns their Results in source order."""
  candidate_list = list__candidate(module)
  if name_list is not None:
    candidate_list = [f for f in candidate_list if f.__name__ in name_list]
  return [run_test(f) for f in candidate_list]


# ----------------------------------------
# reporting

def log_failure(result):
  """Writes the failure of one test to the test log."""
  if result.exception is not None:
    Logger.error(result.name ,"; ".join(result.problem_list) ,result.exception)
  if result.stdout_text: Logger.output(result.name ,"stdout" ,result.stdout_text)
  if result.stderr_text: Logger.output(result.name ,"stderr" ,result.stderr_text)

def report(list__result ,title):
  """Prints one line for each test and a summary, and logs each failure.
  Returns 0 when at least one test ran and every test passed, 1 otherwise."""
  print(f"Mosaic Testbench   {title}")
  count_failed = 0
  is__logged = False
  for result in list__result:
    if result.is__passed():
      print(f"  {'passed':<{TAG_WIDTH}}{result.name}")
      continue
    count_failed += 1
    print(f"  {'failed':<{TAG_WIDTH}}{result.name}  ({'; '.join(result.problem_list)})")
    if result.exception is not None or result.stdout_text or result.stderr_text:
      log_failure(result)
      is__logged = True
  count_run = len(list__result)
  print("summary:")
  print(f"  {count_run:>4}  tests run")
  print(f"  {count_run - count_failed:>4}  passed")
  print(f"  {count_failed:>4}  failed")
  if count_run == 0:
    print("  no tests were found, which does not count as passing")
  if is__logged:
    print(f"  output and tracebacks of failing tests: {Logger.filep__log__resolve()}")
  return 0 if Quantifier.all([r.is__passed() for r in list__result]) else 1


# ----------------------------------------
# command line

USAGE = """Usage: {program} <command>
  help | -h | --help   print this message (also printed when given no arguments)
  list                 list the tests, in the order run runs them
  run [name ...]       run every test, or the named ones, and report"""

def print_help(module ,program):
  if module.__doc__ and module.__doc__.strip():
    print(module.__doc__.strip())
    print()
  print(USAGE.format(program=program))
  return 0

def CLI(module ,argv=None):
  """The command line of a test module. Returns the exit status."""
  if argv is None: argv = sys.argv[1:]
  program = os.path.basename(sys.argv[0]) if sys.argv and sys.argv[0] else module.__name__
  if not argv or argv[0] in ("help" ,"-h" ,"--help"): return print_help(module ,program)
  command ,rest = argv[0] ,argv[1:]

  if command == "list":
    if rest:
      print("Error: list is given no further arguments." ,file=sys.stderr)
      return 1
    for f in list__candidate(module):
      print(f.__name__ if is__test_function(f) else f"{f.__name__}  (malformed)")
    return 0

  if command == "run":
    name_list = rest if rest else None
    if name_list:
      known = {f.__name__ for f in list__candidate(module)}
      unknown = [n for n in name_list if n not in known]
      if unknown:
        print(f"Error: no test named {', '.join(unknown)} in {program}." ,file=sys.stderr)
        return 1
    return report(run(module ,name_list) ,program)

  print(f"Error: unknown command '{command}'." ,file=sys.stderr)
  print_help(module ,program)
  return 1
