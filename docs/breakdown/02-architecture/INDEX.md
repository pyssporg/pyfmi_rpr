---
title: Architecture
summary: The high-level organizing decisions behind the RPR attribute contract, schema authority, delegation and public-surface rationale.
---

# Architecture

## Contents

<!-- pb:index:start -->
<!-- GENERATED FILE — do not edit. Regenerate with `pb registers`. -->
- **INFO-002** [Attribute contract](attribute-contract.md) — Which RPR attributes the FMU exposes, the flat port to payload projection, and the leaves the dialect omits
- **INFO-003** [Wire schema](wire-schema.md) — The RPR payload is rpr.v2.PhysicalEntity, and the schema inside a built FMU is the authority for that build
- **INFO-004** [Thin wrapper](thin-wrapper.md) — RprSerialization selects the RPR payload and one build path; generic generation, codec, framing and packaging belong to pyfmi_interop
- **INFO-005** [Interface rationale](interface-rationale.md) — Why the public surface is attribute-first, has one build path, exposes two levels of use and delegates rather than duplicates
<!-- pb:index:end -->
