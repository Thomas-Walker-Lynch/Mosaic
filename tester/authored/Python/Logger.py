# -*- mode: python; coding: utf-8; python-indent-offset: 2; indent-tabs-mode: nil -*-
"""
Logger

Mosaic.Logger: the form of each kind of entry, appending, and the rule that
picks the log file. Each check works in a temporary directory, so the real
test log is not touched.
"""

import sys ,os ,re ,tempfile
import harness
from Mosaic import Logger

TIME_LINE = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z -+$")

class InTemporaryDirectory:
  """Runs the body in a new temporary directory, with the default log."""
  def __enter__(self):
    self.cwd = os.getcwd()
    self.temporary = tempfile.TemporaryDirectory()
    os.chdir(self.temporary.name)
    Logger.filep__log = None
    return self.temporary.name
  def __exit__(self ,*exception):
    os.chdir(self.cwd)
    Logger.filep__log = None
    self.temporary.cleanup()
    return False

def read(path):
  with open(path ,encoding="utf-8") as f: return f.read()

def check_time_form():
  return TIME_LINE.match(Logger.time__ISO_8601() + " ---") is not None

def check_default_without_scratchpad():
  with InTemporaryDirectory():
    return Logger.filep__log__resolve() == "Mosaic_log.txt"

def check_default_with_scratchpad():
  with InTemporaryDirectory():
    os.mkdir("scratchpad")
    return Logger.filep__log__resolve() == os.path.join("scratchpad" ,"Mosaic_log.txt")

def check_given_path():
  with InTemporaryDirectory() as directory:
    Logger.filep__log = os.path.join(directory ,"other.txt")
    Logger.message("t" ,"m")
    return os.path.isfile("other.txt") and not os.path.exists("Mosaic_log.txt")

def check_message():
  with InTemporaryDirectory():
    Logger.message("test_a" ,"a message")
    line = read("Mosaic_log.txt").split("\n")
    return (
      line[0] == "" and TIME_LINE.match(line[1]) is not None
      and line[2:5] == ["Test: test_a" ,"Message:" ,"a message"]
    )

def check_output():
  with InTemporaryDirectory():
    Logger.output("test_b" ,"stdout" ,"left behind")
    line = read("Mosaic_log.txt").split("\n")
    return line[2:6] == ["Test: test_b" ,"Stream: stdout" ,"Output:" ,"left behind"]

def check_error():
  with InTemporaryDirectory():
    try:
      raise ValueError("on purpose")
    except ValueError as e:
      Logger.error("test_c" ,"it raised" ,e)
    text = read("Mosaic_log.txt")
    return (
      "Test: test_c\nMessage:\nit raised\nError:\nTraceback" in text
      and "ValueError: on purpose" in text
    )

def check_append():
  with InTemporaryDirectory():
    Logger.message("one" ,"1")
    Logger.message("two" ,"2")
    text = read("Mosaic_log.txt")
    return text.index("Test: one") < text.index("Test: two")

CHECK_LIST = [
  check_time_form ,check_default_without_scratchpad ,check_default_with_scratchpad
  ,check_given_path ,check_message ,check_output ,check_error ,check_append
]

if __name__ == "__main__":
  sys.exit(harness.CLI(CHECK_LIST ,__doc__))
