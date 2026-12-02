---
id: CP-002
type: capability
title: Python representation
summary: "RPR payloads are generated protobuf messages with constructors, deterministic encoding, strict decoding and semantic validation"
date: 2026-12-02
status: current
---

# Python representation

## Purpose

A Python consumer uses this node to know what RPR data looks like and which
operations the helper surface promises, so it does not invent a parallel
message model or run `protoc` itself.

---

RPR payloads have exactly one Python form: the generated protobuf messages
re-exported from `pyfmi_rpr.messages`. The package defines no parallel message
model. `CP-001` owns the entry-point contract.

Message and enum types: `EntityIdentifier`, `EntityType`, `Marking`,
`BaseEntity`, `PhysicalEntity`, `Force`, `WorldLocation`, `Orientation`,
`Velocity`, `Acceleration`, `AngularVelocity`, `DeadReckoningParameters`,
`Spatial`, `DeadReckoningAlgorithm`, `Platform`, `Aircraft`, `PlatformKind`.
`MESSAGE_TYPES` names the constructible message classes. Constructor helpers
cover the same vocabulary.

Identity and force are required payload data; marking is not identity. The full
field rules live in `docs/rpr-mapping.md`, and `validate` reports every
violation of those rules.

Encoding is deterministic, so equal messages produce equal bytes. `decode` is
strict by default and rejects unknown fields with `RprUnknownFieldError`;
`strict=False` preserves them for re-encoding, and malformed wire data raises
`RprMalformedPayloadError` under the `RprDecodeError` base. `to_dict` and
`from_dict` use protobuf JSON.
