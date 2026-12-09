# TRANSFORMING WORLD — Architecture

## 概要
- Three.js / JavaScript / HTML / GLBを使う3Dゲーム。
- 公開ゲームはGitHub Pages上のworld159-preview.html。
- リリースworkflowは成功済みPages artifactを取得し、公開中HTMLとbuild markerを照合してから差分を適用する。
- 現在確認できる実行コードの入口はHTML内のmodule script id="world47Module"。機能別の独立モジュール構成への移行は未確認。
- 開発用QA hookは一時的なworld159-qa.htmlへ注入し、公開前に削除する。

## 現在の開発パイプライン
1. world159-next.pyにBASE_RUN / LABEL / QAと差分を記述。
2. world159_batch.pyが公開HTMLへ一意アンカーのpatch_manyを適用。
3. 必要ならqa_pageで一時診断hookを追加し、write_qaでqa.mjsを作成。
4. workflowが構文検査と実ブラウザQAを実行。
5. 一時QAページを削除し、ゲーム本体以外のアセット差分がないことを確認。
6. Pagesへデプロイし、公開HTMLとworld159-build.txtを再取得して照合。

## 現在確認できる責務
| 領域 | 現状 |
|---|---|
| ゲーム実行 | 単一HTML内のmodule scriptにまとまっていることをworkflowが検査 |
| 描画 | Three.js renderer。renderer.info.renderでframe/calls/trianglesを取得 |
| プレイヤー・変形 | flight / transition状態とtransform UIが存在 |
| スポイラー機構 | spoilerSets、posts、post/sliderメッシュ、makeBeamBetweenを使用 |
| UI | DOMボタン等。QA hookで表示・座標・disabled状態を検査可能 |
| QA | CDPを使うworld159-qa-shortcuts.mjs |
| 公開 | GitHub Actions + GitHub Pages |

## 将来構成
GameCore / WorldManager / ChunkManager / RenderManager / AssetManager / PhysicsManager / PlayerController / CameraController / VehicleController / ResidenceManager / GarageManager / ElevatorController / TrafficManager / UIManager / PerformanceManager / SaveManager / DebugManager。
これは目標構成であり、現時点で実装済みとは扱わない。

## 重要な境界
- 描画対象の可視性と物理・衝突判定は別管理にする。
- 開発用QA hookは公開HTMLへ残さない。
- 公開版は検証済みartifactを基準にし、未検証のmain作業状態と混同しない。
