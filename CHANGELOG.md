# CHANGELOG

## 2026-12-09 — WORLD159 Stage132
- スポイラー支持部ごとにanchor / tip / toward / sliderBaseのVector3を初期化時に確保。
- 毎フレームのスポイラーリンク更新でVector3生成・cloneを避け、既存インスタンスを再利用。
- QA hookでベクトル数・有限値・WebGL状態・描画状態を検査。
- GitHub Actions run: 48286239109 (run #43), conclusion: success。
- 検証: 構文検査、実ブラウザ起動、QA、スクリーンショット、Pages公開後のHTML/marker照合が成功。
- 実ゲームQAの記録: frame=49, draw calls=729, triangles=2,988,634, contextLost=false, supports=2, cachedVectors=8, finite=true。
- 注意: headless + SwiftShader環境のHUDは0.8 FPSを表示。スマートフォンやGPU実機の性能値として扱わない。

## 2026-12-09 — 開発基盤整備
- world159_batch.py / world159-qa-shortcuts.mjs / Stage Batch workflowを利用した一括Stage処理を整備。
- STAGE-BATCH.mdを追加し、apply_patchのON/OFFと公開条件を文書化。
- 直近のmain HEAD: 52458d694fc8db5b5fff9bc91fafcb28d6547324。
- Stage132のゲーム公開は上記成功runで確認。後続の文書・workflow補助コミットはゲーム差分の公開を意味しない。
