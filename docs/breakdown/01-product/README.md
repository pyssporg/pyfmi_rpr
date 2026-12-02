# 01-product — what pyfmi_rpr promises an actor

This folder turns the intent's goal into the product layer for `pyfmi_rpr`: the
actor-visible use cases, the requirements that bound a build, and the capability
leaves that own the public surface, the Python payload representation and the
built FMU. An integrator reads it to know which entry points and artifact
properties are compatibility commitments; implementation choices start one
layer down.

## How to read this folder

Enter through this folder's `INDEX.md`; its generated `## Contents` lists the
direct children with one-line summaries. Start with the use case that matches
the actor's task, then follow the cited capability or requirement when the
promise itself matters. Open [`use-cases/INDEX.md`](use-cases/INDEX.md) for the
scenario set.
