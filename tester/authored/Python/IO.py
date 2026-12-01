# -*- mode: python; coding: utf-8; python-indent-offset: 2; indent-tabs-mode: nil -*-
"""
IO

Mosaic.IO, at both levels: what is captured, giving input, clearing, and
that restore puts the streams and the descriptors back as they were.
Checked without the Testbench, which uses IO.

At the descriptor level the output and input of child processes are checked
too. At the stream level a child's output passes the capture, so the checks
there send a child's output to /dev/null rather than to the terminal.
"""

import sys ,os ,subprocess
import harness
from Mosaic.IO import IO

LEVEL_LIST = (True ,False)    # capture_descriptor

def fut():
  """The function under test: echoes two characters of stdin to stdout,
  two more to stderr, and returns the count of the characters left."""
  sys.stdout.write(sys.stdin.read(2))
  sys.stderr.write(sys.stdin.read(2))
  return len(sys.stdin.read())

def descriptor_identity(fd):
  s = os.fstat(fd)
  return (s.st_dev ,s.st_ino)

def check_fut_each_level():
  for level in LEVEL_LIST:
    io = IO(capture_descriptor=level)
    io.redirect()
    try:
      io.stdin__write("abcdefg")
      count = fut()
      out ,err = io.stdout__read() ,io.stderr__read()
    finally:
      io.restore()
    if (out ,err ,count) != ("ab" ,"cd" ,3): return False
  return True

def check_restore_streams():
  for level in LEVEL_LIST:
    before = (sys.stdin ,sys.stdout ,sys.stderr)
    io = IO(capture_descriptor=level)
    io.redirect()
    during = (sys.stdin ,sys.stdout ,sys.stderr)
    io.restore()
    after = (sys.stdin ,sys.stdout ,sys.stderr)
    if after != before or any(d is b for d ,b in zip(during ,before)): return False
  return True

def check_restore_descriptors():
  before = [descriptor_identity(fd) for fd in (0 ,1 ,2)]
  io = IO()
  io.redirect()
  during = [descriptor_identity(fd) for fd in (0 ,1 ,2)]
  io.restore()
  after = [descriptor_identity(fd) for fd in (0 ,1 ,2)]
  return after == before and all(d != b for d ,b in zip(during ,before))

def check_read_after_restore():
  with IO() as io:
    print("kept")
  return io.stdout__read() == "kept\n" and io.has__stdout() and not io.has__stderr()

def check_clear():
  for level in LEVEL_LIST:
    with IO(capture_descriptor=level) as io:
      print("out")
      print("err" ,file=sys.stderr)
      had = io.has__stdout() and io.has__stderr()
      io.clear()
      print("after")
      out ,err = io.stdout__read() ,io.stderr__read()
    if not had or out != "after\n" or err != "": return False
  return True

def check_stdin_empty_at_start():
  for level in LEVEL_LIST:
    with IO(capture_descriptor=level) as io:
      text = sys.stdin.read()
    if text != "": return False
  return True

def check_child_output_captured():
  with IO() as io:
    subprocess.run(["sh" ,"-c" ,"echo child out; echo child err >&2"])
    print("parent")
    out ,err = io.stdout__read() ,io.stderr__read()
  return out == "child out\nparent\n" and err == "child err\n"

def check_child_reads_stdin():
  with IO() as io:
    io.stdin__write("for the child\n")
    completed = subprocess.run(["cat"] ,stdout=subprocess.PIPE ,text=True)
  return completed.stdout == "for the child\n"

def check_old_stream_object_captured():
  """Text written through the stream object from before the redirection,
  still buffered at restore, lands in the capture."""
  with IO() as io:
    sys.__stdout__.write("through the old object\n")
  return io.stdout__read() == "through the old object\n"

def check_stream_level_misses_child():
  with IO(capture_descriptor=False) as io:
    subprocess.run(["sh" ,"-c" ,"echo child"] ,stdout=subprocess.DEVNULL)
    print("parent")
  return io.stdout__read() == "parent\n"

def check_nested():
  for level in LEVEL_LIST:
    with IO(capture_descriptor=level) as outer:
      print("outer 1")
      with IO(capture_descriptor=level) as inner:
        print("inner")
      print("outer 2")
    if outer.stdout__read() != "outer 1\nouter 2\n" or inner.stdout__read() != "inner\n": return False
  return True

def check_redirect_twice_refused():
  io = IO()
  io.redirect()
  try:
    io.redirect()
    return False
  except RuntimeError:
    return True
  finally:
    io.restore()

def check_restore_when_not_redirected():
  io = IO()
  io.restore()
  return io.stdout__read() == ""

CHECK_LIST = [
  check_fut_each_level ,check_restore_streams ,check_restore_descriptors
  ,check_read_after_restore ,check_clear ,check_stdin_empty_at_start
  ,check_child_output_captured ,check_child_reads_stdin ,check_old_stream_object_captured
  ,check_stream_level_misses_child ,check_nested ,check_redirect_twice_refused
  ,check_restore_when_not_redirected
]

if __name__ == "__main__":
  sys.exit(harness.CLI(CHECK_LIST ,__doc__))
