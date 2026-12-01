# -*- mode: python; coding: utf-8; python-indent-offset: 2; indent-tabs-mode: nil -*-
"""
Mosaic.Logger

Writes entries to the test log: the output a failing test left on a stream,
a message about a test, or an error with its traceback. Each entry starts
with a line holding the time in ISO 8601, UTC. Entries are appended.

The log is the file Mosaic_log.txt on the scratchpad of the current
directory, scratchpad/Mosaic_log.txt. When the current directory has no
scratchpad, the log is Mosaic_log.txt in the current directory. Assign a
path to filep__log to use another file; None returns to the default.

The Java Mosaic_Logger writes the same entries, by the same rule, to the
same file.
"""

import os ,sys ,datetime ,traceback

filep__log = None

# The process's stderr as it was when Mosaic was imported. A log that cannot
# be written is reported there, which a test's redirection does not reach.
# It is a duplicate of descriptor 2, taken before any test can redirect it.
try:
  stderr__original = open(os.dup(2) ,"w" ,encoding="utf-8" ,errors="backslashreplace" ,buffering=1)
except OSError:
  stderr__original = None


def time__ISO_8601():
  """The current time, UTC, as in 2026-12-01T06:24:00.123Z."""
  now = datetime.datetime.now(datetime.timezone.utc)
  return now.strftime("%Y-%m-%dT%H:%M:%S.") + f"{now.microsecond // 1000:03d}Z"

def filep__log__resolve():
  """The path the log is written to."""
  if filep__log is not None: return os.fspath(filep__log)
  if os.path.isdir("scratchpad"): return os.path.join("scratchpad" ,"Mosaic_log.txt")
  return "Mosaic_log.txt"

def head(test_name):
  return (
    "\n" + time__ISO_8601()
    + " -----------------------------------------------------------\n"
    + f"Test: {test_name}\n"
  )

def append(entry):
  path = filep__log__resolve()
  try:
    with open(path ,"a" ,encoding="utf-8" ,errors="backslashreplace") as f:
      f.write(entry)
  except OSError as e:
    if stderr__original is not None:
      print(f"Mosaic.Logger:: could not write the log {path}: {e}" ,file=stderr__original)

def output(test_name ,stream_name ,text):
  """Logs what a test left on a stream, such as stdout."""
  append(head(test_name) + f"Stream: {stream_name}\n" + "Output:\n" + text + "\n")

def message(test_name ,text):
  """Logs a message about a test."""
  append(head(test_name) + "Message:\n" + text + "\n")

def error(test_name ,text ,exception=None):
  """Logs a message and the traceback of an exception."""
  trace = ""
  if exception is not None:
    trace = "".join(traceback.format_exception(type(exception) ,exception ,exception.__traceback__))
  append(head(test_name) + "Message:\n" + text + "\n" + "Error:\n" + trace)
