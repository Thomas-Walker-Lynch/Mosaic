# -*- mode: python; coding: utf-8; python-indent-offset: 2; indent-tabs-mode: nil -*-
"""
Mosaic

A tool for hierarchical white box testing. Each piece of a program must have
integrity for the complete picture to emerge: with Mosaic we test the pieces,
then the communication between the pieces.

This is the Python half of Mosaic. The Java half is the jar beside it in the
promoted work product, and the two follow the same rules.

A test is a function that is given one argument named io, and passes when
it returns exactly True, raises nothing, and leaves nothing on stdout or
stderr. A test module ends with:

  if __name__ == "__main__":
    sys.exit(Mosaic.Testbench.CLI(sys.modules[__name__]))

Modules:
  Testbench   finds the test functions in a module, runs each, and reports
  IO          captures stdout and stderr, and feeds stdin, around a test
  Quantifier  all and exists over a list of conditions
  Logger      writes the output of a failing test to the test log
"""

from . import Quantifier
from . import Logger
from . import IO
from . import Testbench
