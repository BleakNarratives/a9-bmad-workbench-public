# MIKY DO_THIS.md — TAB A9 FINAL RESTING & HANDOFF CHECKLIST

## 1. Where the A9 Stands (Final Resting State)
- **BMAD Workbench (`~/a9-bmad-workbench-v1`):** Anchored on `main` (`c577643`) with `heretic2/` staged for Code City district tracking.
- **Damian & FreeBuffin (`~/damian_studio`, `/mnt/sdcard/damian_studio`, `/mnt/sdcard/Music/FreeBuffin_A_Few_Bleak_Gems_Out`):** Second plop mirrored across home, microSD, and `BleakNarratives/FreeBuffin_A_Few_Bleak_Gems_Out` (`origin/main`).
- **Cloud Mirror (`cloud:`):** Non-destructive `rclone copy` (`--ignore-existing`, `--skip-links`) protects against Drive rate limits and accidental deletion.

## 2. QRD (Quick Rundown)
- **Tab A9:** Primary portable control/staging node + microSD (`ED7B-AD5A`) relay; ready to park at final resting state once this push finishes.
- **HP Chromebook (Crostini):** Main local builder (`~/The-Werkz`, `a9-cartographer`, `WhorlBus`, `gemini-3.1-flash-lite`, `<1.5GB` Ollama models).
- **Slidypuff Jr. (Lenovo Chromebook):** Low-storage node (`~6-10 GB` Crostini); keep heavy files off rootfs via `/mnt/chromeos/removable/...` (`~/ext`) and `cloud:`.

## 3. MRD (Disk & Repo State Audit Snapshot)
- Local home (`~`), shared Android (`/sdcard`), and microSD (`/mnt/sdcard`) checked via `df -h` and `git status -s`.
- No files deleted prior to verified `rclone` copy; `.bak` and `.tmp` ignored in `FreeBuffin_A_Few_Bleak_Gems_Out`.

## 4. Roadmap & Immediate To-Dos
- [ ] **A9 (Done / Resting):** Commit & push `a9-bmad-workbench-v1` (`DO_THIS.md` + `heretic2/`), mirror `damian_studio` + remainder to `cloud:`, and let the A9 rest.
- [ ] **HP Chromebook (Crostini):** Unfreeze/recover session, verify `~/.concierge/vault.json` and `gemini --model gemini-3.1-flash-lite`, and run B-MAD v1 / Code City checks.
- [ ] **Slidypuff Jr. (Lenovo):** Charge up, share removable drive to Linux (`/mnt/chromeos/removable/...`), symlink `~/ext`, and keep caches/models/media off internal disk.
- [ ] **Freebuff / Damian:** Drop live vocal/splice takes into `~/damian_studio/splices/`, update `manifests/live_splice_slot.json`, and stitch clips in Freebuff / YouCut.
