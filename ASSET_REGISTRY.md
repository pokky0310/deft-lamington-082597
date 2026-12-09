# ASSET REGISTRY

> 現時点で3Dモデル・テクスチャ全件の棚卸しは未完了。以下は開発基盤で確認できた範囲のみ。

| Asset / group | 形式・用途 | 読込 / 管理 | 最適化状況 |
|---|---|---|---|
| ゲーム本体 | HTML / JS module | Pages artifactのworld159-preview.html | 単一module内の構造調査が必要 |
| 車両・スポイラー関連 | Three.js mesh / geometry | ゲームmodule内で生成・参照 | Stage132でスポイラー支持部のVector3再利用 |
| 3D外部素材 | GLB等 | 個別一覧未取得 | 未監査 |
| テクスチャ | 画像等 | 個別一覧未取得 | 圧縮形式・重複・atlas状況は未監査 |
| QA撮影 | PNG | Actions artifact world159-real-game | ゲーム素材ではなく検証成果物 |

## 次回棚卸し
- 実際の読み込みURL / ファイル名 /形式 /容量を抽出
- 重複ロードと共有可能な素材を特定
- GLBごとのmesh / material / texture / triangle数を記録
- LODの有無と遠距離代替表現を記録
- 使用箇所と削除影響を確認してから不要素材を判定
