# WORLD159 — low-usage release playbook

Repository: pokky0310/deft-lamington-082597. Public game: world159-preview.html.
Do not create a development site unless explicitly requested. Never force-push.
For new work, first read the latest user request; preserve unrelated game systems and assets.
No generated images; capture real game frames and review them.

## One-action default

Change only `world159-next.py` on main when the exact source patch is ready.
The workflow automatically selects the latest retained successful public snapshot.
It verifies byte-for-byte live HTML and marker before editing, verifies unchanged
assets, runs the requested QA, publishes to the same URL and verifies the live bytes.
It refuses mismatched/expired baselines. Never bypass this safety gate.
An explicit verified positive BASE_RUN is a fallback; normal updates use 0.

```python
BASE_RUN = 0
LABEL = "WORLD159 public: specific change"
QA = "visual" # movement for collision/input/physics, syntax only for nonvisual nonbehavioral edits
from world159_batch import patch_many, qa_page, write_qa
patch_many([(old_exact_source, new_source)])
# For visual/movement, supply a real renderer QA hook and task:
qa_page(exact_anchor, hook_js)
write_qa(test_js)
```

- `patch_many`: one HTML read/write; rejects missing, duplicate or unchanged anchors.
- `qa_page`: adds an instrumented temporary copy, removed before release.
- `withGame` in `world159-qa-shortcuts.mjs`: browser/CDP boot and cleanup, actual frame and error checks, report.json.
- `q.shots([...])` / `q.poseShot(cmd)`: multiple actual static viewpoints.
- Optional `captureCommand:'capture'`: game hook returns live canvas PNG (not synthetic).
- `q.withKey`, `q.drag`, `q.touchSwipe`, `q.click`, `q.tap`: real input.
- Never substitute seeded screenshots or geometry-only tests for requested real movement.

## Minimize redundant calls

1. Read only the exact relevant source and latest patch; do not dump entire large HTML or history.
2. Group independent edits into one patch and one targeted QA run.
3. Poll only the exact current run, at sensible intervals; no duplicate rerun/commit.
4. On completion, verify the publish step and retrieve `world159-real-game` artifact once. Review actual photos and attach one board when visual work was requested.
5. On failure read just the failing step/report first; fetch full logs only if necessary.
6. Workflow prints a compact WORLD159_RECEIPT with base, checks, deploy/public results, photo artifact ID and photo count.
7. Workflow-only changes and default manual dispatch are read-only; they never replay old patches or deploy.

Keep the game itself untouched for shortcut-only changes. Do not relax QA to obtain a green result.
