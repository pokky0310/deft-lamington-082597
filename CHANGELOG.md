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

## 2026-12-09 — WORLD159 Stage134
- 低画質 / mobile品質では「WORLD131 coastal woodland and roadside」を非表示にし、high / standardでは表示する。品質変更時にも表示状態を切り替える。
- 低画質 / mobile品質でforest floor、garden shrubs、garden canopyに軽量GLB variantを選択。
- 実ブラウザQAで低画質1,979,170 triangles / 729 draw calls、高画質5,941,733 triangles / 4,627 draw callsを記録。WebGL contextLost=false、console exceptionなし。
- 低画質では973,956 triangles / 88 meshesのcoastal detailを描画対象から外し、高画質へ戻すと表示復帰することを確認。
- 低画質のforest floorはmobile variantの128,260 trianglesを確認。
- Stage132のQA基準2,988,634 trianglesと比較すると、今回の低画質初期画面は1,009,464 triangles少ない（約33.8%減）。単一QA視点・headless Chrome/SwiftShaderでの比較であり、全エリア・実機の削減率を保証するものではない。
- GitHub Actions run #47 / 48293466781: success。実ブラウザ撮影3枚、構文・QA・Pages公開HTML/marker照合に合格。
- 注意: coastal detailは低画質時も読み込み済みでvisible=falseとするため、描画三角形は減るが、このモデルのロードメモリや転送量は削減していない。

## 2026-12-09 — WORLD159 Stage135
- animate(manual63)のカメラ更新経路にあった毎フレームのnew THREE.Vector3 4箇所とcPos.clone()を削減。
- moduleスコープにcameraLookTarget134 / cameraLocalOffset134 / cameraSight134 / cameraAimDirection134 / cameraAimTarget134を1回だけ確保し、set / copy / addScaledVectorで再利用。
- 実ブラウザQAで通常視点→一人称→通常視点復帰を確認。5個のscratch vectorがVector3であり、全座標が有限値。camera position / quaternionも有限値。
- QA中のrenderer stats: 通常視点 1,979,170 triangles / 729 calls、一人称 778,416 triangles / 252 calls。視点で可視範囲が変わるため性能改善量としての直接比較はしない。
- WebGL contextLost=false、console exceptionなし、実ゲーム撮影3枚。
- GitHub Actions run #48 / 48295131103: success。Pages公開後HTML・marker照合も成功。


## 2026-12-10 — WORLD159 Stage142 / Stage143
- Stage142で実際の読み込み管理情報をQAへ追加。スマホ表示の読み込み対象9件、圧縮合計41,730,994 bytes、展開後106,845,908 bytes、失敗0件を確認。
- 主要な負荷対象はcoastal_woodland142_mobile49（展開後30,182,140 bytes / 1,552,749 triangles）と住宅mobile50（展開後53,990,696 bytes）。
- Stage143で既存mobile49からmobile52をビルド時生成。0.45m voxel + 頂点色グルーピングで1,552,749 → 1,085,216 triangles（約30.1%減）、GLB 30,182,140 → 19,287,696 bytes（約36.1%減）、gzip 14,127,291 → 8,336,772 bytes（約41.0%減）。
- スマホ向けローダーのみmobile52へ切替。デスクトップ向けcoastal_woodland142.glbは変更なし。
- 読み込み対象合計は圧縮41,730,994 → 35,940,475 bytes（約13.9%減）、展開後106,845,908 → 95,951,464 bytes（約10.2%減）。
- 実ブラウザの移動QA、スクリーンショット2枚、構文検査、WebGL context、Pages公開後のHTML / marker / JS / gzip照合が成功。GitHub Actions run 48444018706。
- 制約: QAスクリーンショットの視点は住宅ガレージ内であり、森林モデル自体の見た目を専用視点で比較したものではない。フレーム時間はheadless Chrome + SwiftShaderの値であり、実機FPS改善の証拠には使わない。

### Native U19 — source-mode garage preview (Unity branch only)
- Reuses U11's original 27-mode fleet / 951 source samples; per-vehicle Editor hash/UUID/TRS/visibility QA stages a dedicated resource only on successful source-pose checks, including reload of the runtime prefab. Failed assets remain unavailable.
- Adds an independent B1 preview with land/air/sea/dive/available bike tracks, orbit, play/pause, first/last controls. Asynchronous per-car load; cancellation cannot display a stale car; original land model restored on exit. Preserves NEXUS-specific driving and other land driving, roof controls, storage, source web release.
- Adds non-Unity clock tests, U19 source packaging workflow and explicit fidelity gate. Original dynamic geometry, material/instance changes and non-NEXUS driving physics are not claimed complete. Actual Unity compile, scene/preview rendering, input, Windows/iPhone player performance and iOS installation remain unverified.
