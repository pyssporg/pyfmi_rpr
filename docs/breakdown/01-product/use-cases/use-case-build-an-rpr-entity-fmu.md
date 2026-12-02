---
id: CP-004
type: capability
title: Use case: build an RPR entity FMU
summary: An integrator obtains one loadable RPR entity FMU for the bundled contract, with no architecture or part choice.
date: 2026-12-02
status: current
---

# Use case: build an RPR entity FMU

## Purpose

The simulation integrator starting from an RPR entity request uses this scenario
to know what one build returns and when a different entity needs a different
package; without it, the actor expects an architecture or part selector that the
product does not offer.

---

An integrator asks: “Give me the RPR entity FMU I can load in my master.”

The actor supplies an output location and may choose the artifact name and step
size. The product returns one packaged FMU for the bundled RPR v2 entity
contract, with `entityState` inputs, `peerState` outputs, and the deployment
parameters the master sets before initialization. The build entry point is
`CP-001`, and the artifact contract is `CP-003`.

Success is observable when the master loads the FMU as an FMI 2.0 Co-Simulation
slave and sees the declared entity interface. The actor may then configure the
endpoint and run the entity against a peer (`CP-006`).

The scenario strains when the actor wants a different entity contract, an
arbitrary architecture, or a caller-selected part: those are not product
choices, and a different entity needs a different producer or build. Changing
only the endpoint is deployment, not a rebuild (`CP-003`).
