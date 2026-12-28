# U04 — original scenes and native first gameplay slice

This branch preserves the original WORLD159 Stage207, including all 29,298 CPU
snapshot nodes across 5 source scenes. The original U03 54 asset files (26,194
nodes) remain unchanged; U04 adds the other 3,104 nodes in 5 assets, including
the original garage (2,592 nodes). Shader/final rendering, external deferred
assets, traffic/mission logic and Unity runtime parity remain unverified.

## Verified source artifacts

- U03 original raw scene capture: SHA-256
  `9f0b20516876b207112271991f375256501e395357cd5b979bdbae161e4cfdbb`
  (original CI run 52204114340; separately preserved owner checkpoint).
- U04 original physics capture: SHA-256
  `38fe6cf7c2418178559068ecfa2b34cd7dd393261deddb35646405e32def23f1`
  (original CI run 52261237970; separately preserved owner checkpoint).
  Source original residence data: 78 walk surfaces, 534 wall proxies, 10 dynamic
  door boxes, 234 original collision meshes (99,246 unique mesh triangles).
  Geometry/indices/bounds validated by verify_mechanics.py.
- Original garage world origin is (-891.3, 30.024, 235.04) in source coordinates.
  Player spawn is (-888.5, 30.024, 239.99); native mirror-Z maps these exactly.
  The separately rendered garage is placed at the origin offset, not at (0,0,0).
- Original startup vehicle: 170 actually visible source nodes, 417,464 bytes;
  full 5,422-node, 185,449,148-byte variant collection is preserved separately.
  The native startup garage has all 1,809 visible source nodes plus 6 required
  hidden source elevator mechanism nodes, 97,091,928 bytes (full capture 138,670,252).
  These are actual asset file reductions, **not** measured runtime RAM/FPS.

## Rebuild/stage from the pinned owner checkpoints

Extract the U03 and U04 ZIPs into separate folders. From repo root:
```sh
python -m pip install numpy==2.3.5 Pillow==12.0.0
python original-capture/verify_capture.py CAPTURE
python original-capture/pack_native_batch.py CAPTURE U03_ASSETS
python original-mechanics/pack_remaining_capture.py CAPTURE U03_ASSETS U04_ASSETS
python original-mechanics/pack_startup_assets.py CAPTURE U04_ASSETS U03_ASSETS
python original-mechanics/verify_mechanics.py MECHANICS/mechanics.json
python original-mechanics/stage_unity.py U03_ASSETS U04_ASSETS MECHANICS/mechanics.json unity
```
Staging verifies every GLB and binding SHA-256, preserves different existing
files and includes the full asset set plus lightweight startup variants and separate original B2/B3/B4 storage decks.
The exact capture indices/reports are committed, not the large binary archives.

## Native assembly (developer stage, do not release yet)

The existing U02 scenes remain intact. In actual Unity 6000.0.60f1 with glTFast
6.22.0, WORLD159 > U04 > Assemble original garage and residence imports and
validates the original GLB bindings and creates separate GarageResidence and
Residence scenes. Residence is streamed additively when approaching the lift,
not part of initial resources. The original B2/B3/B4 deck assets also stay separate; B2/B3 load before passenger lift movement, while B4 is reserved for the later parking system. The initial garage instance transformations drop from 7,095 to 1,852 (5,243 deferred). The assembler uses the actual original source
elevator cabin and ten door-leaf pivots; floor selection uses 1F/B1/B2/B3 and
the original closing/moving/opening timings. The native motor ports the original
walking dead zone, 1.85/5.0 m/s speeds, 7.5 cm movement substeps, 1.05 m jump
curve and camera conventions (vertical inverted, horizontal natural).
B1 garage ground and lift rules are pure C# and compared against original
minified JS HA/SA/RA/Ni in CI. Native residential obstacles use original mesh and
box proxies; the capsule sweep and light translation are approximation/QA
targets. Original avatar animation data is reused; crouch/prone pose parity
and dynamic door animation remain unverified. Garage/residence seam and
elevator geometry must be checked in Unity Play Mode.

The other original city assets are ready for separate additive scene generation
through the editor menu; full exterior streaming, collision, driving, vehicle
mounting/customization, parking, AI/traffic and UI are NOT implemented in this
slice. Do not classify this as a completed mobile game or export the IPA.
The cloud environment has no licensed Unity editor, so no actual Unity build
or FPS/load time was measured. Original CI screenshots are reference only.
