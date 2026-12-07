---
applyTo: "training_pc/**/*.{c,cc,cpp,h,hpp,py}"
---

# PC tooling and dataset conventions

- Keep WAV validation, feature extraction, dataset packaging, training, and
  evaluation as distinct stages; do not silently change labels or preprocessing.
- The production feature extractor uses the Silicon Labs SDK frontend. Do not
  substitute Python DSP implementations unless the feature contract is
  intentionally changed and verified.
- Preserve the input contract, label ordering, dataset provenance, and
  checksums. Do not overwrite processed datasets; use a new output directory.
- Keep paths portable and Windows-compatible where the existing workflow
  requires it. Report missing dependencies and invalid inputs explicitly.
- Add focused tests for changed behavior and run the narrowest relevant test
  or validation command.
