# -*- mode: python; coding: utf-8; python-indent-offset: 2; indent-tabs-mode: nil -*-
"""
Mosaic.Quantifier

Quantifiers over a list of conditions, as a test gathers them. A condition
holds only when it is exactly True: 1, a non-empty string, or any other
value Python would treat as true in an if statement does not count.

all of an empty list is false, unlike Python's built-in all(). A test that
checked nothing has not passed.
"""

import builtins


def find(element_list ,predicate):
  """The first element for which predicate returns a true value, None when
  there is none."""
  for element in element_list:
    if predicate(element): return element
  return None

def exists(element_list):
  """True when some element is exactly True."""
  return builtins.any(element is True for element in element_list)

def all(element_list):
  """True when the list is not empty and every element is exactly True."""
  element_list = list(element_list)
  return len(element_list) > 0 and builtins.all(element is True for element in element_list)

def all__set_false(condition_list):
  """Sets every element of the list to False, in place."""
  for i in range(len(condition_list)): condition_list[i] = False

def all__set_true(condition_list):
  """Sets every element of the list to True, in place."""
  for i in range(len(condition_list)): condition_list[i] = True
