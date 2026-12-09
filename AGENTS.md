# TRANSFORMING WORLD — AI開発共通指示

## 最優先ルール
1. ユーザーの明示要求と既存のゲーム仕様を守る。独断で方向性を変更しない。
2. 公開済みの正常版を基準に差分で編集する。全面再生成・全面書き換えを避ける。
3. 画像生成物を実装済みの証拠にしない。評価は実ゲームのWebGL描画・実撮影だけを使う。
4. 変更前に対象ファイル・アンカー・依存箇所を確認する。アンカーは必ず一意一致を要求する。
5. 検証していない項目は「未確認」と記録し、推測で合格扱い・採点しない。
6. 重大な失敗があれば公開しない。既存機能を壊す変更を優先して戻す。
7. 同じStageに属する関連修正はまとめる。ただし原因追跡できる範囲で変更を分割する。

## 開発フロー
- 最新main、直近の成功したPages成果物、公開中HTMLとbuild markerを照合。
- world159-next.pyに当該Stageの差分を記述。
- world159_batch.pyのpatch_manyで一意アンカーを検証して適用。
- 変更範囲に応じvisual / movement / syntaxを選ぶ。見た目・描画変更は実撮影、操作変更は実操作を含める。
- JavaScript構文、QA、コンソール例外、WebGL context、描画結果を確認。
- 既存アセット差分と公開結果を照合。失敗時は公開しない。
- 成果物、測定値、未確認事項、変更ファイルをCHANGELOG.md等に記録。

## 効率と品質
- 必要な範囲だけ読み、同じ巨大ファイルを何度も取得しない。
- 固定待機よりready状態・実フレームを待つ。
- 起動1回の中で複数の関連ショットを撮る。
- FPSだけでなくframe time、draw calls、triangles、CPU/GPU負荷を可能な範囲で分けて測る。
- ソフトウェアレンダラー/headlessの数値をスマートフォン実機の性能として扱わない。
- 描画停止と衝突判定停止を混同しない。
- 未使用コード削除・モジュール化は依存関係を調べ、段階的に行う。

## 現在の基盤
- mainブランチ、WORLD159 Stage132を基準とする。
- world159-next.py / world159_batch.py / world159-qa-shortcuts.mjs
- .github/workflows/world159-one-action.yml
- STAGE-BATCH.md
- 公開ページ: https://pokky0310.github.io/deft-lamington-082597/world159-preview.html

## Stage batchの安全条件
- workflow_dispatchのapply_patchは意図してONにする。OFFは読み取り専用。
- BASE_RUN=0は成功済みPages成果物を自動選択する。公開HTMLとmarkerの一致を必ず維持する。
- visual/movementではqa.mjsと実ゲームのスクリーンショットが必要。
- workflowが成功し、公開HTMLとmarkerが一致したことを確認してから完了報告する。
