# WORLD159 — reproduction and release gates

This is a cumulative transformation of the original WORLD158 package, not a replacement game.
The source and assets are kept in Git; derived previews are built by `.github/workflows/world158-pages.yml`.
Use the exact commit SHA printed by a run to reproduce it, never the moving main branch.

## Known checkpoints
| Stage | Commit / Actions run | Status |
|---|---|---|
| 87 | 2ddafc52 / 47595427051 | Published, focused + full WebGL passed |
| 87 revised | 7baee486 / 47595484579 | Focused + full passed on validation; subsequent main run 47617053445 failed |
| 90 | 1400bf61 / 47598411781 | Unified world focused passed; full timed out; camera obstruction |
| 91 | 4a4a2627 / 47617441124 | Focused passed; actual grass obstruction; full failed |
| 92 | 4ac8bb28 / 47622258984 | Focused passed; physical shaft clear in actual capture; full terminal regression failed |
| 93 | fc5f5f53 / 47640090010 | Actual supported terminal view fixed; keyboard F intercepted by earlier human listener; focused failed |
| 94 | Current candidate | Pending actual CI; no release claim |

## Repeatable validation
- Checkout the exact candidate. Follow the workflow's original archive assembly and ordered stage transforms; the SHA-256 marker is generated from the preview.
- Run the workflow's actual syntax checks for the main and integration JS. Use Chromium software WebGL with CDP as in the checked-in scripts.
- `node world159-qa86.mjs`: captures and checks the same world camera, ray-clear shaft ascent, existing vehicle location, real drag, touch, keyboard, B1 terminal, background equipment, entry and terrace passage.
- `node world159-qa83.mjs`: older full regression: housing, furniture, locomotion, cameras, gestures, settings, vehicle controls, full 20 simulated seconds of storage and retrieval, and actual terminal taps. No forced transfer states.
- Preserve actual PNGs and JSON diagnostics in workflow artifacts `seamless-qa86` and `motion-qa83`, even when gates fail. View the actual assembled camera/aperture board and the terminal/transfer frames before publishing.
- Main must only advance non-forcibly after the latest candidate (including current main ancestry) passes all gates and actual visual review. Verify the live Pages build marker and hash after a successful deployment; a branch build alone is not a release.

## Stage93 terminal reproduction
Start on B1 next to the physical terminal, at local (2.8, 0, 5.55), not its solid center (2.8, 0, 7.15).
The actor must be supported, be on actual B1, and face the terminal; the same local volume owns UI while airborne. F opens/closes, and actual touch opens/closes, without a house action stealing input. Park, wait for parked, reopen, retrieve, and wait for ready using the usual controls. The old 20-second simulation and camera gate remain unchanged.

## Stage94 original play flow
Fresh browser start must spawn on the B1 aisle (2.8,0,4.95); no QA relocation is used by `node world159-qa94.mjs`. Real F opens/closes the terminal, real S walks back to the car, actual Ride and Exit clicks start the normal connection and lift animation. The gate captures actual game WebGL at startup, terminal, walking, ride, connection midpoint, ascent midpoint and surface, without advancing time or changing scene in QA. The new gate is additive to the Stage93 terminal/mobile UI, old full transport, house and city checks.
