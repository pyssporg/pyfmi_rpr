---
title: Architecture
summary: The architectural decisions that fix the RPR attribute contract, the wire schema source, the delegation boundary and the public-surface rationale.
---

# Architecture

## Contents

<!-- pb:index:start -->
<!-- GENERATED FILE — do not edit. Regenerate with `pb registers`. -->
- **INFO-002** [Attribute contract](attribute-contract.md) — Which RPR attributes the FMU exposes, how the flat port maps to payload paths and types, and which leaves are omitted
- **INFO-003** [Wire schema](wire-schema.md) — The RPR payload is rpr.v2.PhysicalEntity; the current selection copies a proto tree and IMP-001 targets a build-emitted schema
- **INFO-004** [Thin wrapper](thin-wrapper.md) — RprSerialization selects the RPR payload; the current build path still owns codec and schema, and IMP-001 tracks delegation
- **INFO-005** [Interface rationale](interface-rationale.md) — Why the public surface is attribute-first, has one build path, exposes two levels of use and delegates rather than duplicates
<!-- pb:index:end -->
