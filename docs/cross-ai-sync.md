# Cross-AI Sync Workflow (Fork Rules)

This fork is shared across multiple AI assistants:

- **Coding agents** (Antigravity `agy`, Claude Code, Gemini CLI) edit this repo directly and push to `origin` (`RivasMario/garage`).
- **Claude Project** reads this GitHub fork (connect `RivasMario/garage` and click **Sync** after pushes).
- **NotebookLM** reads the synced digest mirrored to Google Drive (`GARAGE_FLEET_SYNC.md` inside the local `Sonoma-S10-Manuals/Notes` and `Yaris-Manuals` folders).

## Mandatory rules for every agent

Whenever you change a car's jobs, parts, torque specs, wiring circuits, or open vehicle issues — or whenever you update vehicle status notes in Google Drive:

1. **Keep both sides consistent:** Reflect completed repairs, newly confirmed specs, donor rules, or newly discovered problems in both `cars/KEY/data/*.js` and the local Google Drive vehicle notes (`Sonoma-S10-Manuals/Notes/`). Never let Kinger, Queenie, and Yaris facts drift across assistants.
2. **Regenerate and mirror the fleet digest:** Run:
   ```
   node scripts/sync-fleet.mjs
   ```
   This updates `docs/fleet-digest.md` in this repo and copies `GARAGE_FLEET_SYNC.md` into the mounted Google Drive vehicle folders so NotebookLM and Google Drive-backed chats see the exact same state.
3. **Privacy and copyright boundary (strict):**
   - **Never** commit VINs, license plates, personal home paths, personal medical/admin files, photos, or copyrighted manual PDFs into this public GitHub fork. Those stay strictly in local Google Drive folders or private notes.
   - Only original 3D models, paraphrased procedures, verified torques/wire colors, and the sanitized `docs/fleet-digest.md` belong in git.
4. **Validate before committing:** Run `node scripts/check-layout.mjs` and the per-car data check (`scripts/check-data.mjs` via `pathToFileURL` on Windows), then commit and push to `origin main`.
