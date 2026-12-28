# U11 source fleet-mode visual rig (not a release build)

Stage207 source hashes are pinned in the capture scripts. The web release and main remain unchanged.

- U11 source capture: actual browser execution for all 27 source IDs; 951 samples from land, air, sea, dive and available bike states, plus stable source returns. The captured UUID union contains 6,949 nodes, including original source-generated visibility changes. This does not establish native continuous motion or physics.
- Source geometry, original material parameters, local TRS, mesh identity, visibility, blend weights and captured mutable vertex payload are retained. The Nexus dynamic vertex source data totals 90,720 bytes. No geometry is invented. The actual source also shows unusual return-state node growth in Fractal and Morphis; investigate against the source before declaring complete.
- The native timeline sampler passed 50,000 randomized bracket tests in .NET 8. This is not Unity compilation.
- Asset sharing verified 27 cars, 97 files, 16 exact shared PNGs; geometry buffer byte preservation verified. GLB payload plus texture pool goes from 1,090,981,532 bytes to 184,843,346 bytes excluding compressed source timeline assets. The final source-only artifact archive is 118,362,670 bytes.
- Original license attribution is retained in packed glTF.

## Reproduce and stage
1. Run the source capture and pack in a clean workspace with Node 22, Playwright Chromium, Python 3.12, NumPy and Pillow:
   `node original-fleet-modes/run_union_capture.mjs` (default source folder: `original-fleet-modes-results`).
   `python original-fleet-modes/pack_mode_union.py original-fleet-modes-results packed-mode-union`.
   `python original-parking/dedupe_fleet_textures.py packed-mode-union packed-mode-union/catalog.json`.
2. Or use the verified native-branch Actions artifact **WORLD159-U11-source-mode-fleet-deduplicated**, run 52345884977 / artifact 18070563951. Artifacts have a limited retention window; reproduce from the scripts if expired.
3. Extract and stage with `python original-fleet-modes/stage_mode_assets.py <extracted-folder> --unity unity`. It refuses to overwrite differing files.
4. In the real Unity Editor, run **WORLD159 → U11 → Validate all original mode pose samples**. The command validates each file hash, imports original glTFs, maps source UUIDs, then applies and verifies each captured local source pose/visibility sample; it writes `unity/qa/u11-unity-editor-result.json`.
5. Only after real import and source pose test, complete the remaining geometry deformation, per-mode instance counts, source conversion warnings and source-specific movement/transition physics. Keep the existing U10 game scene unchanged until the new active fleet controller passes those checks.

## Scope and gates
No actual Unity Editor compilation or Play Mode or iPhone validation took place in the cloud connector-only run. No replacement of the active U10 scene is authorized by these checks. The whole-game fidelity gate remains false. The exact reverse trajectories, source animation timing, world interactions and performance still require verification. Do not call the migration complete from the data-only workflow results.
