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
