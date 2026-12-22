# Local Codebase Workbench

A local, read-only codebase explorer for Android (Termux) and desktop. It scans code folders on your device, builds a searchable index, and shows what is there without sending code to a cloud service.

This repository is the **documentation and design hub** for the project. It holds the requirements, architecture, decision log, and a few runnable pieces: the read-only HTTP API with its tests, a single-file document tool, and the Explorer motion module. The full application (scanner, SQLite store, Explorer UI) is built in a separate private repository on the Android device.

Status: **design complete for v1; read API implemented and tested; Explorer UI not shipped yet.** Last design update: 2026-12-04.

## Start with the docs

Read in this order.

| # | Document | What it covers |
|---|---|---|
| 1 | [`initiative-prototype-ecosystem.md`](_bmad-output/initiative-prototype-ecosystem/initiative-prototype-ecosystem.md) | Goals, requirements, boundaries, and the first end-to-end path |
| 2 | [`prd-local-codebase-workbench.md`](_bmad-output/initiative-prototype-ecosystem/prd-local-codebase-workbench.md) | Functional requirements, non-functional requirements, success measures |
| 3 | [`prd-addendum.md`](_bmad-output/initiative-prototype-ecosystem/prd-addendum.md) | Locked decisions: scan profile, gate contract, CLI rules |
| 4 | [`architecture-local-codebase-workbench.md`](_bmad-output/initiative-prototype-ecosystem/architecture-local-codebase-workbench.md) | Main architecture: invariants, stack, structural seed |
| 5 | [`architecture-amendment-01-explorer-surface.md`](_bmad-output/initiative-prototype-ecosystem/architecture-amendment-01-explorer-surface.md) | Amendment 1: the read-only Explorer surface (replaces the earlier UI plan) |
| 6 | [`DECISIONS.md`](DECISIONS.md) | Numbered decision log; each entry names the file and test that implement it |
| 7 | [`ARCH_REVIEW_V1.md`](_bmad-output/initiative-prototype-ecosystem/ARCH_REVIEW_V1.md) | Architecture review results |
| 8 | [`V1_1_BACKLOG.md`](_bmad-output/initiative-prototype-ecosystem/V1_1_BACKLOG.md) | Next version epics and stories |
| — | [`COMPONENT_INTAKE.md`](_bmad-output/COMPONENT_INTAKE.md) | Register for components pulled in from the device |

The docs use short labels. `AD-n` is an architecture decision, `FR-n` and `NFR-n` are requirements, `T-AMD1-n` are test items from amendment 1, and `D-n` are entries in `DECISIONS.md`.

## What runs here today

Requirements: Python 3.11 or newer, bash, and Node.js 20 or newer for the JavaScript tests and the print check. The print check also needs Chrome or Chromium.

```bash
# Run all checks: motion tests, Python tests, print proof
bash scripts/check-all.sh

# Python tests only
python3 -m unittest discover -s adapters/read_api -t .

# JavaScript motion tests only
node --test explorer/src/motion/spring.test.mjs
```

During the 2026-12-22 audit, the Python tests passed (49 run, 1 skipped) and the 8 motion tests passed. The print proof was not run.

### Read-only API

`adapters/read_api/` is a small HTTP server that exposes the project index over a read-only API. It uses the Python standard library.

```bash
# Start on loopback (default, no token)
python3 -m adapters.read_api --port 8080

# Expose on the network: requires an owner-only token file (mode 0600)
python3 -m adapters.read_api --port 8080 --expose --token-file /path/to/token
```

- Only `GET`, `HEAD`, and `OPTIONS` are accepted. Other verbs get `405`.
- The default bind is `127.0.0.1`. Network exposure needs a bearer token. The server does not terminate TLS, so put it behind a trusted local link or a TLS proxy.
- The store interface is read-only: no write method exists.
- Responses carry a provenance envelope. Unavailable data is marked unavailable, never shown as empty. List limits are shown next to the list.
- `adapters/read_api/fixtures/a9-report.json` is hand-written test data with fake paths (`/mnt/sdcard/...`). It does not describe a real device.
- 12 routes are implemented. The full checks against the real store on the device are still open; see `DECISIONS.md` and the amendment.

### Other tools in the repo

| Path | What it does |
|---|---|
| [`tools/foliolite/index.html`](tools/foliolite/index.html) | FolioLite: a single-file visual document composer. Open it in a browser; no build step, no network. |
| [`scripts/a9_report.py`](scripts/a9_report.py) | Builds one JSON report about device state (databases found, read-only checks, sizes, caps). It reads metadata, not file contents. Use `--help` for options. Set `SDCARD_MOUNT` or pass `--sd PATH` for your SD card mount. |
| [`scripts/a9-audit-pass2.sh`](scripts/a9-audit-pass2.sh) | Metadata-only device audit helper (name patterns, sizes, ports, git remotes). |
| [`scripts/check-all.sh`](scripts/check-all.sh) | Runs the motion tests, the Python tests, and the print proof. |
| [`explorer/src/motion/spring.js`](explorer/src/motion/spring.js) | The one arrival animation curve used by the Explorer. Tests in `explorer/src/motion/spring.test.mjs`. |
| [`explorer/README.md`](explorer/README.md) | Rules for the Explorer surface. |

## Repository layout

```
_bmad-output/                 requirements, architecture, amendments, backlog, logs
adapters/read_api/            read-only HTTP API, store interface, tests, fixture
explorer/                     Explorer surface source and motion module
scripts/                      tests, proofs, device report and audit scripts
tools/foliolite/              single-file document composer
DECISIONS.md                  numbered decision log
GEMINI.md                     device-side working agreement
LLM/agent guidance            see GEMINI.md
LICENSE                       MIT
```

## Design rules in plain words

- **Read-only first.** The workbench reads code and metadata. It never edits or deletes project files.
- **Do not invent data.** A missing root is reported as missing. A partial scan is marked partial. A capped list carries its cap.
- **Show where data came from.** Every API response carries the snapshot and provenance details.
- **Stay local by default.** The API binds to localhost. Exposing it needs an explicit flag and a token.
- **Prove the contract before the UI.** The Explorer UI does not ship until the API contract tests pass against the real store on the device.
- **One animation, no decoration.** Only one arrival curve exists. Evidence rows and numbers do not animate.

## Data and privacy

No application data, keys, or user files are in this repository. Test fixtures use fake paths. The audit scripts read file names, sizes, and permissions only, not file contents. Scanned folder names in the docs describe old device layouts; replace them with your own before you run the scripts.

## Credits

Built by BleakNarratives. See the decision log and document history for the design work of the project.

## License

MIT. See [`LICENSE`](LICENSE).
