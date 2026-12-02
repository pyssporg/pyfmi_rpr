---
title: Implementation
summary: This folder records the code-level entry points, module surface and import rules that produce the RPR FMU.
---

# Implementation

## Contents

<!-- pb:index:start -->
<!-- GENERATED FILE — do not edit. Regenerate with `pb registers`. -->
- **INFO-006** [Build entry point](build-entry-point.md) — How build_entity_fmu turns the bundled RPR definition into a generated model, a built library and a packaged FMU
- **INFO-007** [Python modules](python-modules.md) — Which module owns each public Python export and what the current helper, schema and serialization modules still do locally
- **INFO-008** [Import rules](import-rules.md) — The allowed and forbidden imports per module that keep pyfmi_rpr a thin producer instead of a bridge or a second build system
<!-- pb:index:end -->
