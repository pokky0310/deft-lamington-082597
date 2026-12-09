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

## 2026-12-09 — Stage133 開発ドキュメント基盤
- AGENTS.md / ARCHITECTURE.md / CODE_MAP.md / CHANGELOG.md / KNOWN_ISSUES.md / ROADMAP.md / PERFORMANCE.md / TEST_MATRIX.md / ASSET_REGISTRY.mdをmainへ追加。
- Stage132の検証値とheadless環境の制約をPERFORMANCE.md / KNOWN_ISSUES.mdに記録。
- ゲーム本体の関数マップ・素材一覧の完全監査は未完了。公開HTML moduleの全体走査後に補完する。
- 文書のみの更新であり、ゲーム本体のHTMLやPages公開内容は変更していない。


## 2026-12-09 — 開発基盤監査（Stage133 継続）
- mainブランチの追跡対象ファイルを調査し、補助JS/Pythonの確認済み関数・責務をCODE_MAP.mdへ追記。
- ASSET_REGISTRY.mdを実ファイル群に基づいて整理。GLB / texture全件の棚卸しや現行公開版への適用状況は未確認として明記。
- ROADMAP.mdを更新し、文書整備と公開HTML moduleの未調査部分を分離。
- 公開ゲーム本体はPages artifact内の巨大な単一HTML moduleであり、リポジトリ内の補助スクリプトを実行時コードと混同しない方針を明文化。
- この工程ではゲーム本体コードの変更・公開は行っていない。
