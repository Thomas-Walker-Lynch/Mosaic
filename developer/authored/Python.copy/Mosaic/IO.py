# -*- mode: python; coding: utf-8; python-indent-offset: 2; indent-tabs-mode: nil -*-
"""
Mosaic.IO

Redirects stdout, stderr and stdin around a test, so that a test can check
what the function under test wrote and give it input, and so that the
Testbench can fail a test that leaves output behind.

Python programs write in two ways. Most code writes through the stream
objects sys.stdout and sys.stderr. A child process, a C extension, or code
holding the stream objects from before the redirection writes to the file
descriptors 1 and 2 beneath them. An IO captures at one of two levels:

  descriptor  (the default) Descriptors 0, 1 and 2 are pointed at temporary
              files with os.dup2, and sys.stdin, sys.stdout and sys.stderr
              are replaced by streams on those descriptors. Everything the
              process and its children write is captured, in the order it
              was written. A child process reads the input given with
              stdin__write.

  stream      sys.stdin, sys.stdout and sys.stderr are replaced by in-memory
              buffers, and the descriptors are left alone. What a child
              process writes goes past the capture to the terminal.

  io = IO()                  # descriptor level
  io = IO(capture_descriptor=False)   # stream level

  io.redirect()
  try:
    ...                      # the function under test runs here
  finally:
    io.restore()

An IO is also a context manager: 'with IO() as io:' redirects on entry and
restores on exit. After restore, stdout__read and stderr__read give what was
captured up to the restore.

The Java Mosaic_IO captures at the stream level only: Java has no portable
way to redirect descriptors.
"""

import sys ,os ,io as io_library ,tempfile

DESCRIPTOR_LIST = (0 ,1 ,2)


def text_writer__make(fd):
  """A text stream that passes each write straight to the descriptor, with
  no buffer of its own, so its output and a child's interleave in order."""
  raw = io_library.FileIO(fd ,"w" ,closefd=False)
  return io_library.TextIOWrapper(raw ,encoding="utf-8" ,errors="backslashreplace" ,write_through=True)

def text_reader__make(fd):
  raw = io_library.FileIO(fd ,"r" ,closefd=False)
  return io_library.TextIOWrapper(io_library.BufferedReader(raw) ,encoding="utf-8" ,errors="replace")

def flush_quietly(stream):
  try:
    if stream is not None: stream.flush()
  except Exception:
    pass

def file_read(fd):
  """The whole content of the file open on fd, read without moving the
  file offset, which the redirected descriptor shares."""
  size = os.fstat(fd).st_size
  data = os.pread(fd ,size ,0) if size else b""
  return data.decode("utf-8" ,errors="replace")

def file_empty(fd):
  os.ftruncate(fd ,0)
  os.lseek(fd ,0 ,os.SEEK_SET)


class IO:

  def __init__(self ,capture_descriptor=True):
    self.capture_descriptor = capture_descriptor
    self.is__redirected = False
    self.stream_saved = None
    self.descriptor_saved = {}
    self.descriptor_file = {}
    self.buffer = {}
    self.stdout_text = ""
    self.stderr_text = ""

  # ----------------------------------------
  # redirecting and restoring

  def redirect(self):
    """Points stdin, stdout and stderr at the capture, with stdin empty.
    Raises an exception, with everything put back, when it cannot."""
    if self.is__redirected:
      raise RuntimeError("Mosaic.IO: already redirected")
    flush_quietly(sys.stdout)
    flush_quietly(sys.stderr)
    self.stream_saved = (sys.stdin ,sys.stdout ,sys.stderr)
    self.stdout_text = ""
    self.stderr_text = ""
    try:
      if self.capture_descriptor:
        for fd in DESCRIPTOR_LIST:
          try:
            self.descriptor_saved[fd] = os.dup(fd)
          except OSError:
            self.descriptor_saved[fd] = None   # the descriptor was not open
        for fd in DESCRIPTOR_LIST:
          self.descriptor_file[fd] = tempfile.TemporaryFile()
          os.dup2(self.descriptor_file[fd].fileno() ,fd)
        sys.stdin = text_reader__make(0)
        sys.stdout = text_writer__make(1)
        sys.stderr = text_writer__make(2)
      else:
        self.buffer = {0: io_library.StringIO("") ,1: io_library.StringIO() ,2: io_library.StringIO()}
        sys.stdin ,sys.stdout ,sys.stderr = self.buffer[0] ,self.buffer[1] ,self.buffer[2]
      self.is__redirected = True
    except BaseException:
      self.is__redirected = True
      self.restore()
      raise
    return True

  def restore(self):
    """Puts stdin, stdout and stderr back as they were before redirect, and
    keeps what was captured for stdout__read and stderr__read. Restoring when
    not redirected does nothing."""
    if not self.is__redirected: return
    stdin_saved ,stdout_saved ,stderr_saved = self.stream_saved
    try:
      # A stream object from before the redirection may hold buffered text;
      # flushed now, it lands in the capture, where it was written.
      flush_quietly(stdout_saved)
      flush_quietly(stderr_saved)
      flush_quietly(sys.stdout)
      flush_quietly(sys.stderr)
      try:
        self.stdout_text = self.text__read(1)
        self.stderr_text = self.text__read(2)
      except Exception:
        pass
    finally:
      sys.stdin ,sys.stdout ,sys.stderr = stdin_saved ,stdout_saved ,stderr_saved
      for fd in DESCRIPTOR_LIST:
        if fd not in self.descriptor_saved: continue
        saved = self.descriptor_saved[fd]
        try:
          if saved is None: os.close(fd)
          else: os.dup2(saved ,fd)
        except OSError:
          pass
        if saved is not None:
          try: os.close(saved)
          except OSError: pass
      for f in self.descriptor_file.values():
        try: f.close()
        except Exception: pass
      self.descriptor_saved = {}
      self.descriptor_file = {}
      self.buffer = {}
      self.is__redirected = False

  def __enter__(self):
    self.redirect()
    return self

  def __exit__(self ,exception_type ,exception ,traceback):
    self.restore()
    return False

  # ----------------------------------------
  # what was captured

  def text__read(self ,fd):
    if not self.is__redirected:
      return self.stdout_text if fd == 1 else self.stderr_text
    if self.capture_descriptor:
      flush_quietly(sys.stdout if fd == 1 else sys.stderr)
      return file_read(self.descriptor_file[fd].fileno())
    return self.buffer[fd].getvalue()

  def stdout__read(self):
    """What has been written to stdout since redirect or the last clear."""
    return self.text__read(1)

  def stderr__read(self):
    """What has been written to stderr since redirect or the last clear."""
    return self.text__read(2)

  def has__stdout(self):
    return len(self.stdout__read()) > 0

  def has__stderr(self):
    return len(self.stderr__read()) > 0

  # ----------------------------------------
  # changing the capture

  def stdin__write(self ,text):
    """Replaces what is waiting on stdin with text. Python code reads it
    through sys.stdin, and at the descriptor level so does a child process;
    what one reader consumes the other does not see again."""
    if not self.is__redirected:
      raise RuntimeError("Mosaic.IO: stdin__write before redirect")
    if self.capture_descriptor:
      fd = self.descriptor_file[0].fileno()
      os.ftruncate(fd ,0)
      os.pwrite(fd ,text.encode("utf-8") ,0)
      os.lseek(fd ,0 ,os.SEEK_SET)
      sys.stdin = text_reader__make(0)
    else:
      self.buffer[0] = io_library.StringIO(text)
      sys.stdin = self.buffer[0]

  def clear(self):
    """Empties the captured stdout and stderr, and stdin. A test that has
    checked the output of the function under test clears it, so that the
    Testbench does not take it for output the test left behind."""
    if not self.is__redirected:
      self.stdout_text = ""
      self.stderr_text = ""
      return
    if self.capture_descriptor:
      flush_quietly(sys.stdout)
      flush_quietly(sys.stderr)
      for fd in DESCRIPTOR_LIST: file_empty(self.descriptor_file[fd].fileno())
      sys.stdin = text_reader__make(0)
    else:
      for fd in (1 ,2):
        self.buffer[fd].seek(0)
        self.buffer[fd].truncate()
      self.buffer[0] = io_library.StringIO("")
      sys.stdin = self.buffer[0]
