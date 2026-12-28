# WORLD159 U13 native environment and NEO CENTRAL
Recovered the exact Stage207 inline source 32/33/34 from run 52351143921 (hashes verified by the oracle), in addition to region map marker coordinates from the captured U06 registry. This is an additive native migration on the latest U12/U13 development branch, not an iOS build and not a modification of the published web game.

## Native implementation
- Source environment clock (210s cycle, 4 phases), weather selection including six region IDs and dive override, source tint and fog densities, particle counts/motion, moon position and 70 NEO CENTRAL night lamps, time/weather HUD. Draws with reusable rain/point meshes updated at 20Hz for the mobile target.
- Source NEO CENTRAL loop: four distinct gates, return to first gate, 11m crossing radius, planar continuous-segment detection, under-4m per-step guard, land/no-transition restriction, hidden pause, 10Hz trace with 12,000-sample ceiling, best lap persists. Separate from the U08 nine activities; source positions, state and elapsed time are tested against the recovered JS.
- Opt-in user-volume procedural vehicle/weather sound effects: source fundamental frequencies, gain/filter rules, mode transition and thunder pulses. Uses native streamed PCM and source-specific formulas, not the WebAudio engine; audio fidelity and output on a phone are not measured.
- Source settings catalog unchanged: race, weather, time, effects and camera vibration controls become available in the U13 scene. Water quality stays disabled pending source surface/shader migration. The native dawn/dusk/night colors are approximations of the existing Unity daytime base, not the original `game.changeTime` palette. Native camera bob is source-derived; P4 air look-at does not override user manual camera/U07 controls. U09 underwater fog is authoritative and outside weather is not applied inside the garage.
- Independent performance monitor from commit e8b7ca972b478372355b0d42491a09bb893c470c integrated: records playable-ready clock, phase, frame statistics and memory. It stays monitor-only, preserving U12's existing quality and auto-resolution controller. Cosmetic cadence and independent adaptive policy remain optional/tested but are not wired into movement, fish or rendering. JSON is saved on pause/quit. FPS and startup are still unmeasured in Unity.

## Validation
Run from repository root:
```sh
node original-environment/tests/oracle.mjs
dotnet run --project original-environment/tests/EnvironmentQA.csproj -c Release
dotnet run --project unity/tools/u10-qa/World159U10QA.csproj -c Release
```
The original JavaScript executes under minimal DOM/Three.js stubs; expected state is compared to pure C# rules. This is not a WebGL render, Unity compilation, scene import, gameplay recording, or device benchmark. The Roslyn workflow parses native source syntax separately.

## Actual import and testing
Keep original U03-U12 asset staging and assembly steps. In Unity on the staged U12 project, choose WORLD159 → U13 → Assemble environment and NEO time attack. A new NativeEnvironment scene is generated; existing U12 scene is not overwritten. Validate in Unity Editor then on iPhone: transfer/garage/house light isolation, four world modes, rain/fog/clock/sky/UI, NEO loop, persistence, background/app resume, sound, resource memory, startup. Nine original catalog controls still have pending functional native adapters (history, capture/compare, view steering/pitch, roof, reset, water quality). Physical rendering, full fallback asset staging, parity gate and IPA export remain unverified; do not bypass the export gate.
