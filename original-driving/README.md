# WORLD159 U05 native land-driving integration

Preserves the original Stage207 garage, car, residence, road meshes and terrain.
U04 and public main branch remain intact. Native real-app development stage, not
an IPA / APK or playable Unity build.

## Reproduce source assets

Stage U04 using its pinned raw capture and mechanics checkpoint. Then run from repo root:
```sh
python original-driving/split_terrain.py CAPTURE unity/Assets/Models/World159/Captured
python original-driving/build_world_index.py CAPTURE unity/Assets/Models/World159/Captured U05_QA
```
Compare the generated world-index.json against the committed
unity/Assets/Resources/World159/U05/world-index.json and compare the terrain
split report. Original disjoint terrain node IDs preserved (1 core + 148 deferred).
Core exterior assets are 13,967,496 bytes (road, SouthCliff terrain, main remainder),
instead of 186,019,140 bytes with the full captured mountain asset upfront.
This is a file-size metric, not measured runtime memory or loading speed.
U05 does not need a different art design. Captured source building collision
proxies are conservative renderer AABBs, and fully deferred original world
geometry and original custom shaders remain incomplete.

In actual Unity 6000.0.60f1/glTFast 6.22.0:
- Assemble original U04 scenes first; then **WORLD159 > U05 > Assemble original land-driving stage**.
- This creates U05/NativeDrive and a separate ResidenceDrive scene; U04 assets
  and scenes are left intact. First scene in build is U05/NativeDrive.
- Walking near original parked car enables 乗車 (P). 出庫 (E) requests the
  original 18-second rail transfer and 4.5-second vehicle lift to surface.
  Departure is gated until core exterior assets and residence lift are loaded.
- Land drive: left stick / WASD, brake (Space), touch/drag horizontal heading,
  view modes (V), stop and dismount (P). Surface capture/return uses the original
  core capture/load/lift sequence. Initial B1 gallery remains a stationary
  delivery/boarding area, as in source. Original vehicle transform is mirrored
  at the adapter boundary.
- Actual 155 original road mesh UUIDs, 66 captured terrain mesh UUIDs, and five
  original residence terrace/road/lift nodes are used for native ray contacts.
  Building AABBs are partial and approximate, from the 757 selected captured
  source nodes. No synthetic terrain plane or substituted city geometry.
- Original source acceleration Qj/gj, joystick dead zone vj and path sample
  function tv/iv are independently compared against pure C# at 30/60/120 Hz.
- Asset road probe: 7,769 original triangle height samples around the exit,
  connected 71-m grid path from upper lift to coastal road (point-height
  connectivity only, not full car clearance).
- Chunk loading is additive and delayed until boarding. Non-core source chunks
  load incrementally at a 200 m bounds radius, with 350 m unload hysteresis.
  Asset-wide bounds are conservative and some large chunks can still overfetch.
- Source derived geometry renders are Blender QA, not actual Unity gameplay.
  Ground physics, imported material/lighting appearance, full driving controls,
  wheel rotation, avatar animation, loading/streaming performance, traffic AI,
  transformations, customization, full world scenes and mobile device execution
  still need Unity Editor and physical device verification. No FPS/time claim.
