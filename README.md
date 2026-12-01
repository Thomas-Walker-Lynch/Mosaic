# Mosaic

A tool for hierarchical white box testing, in Java and in Python.

Each piece of a program must have integrity for the complete picture to emerge. With Mosaic we test the pieces, then the communication between the pieces.

A test is a function given one argument, `io`, through which it reads what the function under test wrote and gives it input. The Testbench runs each test, and counts it as passing only when it returns exactly true, raises nothing, and leaves nothing on stdout or stderr. The Java and Python implementations follow the same rules and write the same test log.

## Building

Mosaic is a project on the Harmony skeleton. After cloning, build the work product in the developer role:

```
> cd Mosaic
> ./setup developer
> build "*"
> promote write
> exit
```

This puts the Java library at `consumer/Java/Mosaic.jar` and the Python package at `consumer/Python/Mosaic/`. The Java half needs a JDK; see `shared/project-dependency/Java.org`. The Python half needs only Python 3.

To run Mosaic's own regression tests:

```
> ./setup tester
> test_all run
```

## Viewing the Documentation

The documents are HTML written against the RT-Style library. With nothing set up, a document loads RT-Style from https://style.ReasoningTechnology.com, so it formats whenever the machine is online.

To read offline, or against a local copy of RT-Style, put a built RT-Style project on the machine and open its consumer/Manuscript/setup.html once in Chrome, from disk. Chrome then loads RT-Style from that copy for every local document.

Start with `document/introduction_Mosaic.html`. `document/writing_test.html` is the manual for writing tests, and `document/introduction_structured-testing.html` explains the approach to testing that Mosaic serves.
