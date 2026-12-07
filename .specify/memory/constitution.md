# Edge AI in-chip Project Constitution

## Core Principles

### I. Keep firmware targets separate
Keep the dataset recorder and KWS inference demo as distinct build/runtime
targets unless a reviewed requirement explicitly combines them. Verify the
selected `.slcp` and CMake option before claiming what firmware runs.

### II. Preserve the audio and model contract
Treat sample format, frontend settings, feature shape, normalization, tensor
dtype/quantization, and label order as one deployment contract. Do not silently
change one side or claim PC-to-MCU parity without comparison evidence.

### III. Keep generated SDK code generated
Change source project/component configuration and regenerate rather than editing
`firmware/**/autogen/**` directly. Reuse the board and SDK drivers selected by
the project.

### IV. Validate claims with evidence
Run the narrowest relevant tests/build for a change. Distinguish host tests,
firmware compilation, device flashing, and hardware behavior; report only the
levels actually verified.

### V. Preserve data provenance
Keep source labels, sample lineage, and checksums intact. Do not overwrite
published datasets or fabricate metrics, dates, owners, or validation results.

## Project constraints

- The target firmware uses Silicon Labs Simplicity SDK on EFR32MG26 / BRD2608A.
- The production host feature extractor uses the Silicon Labs audio frontend;
  replacing it requires an intentional contract change and validation.
- Prefer existing SDK components and repository dependencies over new drivers
  or dependencies.

## Development workflow

- Read `firmware/tailieu/architecture.md` and the applicable `.github/instructions/` before
  cross-directory or target-specific changes.
- Keep model integration changes aligned with `deployment.json` and
  `training_input_contract.json`; reconcile conflicting metadata explicitly.
- Update directly affected documentation and tests with behavior changes.
- Never treat a successful build as proof of hardware validation.

## Governance

This constitution is a draft derived from current repository guidance and
architecture. It is not represented as team-ratified. Amend it only after
reviewing the change with project stakeholders; update related instructions
when an agreed principle changes.

**Version**: 0.1.0 | **Status**: Draft, ratification pending
