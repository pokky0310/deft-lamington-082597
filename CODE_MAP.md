# TRANSFORMING WORLD — Code Map

> mainブランチの追跡対象ファイルとStage132までの確認済み識別子を整理した地図。公開ゲーム本体はPages artifact内の単一HTML moduleであり、以下の補助JS/Pythonファイルがすべて実行時に独立ロードされるという意味ではない。完全な関数・状態・呼び出し関係の抽出は未完了。

## 開発・公開パイプライン

| ファイル / 場所 | 主な責務 | 主な関数・状態 | 備考 |
|---|---|---|---|
| world159-next.py | 1 Stage分の差分定義 | BASE_RUN, LABEL, QA, patch_many, qa_page, write_qa | Stage132: スポイラーリンクのVector3再利用 |
| world159_batch.py | 差分適用・QAページ生成 | _checked_replace, _atomic_write, patch_many, qa_page, write_qa | アンカーが正確に1回でなければ停止 |
| world159-qa-shortcuts.mjs | 実ブラウザQAランナー | withGame, assertRendered, decodeCapturePng, wait, frames, shot, poseShot, shots, withKey, drag, touchSwipe | Chrome DevTools Protocol |
| .github/workflows/world159-one-action.yml | 検証・公開自動化 | baseline, patch, QA, assets, deploy, published | apply_patch OFFは読み取り専用 |
| .github/workflows/world159-development-preview.yml | 開発プレビュー | workflow定義内のbuild / preview steps | 詳細な実行依存は別途確認 |
| .github/workflows/world158-pages.yml | 旧Pages系workflow | workflow定義 | 現行Stage batchとの役割重複を要確認 |
| STAGE-BATCH.md | 一括実行手順 | workflow_dispatch / apply_patch | 手動実行手順 |
| Pages成果物内 world159-preview.html | ゲーム本体 | module script id="world47Module" | 巨大な単一HTML。リポジトリ直下のソースではない |

## 追跡対象の補助コード

| ファイル | 確認できた責務・識別子 | 状態・注意 |
|---|---|---|
| world159-camera80.js | garageIndex80, visible80, garageClear80, recoverCamera80, garageCamera80, houseCamera80 | ガレージ / 住宅カメラの障害物回避補助。WeakMap cacheを使用 |
| world159-motion74.js | rig74, jointRotate74, flex74, jumpPose74 | 人物関節・姿勢補助 |
| world159-motion75.js | rig75, rotate75, articulated75, jump75, seatPose75, viewArms75 | 人物姿勢・搭乗時の腕表示補助 |
| world159-motion82.js | cameraDistance82, makePassages82, entryTrim82, passengerCamera82 | カメラ距離ヒステリシス・通路情報 |
| world159-interior81.js | texture81, finishKind81, interiorMaterial81, setupInterior81 | 室内表面材質・テクスチャ共有 |
| world159-static66.js | batchHouse66, daytimeSky66, houseBatch66 | 静的建築部材のバッチ化。touchDevice40条件あり |
| world159-curve58.js / curve59.js | curveMesh58, curveTube58, curveTreeBark58, curveRock58 / curveRock59, curveTreeBark59 | 曲線由来の地形・植生メッシュ生成 |
| world159-grass60.js | curvedGrass60 | 草メッシュ生成 |
| world159-valley70.js | blendValley70, cutTerrain70, valleyAudit70 | 地形接続・地形メッシュ調整 |
| world159-civic.js | civic Group、box / mark / ground / tree / fence helper | 海岸コミュニティ区画の生成断片 |
| world159-performance.py | packTile159, pumpAssets159, loadAsset159, samplePerf159 | タイル頂点packing・素材ロードqueue・計測の差分生成 |
| world159-performance2.py | updateResidenceForest145 | 住宅周辺の森林更新に関する差分生成 |
| world159-performance3.py | batchCampus159 | キャンパス静的部材のinstance化 |
| world159-performance4.py | poseBuffer159, pose | 姿勢バッファ再利用 |
| world159-performance5.py | registerForestGpu159, noteForestGpu159, trimForestGpu159, forestGpu159 | 非アクティブ森林GPU bufferの管理 |
| world159-collision.py | createResidenceCollision159, support, height, blocked | 住宅衝突面・空間grid系の生成断片 |
| world159-lod49.py〜52.py | GLB生成・LOD関連の差分スクリプト | 各Stageの対象と現行適用状況は未確認 |
| world159-mobile-ui.py | mobile_player_ui | モバイルUI差分生成 |
| world159-stage*.py / world159-qa*.mjs | Stageごとの差分・QA履歴 | 履歴資産。現行コードと同一とは限らない |

## Stage132で確認した処理
- スポイラー各postにanchor / tip / toward / sliderBaseのTHREE.Vector3を初期化時に保持。
- 更新時は新しいVector3やcloneを作らず、set / subVectors / copy / addScaledVectorで既存ベクトルを再利用。
- QA hook: window.spoiler132QA。
- 実測QA状態: spoilers=1, supports=2, cachedVectors=8, finite=true。

## 未解決のコードマップ項目
1. 公開HTML内moduleの全関数・主要状態・呼び出し関係。Pages artifact内のHTMLが巨大なため、現時点では完全取得・走査していない。
2. 各補助スクリプトが現行公開moduleに取り込まれているか、または履歴用に残っているか。
3. 住宅・ガレージ・エレベーター・車両・交通の現行入口関数と依存関係。
4. 各Stage差分スクリプトの現行適用済み / 未適用 / 履歴のみの区別。

## 調査ルール
- mainのGit treeに存在することと、公開ゲームで実行されることを混同しない。
- 関数名は実ファイルで確認できたものだけ記載する。
- 未確認の依存関係や適用状況は推測で埋めない。

## Stage134で確認した実行時構造
- 公開HTML内のThree.js moduleは約30.8MB。Three.js本体・GLTFLoader・GeometryUtils等のバンドルとゲーム実装が同居する。
- renderer / scene / camera / rigの初期化はmodule後半のアプリケーション領域にある。
- アプリケーション領域で名前付きfunction宣言を約819件検出（補助・生成関数を含み、モジュール全体の総数ではない）。
- メインループは `animate(manual63)`。関数本体は約20.9KBで、入力・移動、交通、変形、車両、カメラ、海洋 / 地下 / ガレージ分岐、描画・FPS集計などをまとめて扱う。
- メインループは今後、入力 / カメラ / 車両 / 交通 / ワールド / UI / 描画に段階分割する候補。現時点で全面分割は未実施。
- Stage134の品質制御: `setQuality()` が `WORLD131 coastal woodland and roadside` の可視状態を低 / mobileと標準 / highで切り替える。GLB自体は低画質時もロード済み。
- 低 / mobileでforest floor、garden shrubs、garden canopyにmobile GLB variantを選ぶ。

## Stage135 — main loop camera scratch
- `animate(manual63)`直前にmodule-scope scratch vectorを5個確保:
  - `cameraLookTarget134`
  - `cameraLocalOffset134`
  - `cameraSight134`
  - `cameraAimDirection134`
  - `cameraAimTarget134`
- 毎フレームのlook target / first-person offset / sight target / third-person aim direction / aim targetで再利用する。
- `cPos.clone()`は`cameraAimTarget134.copy(cPos).addScaledVector(cameraAimDirection134,100)`に置換。
- 変更前にanimate本体内で確認した4箇所の`new THREE.Vector3`と1箇所のcloneを削除。これはカメラ更新経路の明示的な割当削減であり、呼び出し先全体の割当ゼロを意味しない。
