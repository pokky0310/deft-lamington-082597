# WORLD159 U17 — original source assembly and development QA

This is a Unity 6 (6000.0.60f1) **development source project**, not a released or runtime-verified game. Use the complete staged artifact, not only the Git checkout. Original captured geometry and animations were rebuilt and hash-checked against pinned source checkpoints. The public WebGL release is not changed. U11 mode assets are included; full original behavior and iOS fidelity are not verified.

## Windows / Unity Editor
1. Extract the complete U17 archive into a new folder, with `Assets`, `Packages`, `ProjectSettings`, and `qa` together. Keep the original ZIP as backup.
2. In Unity Hub install 6000.0.60f1 (Windows Build Support if needed); Add → Add project from disk → select the extracted project. Wait for import and glTFast package resolution. Use the legacy Input Manager or Both.
3. Select **WORLD159 → U17 → Assemble verified source project**. This builds and checks the actual original-source scene chain, including enabled streaming scenes and the startup scene. It does not manufacture replacement visuals. Wait for `WORLD159_U17_EDITOR_ASSEMBLED` in the Console; errors are recorded in `qa/u17-assembly-result.json`. If an interrupted stage leaves a partial folder, keep it as backup and extract a fresh project rather than overwrite it.
4. Enter Play. Once the game is actually playable, press **F9**, or choose **実プレイ30秒FPS計測** in Settings. Walk, drive, or move through the residence for 30 seconds. The report includes actual camera-render intervals, mean FPS, p95/p99/worst frame time, device and resolution, timing and draw counts when supported, and actual movement/modal-frame metadata. Timing starts on Unity's clock (not operating-system launch). Output: `Application.persistentDataPath/WORLD159-QA` (JSON and an actual screenshot after a completed sample). Do separate runs for residence, driving, garage, and outdoor walking; editor FPS is not iPhone FPS.
5. Optional Windows test player: **WORLD159 → U17 → Build Windows development QA** and choose a new/empty output directory. In a Development player F9 works. An unmanned test may pass `--world159-native-benchmark` to start a rendering sample automatically, but that is an idle sample.

Batch scene assembly: `Unity.exe -batchmode -projectPath "<extracted-project>" -executeMethod World159.Editor.World159U17Assembly.BatchAssemble -logFile "<logfile>"`. A valid licensed Unity installation is required.

## U17 changes
- Verified reconstruction of original world, land fleet, mode-fleet models and both avatars. Source package checkpoint and content SHA-256s are recorded in `qa/u17-staged-project.json`.
- Quantized avatar animation reads use fixed 64 KiB bulk copying (portable scalar fallback). Standalone .NET parity tests compare exact sample values and interpolated poses, reject malformed data, and measure the decoder only.
- Development-only actual camera-render benchmark. The original control catalog is unchanged; the added QA control is separate.
- One-click editor scene assembly. Unity Editor import/compile, actual assembly, Windows build, device FPS, <10 s startup, iOS build/signing and complete gameplay equivalence remain unverified. macOS/Xcode or an authorized macOS Unity build setup is required for device iOS delivery. Existing full-fidelity release gate remains closed.

`qa/u17-package.json` records the source artifact, code commit, parity tests, and unverified runtime gates.
