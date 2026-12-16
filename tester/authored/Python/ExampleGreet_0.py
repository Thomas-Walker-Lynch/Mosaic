#!/usr/bin/env -S python3 -B
# -*- mode: python; coding: utf-8; python-indent-offset: 2; indent-tabs-mode: nil -*-
"""
ExampleGreet_0

The skeleton's own test, which test_all runs first. ExampleGreet is
Harmony's example: two single-file C modules, Math and Greeter, and a
program, hello, that uses them, built by the make build component. When a
fresh clone builds, promotes and passes this test, the skeleton works on
this machine: the role shells and their paths, the build and promote tools,
the C tool chain, and the Mosaic link. When it fails, the fault is in one of
those, not in the project. tester/authored/Java/ExampleGreet_0.java is the
same test in Java.

It is also an example of a Mosaic test in Python:

  1. Each test function is given io, a Mosaic.IO that the Testbench has
     already pointed at a capture, at the descriptor level. hello is a child
     process; it inherits descriptors 1 and 2, so what it writes lands in
     the capture, read back with io.stdout__read() and io.stderr__read().
     The test then calls io.clear(), because the Testbench fails a test that
     leaves output behind.

  2. The output is checked with regular expressions, not compared with a
     fixed string. The test reads the count hello reports and checks that
     the greetings count from 1 up to it, which is what Math and Greeter
     compute. Spacing, or wording around the numbers, can change without
     breaking the test, while a wrong count or a missed greeting is caught.

  3. Each check is a (label ,value) pair. A check that fails is named in the
     test log, tester/scratchpad/Mosaic_log.txt, so a failure says which
     check it was.

The test reads what was promoted, consumer/ExampleGreet/, and uses nothing
of the project but its name, so it is the same in every project made from
the skeleton.
"""

import sys ,os ,re ,stat ,subprocess

import Mosaic

# this file is $REPO_HOME/tester/authored/Python/ExampleGreet_0.py
DIRPA__REPO_HOME = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
DIRPA__EXAMPLE = os.path.join(DIRPA__REPO_HOME ,"consumer" ,"ExampleGreet")

# "Calculated base loop count: 3": the count, and nothing else on the line
PATTERN_COUNT = re.compile(r"^\s*Calculated base loop count:\s*(\d+)\s*$" ,re.MULTILINE)
# "Hello iteration: 2": one greeting, by its number
PATTERN_GREETING = re.compile(r"^\s*Hello iteration:\s*(\d+)\s*$" ,re.MULTILINE)
# Math.add(1 ,2), as hello.CLI.c computes the count
COUNT_EXPECTED = 3


def all__logged(test_name ,list_check):
  """True when every (label ,value) check is exactly True. Each that is not
  is named in the test log."""
  for label ,value in list_check:
    if value is not True: Mosaic.Logger.message(test_name ,f"check failed: {label}")
  return Mosaic.Quantifier.all([value is True for label ,value in list_check])

def name__library():
  """The library's name as Harmony.mk makes it: the project's name, '-' as '_'."""
  project = os.environ.get("PROJECT") or os.path.basename(DIRPA__REPO_HOME)
  return "lib" + project.replace("-" ,"_") + ".a"

def is__file(name ,is__executable=False):
  path = os.path.join(DIRPA__EXAMPLE ,name)
  if not os.path.isfile(path): return False
  return not is__executable or bool(os.stat(path).st_mode & stat.S_IXUSR)


def test_promoted_0(io):
  """Promote write put the program, the library and the module sources in consumer/."""
  return all__logged("test_promoted_0" ,[
    ("consumer/ExampleGreet/hello, executable" ,is__file("hello" ,True))
    ,(f"consumer/ExampleGreet/{name__library()}" ,is__file(name__library()))
    ,("consumer/ExampleGreet/Math.lib.c" ,is__file("Math.lib.c"))
    ,("consumer/ExampleGreet/Greeter.lib.c" ,is__file("Greeter.lib.c"))
  ])

def test_hello_0(io):
  """hello runs, and greets as many times as the count it reports."""
  try:
    status = subprocess.run([os.path.join(DIRPA__EXAMPLE ,"hello")] ,stdin=subprocess.DEVNULL ,timeout=10).returncode
  except (OSError ,subprocess.TimeoutExpired) as e:
    Mosaic.Logger.message("test_hello_0" ,f"hello did not run: {e}")
    return False
  out = io.stdout__read()
  err = io.stderr__read()
  io.clear()
  found = PATTERN_COUNT.search(out)
  count = int(found.group(1)) if found else None
  list_greeting = [int(n) for n in PATTERN_GREETING.findall(out)]
  return all__logged("test_hello_0" ,[
    ("exit status 0" ,status == 0)
    ,("nothing on stderr" ,err == "")
    ,("a line giving the count" ,found is not None)
    ,(f"the count is {COUNT_EXPECTED}, from Math" ,count == COUNT_EXPECTED)
    ,("greetings 1 to the count, from Greeter" ,count is not None and list_greeting == list(range(1 ,count + 1)))
    ,("no other line" ,len([l for l in out.splitlines() if l.strip()]) == 1 + len(list_greeting))
  ])


if __name__ == "__main__":
  sys.exit(Mosaic.Testbench.CLI(sys.modules[__name__]))
