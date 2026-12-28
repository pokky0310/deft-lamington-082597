# U03 — exact-source vehicle and world migration
No new replacement models. Source hashes identify the existing WORLD159 Stage207 mobile game.

The raw embedded original car is preserved exactly. Geometry validation: 101 nodes, 97 meshes,
109 triangle primitives, 162,766 referenced mesh vertices, 213,347 triangles, 29 materials, 15 textures,
14 PNG images. These counts are the source base car, not the full vehicle after runtime attachments.

Generate the original model and QA on Windows/Linux:
```sh
python -m pip install numpy==2.3.5
python unity/tools/original/extract_stage207_vehicle.py --output unity/Assets/Models/World159/OriginalCar.glb --report unity/qa/original-car-inventory.json
```
The input can also be the saved pinned `world159-game-mobile.js.gz` using `--source FILE`.
A different source hash or a missing part is an error. No regenerated approximation.

The Unity package `com.unity.cloud.gltfast` is pinned to stable 6.22.0
(the Unity registry declares Unity 6000.0 compatibility). On successful import,
use WORLD159 > Validate and create original base car prefab.
The editor validation requires all original triangles and correct wheel positions within 2 mm,
with the same mirror-Z coordinate convention as the existing house.
No Unity editor has been available in the cloud workspace; this validation is not yet run.
The source uses material extensions that require rendered comparison; an asset import does not prove rendering parity.

Original model attribution: CarConcept © Eric Chadwick / Darmstadt Graphics Group GmbH (2024),
CC BY 4.0 International; original GLB asset metadata also credits Khronos Group.
https://creativecommons.org/licenses/by/4.0/
The source game's exact runtime appearance is subject to its additional materials and generated attachments.

## U03 actual runtime capture and native asset conversion

Capture workflow completed: GitHub Actions run 52204114340. Exact source archive SHA-256:
`9f0b20516876b207112271991f375256501e395357cd5b979bdbae161e4cfdbb`.
The generated capture is preserved separately as a private checkpoint; do not put the 203 MB archive into public Git history.
The manifest records original runtime state, hierarchy, raw GPU-bound geometry/instance data, source material records, textures and controls. It captures 29,298 objects across five scenes and 10,397 geometry records. The scene is a startup snapshot, not all streamed game state.

From the extracted capture directory:
```sh
python -m pip install numpy==2.3.5 Pillow==12.0.0
python original-capture/verify_capture.py CAPTURE_DIRECTORY
python original-capture/pack_native_batch.py CAPTURE_DIRECTORY NATIVE_ASSETS_DIRECTORY
```
See `native-export-report.json` for the actual audited file digests and counts of this capture. All 54 selected source subtrees were structurally validated as GLB and source binding JSON files. Retain the adjacent binding files; zero-instance / empty draw ranges intentionally retain the node transform without drawing geometry. The importer checks source node names, mirror-Z positions, local hidden state, and shadows before creating native prefabs. It does not overwrite previous prefabs.

**Not complete:** source-specific shaders, textures, instanced color, native lights/cameras, deferred/streamed scene elements (including residence garage display cars and dragon), collision volumes, player/car controls, traffic, missions, UI, performance profiling, and Unity/iOS runtime rendering. glTFast compatibility and the C# editor compilation have not yet been tested in actual Unity. The generated GLBs are large raw fidelity assets, not production mobile assets: introduce region streaming, material sharing and source-geometry GPU instancing before performance testing. Never replace source geometry with approximate primitive models to claim visual parity.
