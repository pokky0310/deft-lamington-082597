# WORLD159 Unity U01 — 2026-12-27

Branch: world159-unity-u01 (from world159-native-n01). Main browser and Godot projects remain untouched; Stage207 public marker and HTML SHA verified before conversion. Unity 6.0.60f1 target, Built-in native pipeline (no WebView). No Unity Editor or license available in the execution environment; Unity API compilation, scene import/rendering, actual Unity gameplay and device FPS remain unverified.

## Verified data and reader
- Native N01 render geometry converted (RH to LH coordinate reflection, reversed winding); 260 batches, 2,825,291 triangles, exact coordinates/vertex colors/indices compared to N01. Six batches require 32-bit index. Collision geometry converted: 19,859 walk and 79,012 wall triangles, 122 AABB furniture colliders. No claim of Unity collision parity.
- Source male avatar 14,238 triangles; 7,397 source vertices, 8,300 seam-deduplicated mapped vertices (42,714 original corners), 175 motion frames. Source female 27,207 triangles; 14,241 source vertices, 15,472 seam vertices (81,621 corners), 177 motion frames. Both preserve topology, UV, exact JPEG bytes and all seven motion clips. Quantization maximum absolute error male 0.0000189543m, female 0.0000187159m. Reflection and scale preserve original avatar geometry; lightweight texture shading and crouch approximation are not original full visual/stance reproduction.
- Python independently checks every vertex, index, color, UV, animation frame and texture. All 5 Unity C# source files parsed syntax-clean. .NET 8 compiled and executed the identical World159Data.cs reader, tested both avatars including motion sampling, loop wrap, truncation rejection, and house geometry. Rebuilt local/CI house and both avatar binary SHA256 hashes match.
- QA run https://github.com/pokky0310/deft-lamington-082597/actions/runs/52113897209, artifact 17978195865. U01_DATA_QA_PASS and U01_CSHARP_DATA_PASS. This is not an actual Unity Editor test.

## Implemented but not executed in Unity
Editor-time ScriptedImporter, compact native meshes, unlit ShaderLab materials, CharacterController, original textured male/female switching, animation interpolation, multitouch controls, camera, movement/jump/crouch, development floor buttons, iOS Xcode export/Android debug APK menus. Unity actual import and runtime screenshot require a licensed Editor, and iPhone installation requires intended Apple signing environment. No IPA/APK was built.

## Next
Use licensed Unity 6.0.60f1 editor to run WORLD159 > Validate Imported Assets and native Play Mode QA; check shader/color/UV, colliders/stairs/entrance and actual player animation. Then import the outdoor world and vehicles after residence routes and signed-device measurement. No 60 FPS claim until real-device measurement.
