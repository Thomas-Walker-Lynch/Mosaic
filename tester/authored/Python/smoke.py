# -*- mode: python; coding: utf-8; python-indent-offset: 2; indent-tabs-mode: nil -*-
"""
smoke

Plug it in, see if there is smoke. The Mosaic package imports, and has its
four modules.
"""

import sys
import harness

def check_import():
  import Mosaic
  return all(hasattr(Mosaic ,name) for name in ("Testbench" ,"IO" ,"Quantifier" ,"Logger"))

def check_package_place():
  """The package comes from consumer/, the promoted work product."""
  import Mosaic
  return "consumer" in Mosaic.__file__.split("/")

CHECK_LIST = [check_import ,check_package_place]

if __name__ == "__main__":
  sys.exit(harness.CLI(CHECK_LIST ,__doc__))
