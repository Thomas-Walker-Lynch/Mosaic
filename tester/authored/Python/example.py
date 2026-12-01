# -*- mode: python; coding: utf-8; python-indent-offset: 2; indent-tabs-mode: nil -*-
"""
example

A test module written as a user of Mosaic writes one, run through the
Testbench's own command line. Each function given the one argument io is a
test. The functions under test are defined here, where a real test module
would import them from the program it tests.
"""

import sys ,subprocess
import Mosaic
from Mosaic import Quantifier

# ----------------------------------------
# functions under test

def greet(name):
  print(f"hello {name}")

def warn(text):
  print(f"warning: {text}" ,file=sys.stderr)

def line_count():
  """Counts the lines on stdin."""
  return len(sys.stdin.read().splitlines())

def tool_run(text):
  """Runs a child process that writes text, as a program under test might."""
  subprocess.run(["echo" ,text])

# ----------------------------------------
# tests

def test_Quantifier(io):
  condition_list = [False] * 3
  condition_list[0] = Quantifier.all([True ,True])
  condition_list[1] = not Quantifier.all([])
  condition_list[2] = Quantifier.exists([False ,True])
  return Quantifier.all(condition_list)

def test_greet(io):
  greet("Mosaic")
  is__right = io.stdout__read() == "hello Mosaic\n"
  io.clear()
  return is__right

def test_warn(io):
  warn("low disk")
  is__right = io.stderr__read() == "warning: low disk\n" and not io.has__stdout()
  io.clear()
  return is__right

def test_line_count(io):
  io.stdin__write("one\ntwo\nthree\n")
  return line_count() == 3

def test_tool_run(io):
  tool_run("from the child")
  is__right = io.stdout__read() == "from the child\n"
  io.clear()
  return is__right

if __name__ == "__main__":
  sys.exit(Mosaic.Testbench.CLI(sys.modules[__name__]))
