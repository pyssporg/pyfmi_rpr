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
re-exported from `pyfmi_rpr.messages`; the package adds no parallel dataclasses.
`CP-001` owns the entry-point contract.

Message and enum types: `EntityIdentifier`, `EntityType`, `Marking`,
`BaseEntity`, `PhysicalEntity`, `Force`, `WorldLocation`, `Orientation`,
`Velocity`, `Acceleration`, `AngularVelocity`, `DeadReckoningParameters`,
`Spatial`, `DeadReckoningAlgorithm`, `Platform`, `Aircraft`, `PlatformKind`.
`MESSAGE_TYPES` names the constructible message classes.

Constructor helpers: `entity_identifier`, `entity_type`, `marking`,
`base_entity`, `world_location`, `orientation`, `velocity`, `acceleration`,
`angular_velocity`, `dead_reckoning`, `spatial`, `spatial_ecef`,
`physical_entity`, `entity_state`, `platform`, `aircraft`, `aircraft_entity`.

Identity and force have no defaults. `entity_identifier` takes `site`,
`application` and `entity`; `entity_type` takes `kind`, `domain` and `country`,
with `category`, `subcategory`, `specific` and `extra` defaulting to zero;
`base_entity` and `entity_state` require `force`. Marking is not identity.

Encoding is deterministic, so equal messages produce equal bytes. `decode` is
strict by default and rejects unknown fields with `RprUnknownFieldError`;
`strict=False` preserves them for re-encoding, and malformed wire data raises
`RprMalformedPayloadError` under the `RprDecodeError` base. `to_dict` and
`from_dict` use protobuf JSON, and `validate` returns every violation of the
semantic rules in `docs/rpr-mapping.md`.
