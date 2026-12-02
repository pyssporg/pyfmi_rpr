# Architecture — how pyfmi_rpr defines and delegates the RPR contract

This folder holds the organizing design behind the RPR attribute contract and
the FMU build: which attributes are exposed, where schema authority sits, how
the wrapper delegates to `pyfmi_interop`, and why the public surface has this
shape. It stays at boundaries and decisions; concrete modules, functions and
build steps live in [`../03-implementation/INDEX.md`](../03-implementation/INDEX.md).

## How to read this folder

Enter through this folder's `INDEX.md`, whose generated `## Contents` lists the
direct children with one-line summaries, then open the leaf that owns the
concern.
