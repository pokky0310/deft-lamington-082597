# ASSET REGISTRY

> mainブランチの追跡対象ファイルとStage132までの記録から確認できた範囲。公開HTMLに埋め込まれた素材やartifact内部の全件棚卸しは未完了。

## 確認できた資産群

| Asset / group | 形式・用途 | 読込 / 管理 | 最適化状況 |
|---|---|---|---|
| ゲーム本体 | HTML / JS module | Pages artifactのworld159-preview.html | 単一module内の構造調査が必要 |
| 車両・スポイラー関連 | Three.js mesh / geometry | ゲームmodule内で生成・参照 | Stage132で支持部Vector3再利用 |
| 人物モーション補助 | JS差分ファイル | world159-motion74.js / 75.js / 82.js | WeakMap等のcache使用箇所あり。公開版への適用状況は未確認 |
| 建築・室内補助 | JS差分ファイル | world159-static66.js / world159-interior81.js / world159-civic.js | バッチ化・材質共有のコード断片あり。現行適用状況は未確認 |
| 地形・植生補助 | JS差分ファイル | world159-curve58.js / 59.js / grass60.js / valley70.js | 曲線メッシュ・地形処理。実際の素材数は未集計 |
| 衝突・LOD・性能補助 | Python差分生成ファイル | world159-collision.py / world159-lod*.py / world159-performance*.py | 生成処理の存在を確認。現行公開版への適用状況は未確認 |
| 3D外部素材 | GLB等 | main tree上で対象ファイルを全件確認できていない | 未監査 |
| テクスチャ | 画像等 | 個別一覧未取得 | 圧縮形式・重複・atlas状況は未監査 |
| QA撮影 | PNG | Actions artifact world159-real-game | ゲーム素材ではなく検証成果物 |

## 次回棚卸し
- 実際の読み込みURL / ファイル名 / 形式 / 容量を抽出
- 重複ロードと共有可能な素材を特定
- GLBごとのmesh / material / texture / triangle数を記録
- LODの有無と遠距離代替表現を記録
- 使用箇所と削除影響を確認してから不要素材を判定
- 補助スクリプトの現行適用状況を公開HTMLと照合する

## 主要GLBのtriangle inventory（Stage132 Pages artifact内JSONから算出）
| Asset | triangles | low/mobile variant | variant triangles |
|---|---:|---|---:|
| coastal_woodland142.glb | 4,647,730 | coastal_woodland142_mobile49.glb | 1,552,749 |
| CLIFF_HOUSE_V84_WORLD.glb | 4,340,580 | CLIFF_HOUSE_V84_WORLD_mobile50.glb | 3,437,556 |
| garden_canopy142.glb | 1,286,164 | garden_canopy142_mobile51.glb | 198,696 |
| coastal_detail141a.glb | 973,956 | なし。Stage134ではlow/mobile時に非表示 | — |
| coastal_detail141b.glb | 460,252 | なし | — |
| garden_shrubs141.glb | 274,400 | garden_shrubs141_mobile51.glb | 110,048 |
| forest_floor138.glb | 251,796 | forest_floor138_mobile52.glb | 128,260 |
| forest_ferns140.glb | 250,790 | forest_ferns140_mobile52.glb | 69,347 |

- JSON accessor countから算出したGLBファイル単体のtriangle数。sceneでの実描画数とは異なる。
- Stage134はlow/mobileで一部mobile variantを使用する。coastal_detail141aはロードしたまま非表示なので、次段階では軽量GLBの作成または遅延ロードを検討。


## Stage143 mobile woodland variant
| Asset | Source | triangles | GLB bytes | gzip bytes |
|---|---|---:|---:|---:|
| coastal_woodland142_mobile52.glb | mobile49, 0.45m grid | 1,085,216 | 19,287,696 | 8,336,772 |

- mobile49比でtriangle約30.1%、GLB bytes約36.1%、gzip bytes約41.0%削減。
- ビルド時にworld159-next.pyがworld159-lod49.pyのreducerを呼び出して生成し、Pages artifact内に配置する。mainには生成済みバイナリを直接コミットしない。
- スマホ / low / mobile品質のみ使用。デスクトップ品質は元モデルを維持。
- 専用森林視点での外観比較は未実施。
