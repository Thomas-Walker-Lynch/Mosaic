# -*- mode: python; coding: utf-8; python-indent-offset: 2; indent-tabs-mode: nil -*-
"""
Quantifier

Mosaic.Quantifier: all and exists over lists of conditions of each length
up to three, with every mix of True and False, and with values that are
true but not True. Checked without the Testbench, which uses Quantifier.
"""

import sys ,itertools
import harness
from Mosaic import Quantifier

def check_all_empty():
  return Quantifier.all([]) is False

def check_all_each_mix():
  for n in (1 ,2 ,3):
    for condition_list in itertools.product((True ,False) ,repeat=n):
      if Quantifier.all(list(condition_list)) is not (False not in condition_list): return False
  return True

def check_exists_each_mix():
  if Quantifier.exists([]) is not False: return False
  for n in (1 ,2 ,3):
    for condition_list in itertools.product((True ,False) ,repeat=n):
      if Quantifier.exists(list(condition_list)) is not (True in condition_list): return False
  return True

def check_only_True_counts():
  return (
    Quantifier.all([True ,1]) is False
    and Quantifier.all([True ,"yes"]) is False
    and Quantifier.exists([1 ,"yes" ,[0]]) is False
    and Quantifier.exists([None ,True]) is True
  )

def check_all_given_generator():
  return Quantifier.all(c for c in (True ,True)) is True and Quantifier.all(c for c in ()) is False

def check_find():
  return (
    Quantifier.find([1 ,2 ,3 ,4] ,lambda x: x > 2) == 3
    and Quantifier.find([1 ,2] ,lambda x: x > 5) is None
  )

def check_all_set_false():
  condition_list = [True ,True ,True]
  Quantifier.all__set_false(condition_list)
  return condition_list == [False ,False ,False]

def check_all_set_true():
  condition_list = [False ,False ,False]
  Quantifier.all__set_true(condition_list)
  return condition_list == [True ,True ,True]

CHECK_LIST = [
  check_all_empty ,check_all_each_mix ,check_exists_each_mix ,check_only_True_counts
  ,check_all_given_generator ,check_find ,check_all_set_false ,check_all_set_true
]

if __name__ == "__main__":
  sys.exit(harness.CLI(CHECK_LIST ,__doc__))
