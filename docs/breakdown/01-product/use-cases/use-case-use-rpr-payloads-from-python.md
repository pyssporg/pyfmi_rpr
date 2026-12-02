---
id: CP-005
type: capability
title: Use case: use RPR payloads from Python
summary: A Python producer constructs, validates, encodes and decodes RPR payloads without running protoc.
date: 2026-12-02
status: current
---

# Use case: use RPR payloads from Python

## Purpose

The Python producer uses this scenario to know it can work with RPR payloads
without generating bindings itself; without it, it may build a parallel model
that drifts from the wire contract.

---

A producer asks: “Give me the RPR payload as Python objects I can fill, check
and encode.”

The actor receives the generated protobuf message types and helper
constructors. It can populate an entity, validate the semantic rules, encode the
payload, and decode it back; strict decoding rejects fields the package does not
know. The representation promise is `CP-002`, and the semantic rules live in
`docs/rpr-mapping.md`.

Success is observable when the actor can construct a representative entity,
validate it, encode it, and decode the same values without invoking `protoc` or
installing a separate schema package.

The scenario strains when the actor wants a hand-written dataclass model or an
unvalidated free-form payload: the product keeps one generated Python form, and
the mapping rules are the contract. A field the bundled definition cannot
represent stays outside the helper surface (`CP-002`).



TODO: look over this and enable using the pyfmi_interfaces python export