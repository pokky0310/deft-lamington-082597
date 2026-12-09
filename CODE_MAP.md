# TRANSFORMING WORLD — Code Map

> これは現時点で確認できた範囲の地図。ゲーム本体の全関数・全変数を網羅したものではない。巨大なHTML内moduleの完全走査はStage133以降に実施する。

| ファイル / 場所 | 主な責務 | 主な関数・状態 | 備考 |
|---|---|---|---|
| world159-next.py | 1 Stage分の差分定義 | BASE_RUN, LABEL, QA, patch_many, qa_page, write_qa | Stage132ではスポイラーリンクのVector3再利用 |
| world159_batch.py | 差分適用・QAページ生成 | _checked_replace, _atomic_write, patch_many, qa_page, write_qa | アンカーが正確に1回でなければ停止 |
| world159-qa-shortcuts.mjs | 実ブラウザQAランナー | withGame, assertRendered, decodeCapturePng, wait, frames, shot, poseShot, shots, withKey, drag, touchSwipe | Chrome DevTools Protocolを利用 |
| .github/workflows/world159-one-action.yml | 検証・公開自動化 | Resolve patch, baseline, patch, QA, assets, deploy, published | apply_patch OFFは読み取り専用 |
| STAGE-BATCH.md | 一括実行の手順 | workflow_dispatch / apply_patch | 手動実行手順 |
| Pages成果物内 world159-preview.html | ゲーム本体 | module script id="world47Module" | リポジトリ直下のソースではなく、Pages artifact内で生成・公開 |
| HTML module内 | ゲーム処理 | animate(manual63), makeBeamBetween, spoilerSets, flight, transition, renderer | Stage132で確認できた識別子。詳細な行番号・依存関係は未調査 |

## Stage132で確認した処理
- スポイラー各postにanchor / tip / toward / sliderBaseのTHREE.Vector3を初期化時に保持。
- 更新時は新しいVector3やcloneを作らず、set / subVectors / copy / addScaledVectorで既存ベクトルを再利用。
- QA hook: window.spoiler132QA。
- 実測QA状態: spoilers=1, supports=2, cachedVectors=8, finite=true。

## 次の調査
1. 公開HTML内moduleを一度だけ解析し、関数名・主要状態・呼び出し関係を抽出。
2. animateの処理を描画 / 入力 / 物理 / AI / UI / ワールド管理に分類。
3. 住宅・ガレージ・エレベーター・車両・交通の入口関数を特定。
4. 実際に確認できた関数名・依存関係だけをこの表へ追加。
