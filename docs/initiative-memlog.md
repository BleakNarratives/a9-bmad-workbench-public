---
topic: Prototype Ecosystem initiative requirements
updated: 2026-11-25T21:40
---

- (requirement) R1 (prd FR-1–FR-5, NFR-4): The operator can scan explicit roots, inspect coverage and file/project inventory, compare snapshots, and detect out-of-band changes with reproducible provenance; incomplete scans never report unseen files as removed.
- (requirement) R2 (prd FR-6–FR-9): Supported agent writes are logged and conflict-safe; V1 supports Codex through ~/.local/bin/valet, fails closed on hash or mtime mismatch, records conflicts, and requires explicit re-read/override or abandon.
- (requirement) R3 (prd FR-10–FR-11): The standard-library terminal/CLI surface supports scan, status, local search, navigation, history, and provenance inspection as the complete primary V1 workflow.
- (requirement) R4 (prd FR-12): A secondary browser view reads the same SQLite/JSONL state and cannot mutate inventory, invoke agents, or clean files.
- (requirement) R5 (prd NFR-1–NFR-3, NFR-7–NFR-11): Core behavior remains Python standard-library, offline, local by default, snapshot-safe, and atomic for internal state updates; file-backed state uses temporary files plus os.replace and SQLite state uses transactions.
- (requirement) R6 (prd NFR-4–NFR-6, SM-1): Provide a standard-library benchmark command reporting wall-clock scan duration and peak RSS for ~ and /mnt/sdcard/r26 on the 4 GB Android device; numeric gates follow the measured baseline.
- (constraint) V1 scope excludes market scouting, Boardroom simulation, cross-device sync, autonomous execution, arbitrary-process write prevention, and automated cleanup (prd §§6–7).
- (decision) Owner decision: Codex through ~/.local/bin/valet is the first supported CLI; adapter remains generic for Gemini CLI and other local CLIs in V1.1+.
- (decision) Owner decision: hash or mtime mismatch fails closed; conflict is logged; operator must explicitly re-read and override or abandon; use temp file plus os.replace for internal file state and SQLite transactions for database state.
- (decision) Owner decision: benchmark wall time and peak RSS over ~ and /mnt/sdcard/r26 on 4 GB Android; set numeric budgets after baseline.
- (requirement) R1 (prd FR-1–FR-5, NFR-4): Operator scans explicit roots, sees complete/partial coverage and observed inventory, compares snapshots, and detects out-of-band changes; incomplete subtrees are never reported as removals.
- (requirement) R2 (prd FR-6–FR-9): Supported Codex writes launched through ~/.local/bin/valet are logged; hash or mtime mismatch blocks mutation, records a conflict, and requires explicit re-read plus override or abandon.
- (requirement) R3 (prd FR-10–FR-11): Standard-library CLI completes scanning, status, search, navigation, history, and provenance inspection as the primary V1 surface.
- (requirement) R4 (prd FR-12): Secondary browser reads the same SQLite inventory and JSONL event view without mutation, agent execution, or cleanup actions.
- (requirement) R5 (prd NFR-1–NFR-3, NFR-7–NFR-11): Core stays standard-library, offline, local by default, snapshot-safe, and crash-safe for internal state; file state uses temporary files with os.replace and database state uses transactions.
- (requirement) R6 (prd NFR-4–NFR-6, SM-1): A standard-library benchmark records wall-clock time and peak RSS for both selected roots on the 4 GB Android device; numeric gates are chosen only after baseline results.
- (question) Open question: Are user-content scan exclusions needed beyond the required self-state exclusion? Owner: Product owner; revisit before baseline capture.
- (direction) Adopt the architecture spine as the initiative's companion; it governs R1–R6 for downstream epics and stories.
