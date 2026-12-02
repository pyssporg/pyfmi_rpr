# Architecture — how pyfmi_rpr defines and delegates the RPR contract

This folder holds the architectural decisions behind the RPR attribute contract
and the FMU build: which attributes are exposed, where the wire schema comes
from, how the wrapper delegates to `pyfmi_interop`, and why the public surface
has this shape.

## How to read this folder

Enter through this folder's `INDEX.md`, whose generated `## Contents` lists the
direct children with one-line summaries, then open the leaf that owns the
concern.
