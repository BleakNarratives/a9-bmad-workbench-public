# Next steps

This file used to hold a device-specific handoff checklist. The device details and personal notes were removed from the public repository on 2026-12-22. The open work items are tracked in the audit repository `BleakNarratives/bleak-audit` (`MRD.md`).

## Current state

- Design set for v1 is adopted: requirements, architecture, amendment 1, decision log.
- Read-only API contract and tests exist in `adapters/read_api/`.
- Explorer UI is not shipped. It waits for the contract tests to pass against the real store on the device.
- The full application code lives in a separate repository, not in this documentation hub.

## Near-term items

- [ ] Bind the read API store to the real workbench state and run the open contract items against it.
- [ ] Keep `DECISIONS.md` current. New decisions go there, not in the logs.
- [ ] Register any new component in `_bmad-output/COMPONENT_INTAKE.md` before wiring it in.
- [ ] Work through `_bmad-output/initiative-prototype-ecosystem/V1_1_BACKLOG.md`.
- [ ] Do not commit device paths, tokens, vault files, or personal notes to this public repository.
