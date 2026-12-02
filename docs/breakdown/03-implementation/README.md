# Implementation — how the package is built from modules to an FMU

This folder holds the code-level facts behind the RPR implementation: the one
build entry point, the Python module surface and the import boundaries that keep
the package a thin producer. A maintainer reads it before changing a module, not
before choosing a public entry point; the promise at the package boundary lives
one layer up.

## How to read this folder

Enter through this folder's `INDEX.md` — its generated `## Contents` lists the
direct children with one-line summaries — then open the leaf that owns the
concern. Start with the build entry point, then read the module surface and the
import boundaries it must respect.
