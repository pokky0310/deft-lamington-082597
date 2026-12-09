# TEST MATRIX

| 変更種別 | 必須検証 | 合格条件 | 状態 |
|---|---|---|---|
| 色・材質 | 実ゲーム撮影 | 対象箇所が意図どおり表示 | Stageごと |
| 家具・建物配置 | 実撮影・位置確認 | 浮き・貫通・隙間がない | 未一括整備 |
| 車両造形 | 正面・側面・斜め撮影 | 形状・比率・接地が自然 | 未一括整備 |
| 当たり判定 | 該当箇所の実移動 | 壁抜け・侵入不可の誤判定なし | 未一括整備 |
| カメラ | 視点操作 | 上下左右・追従が意図どおり | 未一括整備 |
| エレベーター | 乗降・昇降 | 表示・階層・着地が正常 | 未一括整備 |
| 軽量化 | 同条件の前後比較 | 機能維持と負荷改善 | Stage132は局所確認 |
| コード整理 | 構文・関連機能QA | 既存機能を維持 | 未一括整備 |
| 大規模変更 | 関連範囲の総合QA | 重大エラーなし | Stageごと |

## QAランナー
- world159-qa-shortcuts.mjs
- visual: 実ゲームの描画と撮影
- movement: キー / マウス / タッチ操作を伴う確認
- syntax: 構文中心。見た目や操作を伴う変更には使用しない

## Stage132の検証
- [x] Python構文検査
- [x] ゲームmodule JavaScript構文検査
- [x] 実ブラウザ起動
- [x] WebGL描画確認
- [x] QA hookの有限値・Vector3保持数確認
- [x] 実ゲームPNG撮影
- [x] console exceptionなし
- [x] 一時QAページ削除・既存アセット差分確認
- [x] Pages公開後のHTML・build marker一致

## Stage134 — 低 / 高画質の三角形QA
- [x] 初期lowでcoastal detail 141aが非表示
- [x] highへ切替時にcoastal detail 141aが表示
- [x] lowへ戻した際に非表示へ復帰
- [x] low: 1,979,170 triangles / 729 draw calls
- [x] high: 5,941,733 triangles / 4,627 draw calls
- [x] forest floor mobile variant 128,260 triangles
- [x] 実ゲームPNG 3枚
- [x] WebGL contextLost=false、console exceptionなし
- [x] Pages公開HTML / marker照合

## Stage135 — camera scratch vectors
- [x] 5個のscratch Vector3が初期化される
- [x] 12フレーム以上の通常視点更新で全座標が有限
- [x] 一人称へ切り替えて12フレーム以上更新
- [x] 通常視点へ復帰して12フレーム以上更新
- [x] camera position / quaternionが有限値
- [x] WebGL contextLost=false、console exceptionなし
- [x] 実ゲームPNG 3枚
- [x] Pages公開HTML / marker照合
