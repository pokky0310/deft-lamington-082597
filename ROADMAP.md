# ROADMAP

## Stage133 — 開発基盤・可視化
- [x] AGENTS.md / ARCHITECTURE.md / CODE_MAP.md / CHANGELOG.md / KNOWN_ISSUES.md / ROADMAP.md / PERFORMANCE.md / TEST_MATRIX.md / ASSET_REGISTRY.mdをGitHub内に配置
- [x] mainブランチの追跡対象コードを棚卸しし、確認できた補助コードの関数マップをCODE_MAP.mdへ記録
- [ ] Pages公開HTML moduleの全関数・状態マップを実コードから補完（artifact内の巨大HTMLを未取得）
- [ ] 既知不具合の再現状況を整理
- [ ] スマートフォン実機の基準測定条件を定義

## Stage134 — メインループ調査
- [x] 公開HTML moduleのanimateと主要状態を取得・解析
- [x] animate内の主要責務を入力・カメラ・車両・交通・変形・ワールド分岐・描画に分類（詳細な責務分離は継続）
- [ ] 毎フレームnew / clone / 配列生成 / DOM検索の候補を抽出
- [ ] 既存の動作と負荷の基準値を保存
- [ ] 削除ではなく置換・統合を優先して重複処理を整理

## Stage135 — 測定に基づく軽量化
- [ ] CPU/GPU bottleneckを分離
- [ ] 近距離 / 遠距離の更新頻度を段階的に分離
- [ ] ガレージ・屋内・都市でdraw calls / triangles / frame timeを比較
- [ ] 改善前後で同一地点・同一端末・同一品質の比較

## その後
- チャンク / LOD / InstancedMesh / 空間衝突判定 / Asset管理を現状調査後に導入
- 自動品質調整
- スマートフォン実機での安定性向上
- グラフィック品質とワールド拡張

各Stageは実装・関連QA・実撮影・公開確認が終わった範囲のみ完了にする。未測定・未確認の項目は完了にしない。

## Stage134 — 三角形数の削減
- [x] low / mobileで高密度coastal detailを描画対象から外し、highで復帰
- [x] low / mobileでforest floor / garden shrubs / garden canopyのmobile variantを選択
- [x] 実ブラウザで低 / 高画質の描画triangles・draw callsを記録
- [ ] coastal detailの低画質用軽量GLBを作成し、非表示ではなくロード容量・GPUメモリも削減
- [ ] 高画質5.94M trianglesの寄与元を屋外・住宅・地下に分けて調査

## Stage135 — メインループの割当削減
- [x] animate内のカメラ更新にある毎フレームVector3生成4箇所とclone1箇所を再利用ベクトルへ置換
- [x] 通常視点 / 一人称の切り替えと通常視点への復帰を実ブラウザで検証
- [ ] GC / frame timeの変化量を実測（今回のQAでは未取得）

- [x] Stage135をGitHub Pagesへ公開し、HTML / marker照合を確認（run #48）
