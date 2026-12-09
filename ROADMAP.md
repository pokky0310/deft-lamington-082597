# ROADMAP

## Stage133 — 開発基盤・可視化
- [x] AGENTS.md / ARCHITECTURE.md / CODE_MAP.md / CHANGELOG.md / KNOWN_ISSUES.md / ROADMAP.md / PERFORMANCE.md / TEST_MATRIX.md / ASSET_REGISTRY.mdを作成
- [ ] ゲーム本体moduleの関数・状態マップを実コードから補完
- [ ] 既知不具合の再現状況を整理
- [ ] スマートフォン実機の基準測定条件を定義

## Stage134 — メインループ調査
- [ ] animate内の処理を入力・カメラ・物理・AI・ワールド・UI・描画へ分類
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

各Stageは実装・関連QA・実撮影・公開確認が終わった範囲のみ完了にする。
