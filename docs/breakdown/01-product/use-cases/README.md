# Product use cases — what an actor does with pyfmi_rpr

This folder holds the actor-visible scenarios the product must preserve: an
integrator builds the RPR entity FMU, a Python producer works with RPR payloads,
and a simulation integrator deploys the artifact against a peer. Each leaf keeps
the actor's goal, the observable outcome, and where the scenario strains; the
capability and requirement leaves hold the promises themselves.

## How to read this folder

Enter through this folder's `INDEX.md`; its generated `## Contents` lists the
direct children with one-line summaries. Open the scenario that matches the
actor's task, then follow its cited capability when the promise itself matters.
