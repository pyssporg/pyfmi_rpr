---
id: CP-006
type: capability
title: Use case: deploy an RPR entity FMU against a peer
summary: A simulation integrator configures the FMU's endpoint parameters and exchanges entity and peer state with another FMU.
date: 2026-12-02
status: current
---

# Use case: deploy an RPR entity FMU against a peer

## Purpose

The simulation integrator deploying an RPR entity uses this scenario to know
which runtime choices are parameters and which require a different artifact;
without it, deployment is mistaken for a rebuild.

---

An integrator asks: “Run this RPR entity against a peer at the endpoint I
choose.”

The actor loads the FMU into a master, sets `transport`, `local_address` and
`peer_address` before initialization, and exchanges the entity's published state
with another FMU. The artifact exposes the entity and peer state interfaces;
`CP-003` owns that contract.

Success is observable when the FMU initializes with the selected endpoint and
the master exchanges entity and peer state over the configured transport. The
endpoint is deployment data, so the same artifact can be used at a different
address without rebuilding.

The scenario strains when the actor expects the package to own transport,
schedule steps, or bridge live traffic: those are outside the product, and the
transport and its failure behavior belong to `pyfmi_interop`. The `identity`
frame mode passes values through; an `exact` frame mode is refused rather than
approximated (`CP-001`).
