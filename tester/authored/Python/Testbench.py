# -*- mode: python; coding: utf-8; python-indent-offset: 2; indent-tabs-mode: nil -*-
"""
Testbench

Mosaic.Testbench, checked without running itself on its own tests: which
functions are tests, what each way of failing is reported as, the order of
the tests, and report's summary and exit status. The mock tests are the
functions mock_* below, gathered into modules made for each check.
"""

import sys ,os ,types ,subprocess ,tempfile
import harness
from Mosaic import Testbench ,Logger
from Mosaic.IO import IO

# ----------------------------------------
# mock tests

def mock_pass(io): return True
def mock_false(io): return False
def mock_one(io): return 1
def mock_none(io): pass
def mock_raise(io): raise ValueError("on purpose")
def mock_exit(io): sys.exit(0)
def mock_stdout(io):
  print("left behind")
  return True
def mock_stderr(io):
  print("left behind" ,file=sys.stderr)
  return True
def mock_child(io):
  subprocess.run(["echo" ,"from a child"])
  return True
def mock_checked_and_cleared(io):
  print("the fut's output")
  is__right = io.stdout__read() == "the fut's output\n"
  io.clear()
  return is__right
def mock_reads_stdin(io):
  io.stdin__write("given\n")
  return input() == "given"
def mock_two_argument(io ,other): return True
def mock_misnamed(x): return True

def module_make(name ,function_list):
  """A module holding the functions, as though they were defined in it."""
  module = types.ModuleType(name)
  for f in function_list:
    g = types.FunctionType(f.__code__ ,f.__globals__ ,f.__name__ ,f.__defaults__ ,f.__closure__)
    g.__module__ = name
    setattr(module ,f.__name__ ,g)
  return module

def problem(function):
  return Testbench.run_test(function).problem_list

# ----------------------------------------
# checks

def check_is_test_function():
  return (
    Testbench.is__test_function(mock_pass) is True
    and Testbench.is__test_function(mock_two_argument) is False
    and Testbench.is__test_function(mock_misnamed) is False
    and Testbench.is__test_function(print) is False
  )

def check_pass():
  return problem(mock_pass) == []

def check_return_value():
  return (
    problem(mock_false) == ["returned False, not True"]
    and problem(mock_one) == ["returned 1, not True"]
    and problem(mock_none) == ["returned None, not True"]
  )

def check_raise():
  result = Testbench.run_test(mock_raise)
  return result.problem_list == ["raised ValueError: on purpose"] and isinstance(result.exception ,ValueError)

def check_exit():
  return problem(mock_exit) == ["raised SystemExit: 0"]

def check_output_left():
  result = Testbench.run_test(mock_stdout)
  return (
    result.problem_list == ["left output on stdout"] and result.stdout_text == "left behind\n"
    and problem(mock_stderr) == ["left output on stderr"]
  )

def check_child_output_left():
  return problem(mock_child) == ["left output on stdout"]

def check_child_output_passes_stream_level():
  """At the stream level the child's output is not seen; it is sent to
  /dev/null here so it does not reach the terminal."""
  def mock_child_quiet(io):
    subprocess.run(["echo" ,"from a child"] ,stdout=subprocess.DEVNULL)
    return True
  return Testbench.run_test(mock_child_quiet ,IO(capture_descriptor=False)).problem_list == []

def check_cleared():
  return problem(mock_checked_and_cleared) == [] and problem(mock_reads_stdin) == []

def check_malformed():
  return problem(mock_two_argument) == ["malformed: a test is given exactly one argument, named io"]

def check_streams_restored():
  before = (sys.stdin ,sys.stdout ,sys.stderr)
  for f in (mock_pass ,mock_raise ,mock_stdout ,mock_exit):
    Testbench.run_test(f)
  return (sys.stdin ,sys.stdout ,sys.stderr) == before

def check_discovery_and_order():
  def helper(a ,b): return True
  def test_malformed(x): return True
  module = module_make("mock_module" ,[mock_stdout ,helper ,mock_pass ,test_malformed])
  # source order is the order of the definitions above, not of the list given
  test = [f.__name__ for f in Testbench.list__test_function(module)]
  candidate = [f.__name__ for f in Testbench.list__candidate(module)]
  return test == ["mock_pass" ,"mock_stdout"] and candidate == ["mock_pass" ,"mock_stdout" ,"test_malformed"]

def check_imported_function_not_a_test():
  module = types.ModuleType("mock_module")
  module.mock_pass = mock_pass     # defined in this module, not in mock_module
  return Testbench.list__test_function(module) == []

def check_run_named():
  module = module_make("mock_module" ,[mock_pass ,mock_false])
  result = Testbench.run(module ,["mock_false"])
  return [r.name for r in result] == ["mock_false"]

def report_run(list__result):
  """report's status and printed text, with the log sent to a temporary file."""
  with tempfile.TemporaryDirectory() as directory:
    Logger.filep__log = os.path.join(directory ,"log.txt")
    try:
      with IO() as io:
        status = Testbench.report(list__result ,"mock")
      log = open(Logger.filep__log).read() if os.path.exists(Logger.filep__log) else ""
    finally:
      Logger.filep__log = None
  return status ,io.stdout__read() ,log

def check_report_all_passed():
  status ,text ,log = report_run([Testbench.run_test(mock_pass)])
  return status == 0 and "  passed    mock_pass" in text and "     1  passed" in text and log == ""

def check_report_failure():
  status ,text ,log = report_run([Testbench.run_test(f) for f in (mock_pass ,mock_raise ,mock_stdout)])
  return (
    status == 1
    and "  failed    mock_raise  (raised ValueError: on purpose)" in text
    and "     3  tests run" in text and "     2  failed" in text
    and "Test: mock_raise" in log and "ValueError: on purpose" in log
    and "Test: mock_stdout\nStream: stdout\nOutput:\nleft behind\n" in log
  )

def check_report_nothing_run():
  status ,text ,log = report_run([])
  return status == 1 and "no tests were found" in text

CHECK_LIST = [
  check_is_test_function ,check_pass ,check_return_value ,check_raise ,check_exit
  ,check_output_left ,check_child_output_left ,check_child_output_passes_stream_level
  ,check_cleared ,check_malformed ,check_streams_restored ,check_discovery_and_order
  ,check_imported_function_not_a_test ,check_run_named ,check_report_all_passed
  ,check_report_failure ,check_report_nothing_run
]

if __name__ == "__main__":
  sys.exit(harness.CLI(CHECK_LIST ,__doc__))
