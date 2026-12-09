# PERFORMANCE

## 記録ルール
- 端末、OS、ブラウザ、GPU、解像度、品質設定、エリア、カメラ位置、測定時間を記録する。
- FPS平均だけでなくframe timeの中央値・95 percentile・可能なら1% lowを保存。
- CPUとGPUの測定値を分ける。renderer.infoは描画量の指標であり、GPU時間そのものではない。
- headless SwiftShaderの値を実機性能へ外挿しない。

## 2026-12-09 — Stage132 QA
| 指標 | 値 | 条件・解釈 |
|---|---:|---|
| QA frame | 49 | 実ブラウザQA hook |
| draw calls | 729 | renderer.info.render |
| triangles | 2,988,634 | renderer.info.render |
| WebGL context lost | false | QA時 |
| HUD FPS | 0.8 | headless Chrome + SwiftShader。実機性能比較には不適 |
| supports | 2 | スポイラー支持部 |
| cachedVectors | 8 | 2支持部 × 4 Vector3 |
| finite | true | 対象ベクトル・メッシュ座標 |

## 未取得
- CPU/GPU frame time
- 実機の平均FPS / 1% low
- メモリ使用量と長時間推移
- 他エリアとの同条件比較

## 60FPSの基準
60FPSのフレーム間隔は16.67ms。CPU/GPUは個別に測定し、片方のボトルネックを特定する。全エリア・全端末での達成を確認するまでは「60FPS達成」と表現しない。
