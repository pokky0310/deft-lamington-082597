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

## 2026-12-09 — Stage134 実ブラウザQA
条件: headless Chrome + SwiftShader、1000×650、初期ワールド視点、低画質 / 高画質を切り替え。実機FPS測定ではない。

| 指標 | 低画質 | 高画質 |
|---|---:|---:|
| renderer.info.render.triangles | 1,979,170 | 5,941,733 |
| renderer.info.render.calls | 729 | 4,627 |
| WebGL contextLost | false | false |
| QA screenshot | 成功 | 成功 |

- 低画質におけるcoastal detail 141a: 973,956 triangles / 88 meshes、visible=false。
- 高画質へ変更すると同モデルがvisible=trueへ復帰。
- 低画質へ戻すと1,979,170 trianglesへ復帰。
- forest floorはmobile variantで128,260 triangles。
- Stage132基準の2,988,634 trianglesから1,009,464減（約33.8%）。初期画面の一回のQA比較であり、端末・視点・ロード完了状態によって値は変化する。
- 低画質でモデルを非表示にしているだけなので、GPU draw trianglesは減るがGLBのメモリ占有は残る。

## Stage134の次の測定課題
- 高画質5.94M triangles / 4,627 draw callsの主な寄与元を屋外・住宅・地下で分離する。
- scene rootのgeometry合計はロード済み全体の概算で、renderer.infoの実描画trianglesと混同しない。
- CPU/GPU時間、frame-time p95、長時間メモリは未測定。

## 2026-12-09 — Stage135 camera allocation reduction
- animate(manual63)内のカメラ更新に存在した4個の `new THREE.Vector3(...)` と1個の `cPos.clone()` を、5個のmodule-scope scratch Vector3へ置換。
- 対象はlook target、first-person local offset、first-person sight target、third-person aim direction、aim target。
- QAは通常視点→一人称→通常視点復帰。scratchVectors=5、scratchFinite=true、cameraFinite=true、contextLost=false。
- QA中の描画量: rear 1,979,170 triangles / 729 calls、first-person 778,416 triangles / 252 calls。視点の可視範囲が異なるため、これらを最適化前後のFPS / GPU性能比較として解釈しない。
- 削減できたのはこのカメラ経路の明示的なVector3生成とclone。GC停止時間やframe-time改善量は未測定。


## 2026-12-10 — Stage142/143 asset pressure and mobile LOD
Stage142 / Stage143の同一QA条件（headless Chrome + SwiftShader、スマホ表示エミュレーション、low品質、住宅ガレージ内）で取得。実機性能値ではない。

| 指標 | Stage142 | Stage143 | 差 |
|---|---:|---:|---:|
| 読み込み対象gzip合計 | 41.73MB | 35.94MB | -13.9% |
| 読み込み対象展開後合計 | 106.85MB | 95.95MB | -10.2% |
| coastal woodland gzip | 14.13MB | 8.34MB | -41.0% |
| coastal woodland展開後 | 30.18MB | 19.29MB | -36.1% |
| coastal woodland triangles | 1,552,749 | 1,085,216 | -30.1% |

- Stage143のmobile LODはスマホ向けモデルの転送・展開量を削減した。デスクトップモデルは変更していない。
- renderer.infoの描画trianglesは両QAで420,695のまま。ガレージ内のQA視点であり、森林モデルが画面内に入った状態での描画差分ではない。
- frame time / FPSはheadless + SwiftShaderのばらつきが大きく、Stage143によるゲームプレイFPS改善とは結論づけない。森林専用視点と実機計測は未取得。


## 2026-12-24 — Stage207 実プレイ検証・公開
条件: GitHub Actionsの同一headless Chrome / SwiftShader環境、モバイル画面844×390、同一描画比率0.52。住宅1F/2Fの固定ルート実歩行20フレームずつ。Stage205公開版とStage207候補を同一run内で比較。

| 指標 | Stage205 | Stage207 | 差 |
|---|---:|---:|---:|
| 歩行平均FPS（両階合算） | 1.8769 | 2.0705 | +10.31% |
| 1F FPS | 1.6780 | 1.9043 | +13.48% |
| 2F FPS | 2.1293 | 2.2685 | +6.54% |
| 1F draw calls | 1481 | 1402 | -5.33% |
| 1F triangles | 1418308 | 1000079 | -29.49% |
| 2F draw calls | 1272 | 1265 | -0.55% |
| 2F triangles | 670587 | 569726 | -15.04% |
| 全体ロード | 20.332s | 18.148s | -10.74% |
| 1F frame p95 | 614.7ms | 536.1ms | -12.79% |
| 2F frame p95 | 482.3ms | 456.4ms | -5.37% |

- Stage206は別runで平均FPS +4.53%（2.2478→2.3497）で5%公開基準未達。不公開。Stage207は拡張した安全な遮蔽判定（カメラ空間OBB、1F 128×64、細粒度の屋外クラスタ）を追加。
- Stage207 run https://github.com/pokky0310/deft-lamington-082597/actions/runs/51460012654 はQA / アセット照合 / Pages公開 / 公開物照合が全て成功。実画像16枚 artifact 17716054610。固定画面6枚の比較における最大平均画素差0.0333/255、35以上変化した画素の最大割合0.00821%。
- 実機FPS・GPU時間・長時間メモリは未取得。別runのFPS絶対値は環境差があるため直接比較しない。PC版は変更なし。


## 2026-12-24 — Stage208 未公開候補
同一runでStage207公開版とStage208候補を比較。1F/2F 歩行20フレームずつ、headless Chrome / SwiftShader、モバイル844×390。

| 指標 | Stage207 | Stage208 | 差 |
|---|---:|---:|---:|
| 平均FPS | 1.2355 | 1.2403 | +0.39% |
| 1F FPS | 1.1256 | 1.1438 | +1.61% |
| 2F FPS | 1.3691 | 1.3547 | -1.05% |
| 1F draw calls | 1402 | 947 | -32.45% |
| 2F draw calls | 1265 | 1064 | -15.89% |
| 1F triangles | 1000079 | 1000080 | ほぼ同一 |
| 2F triangles | 569726 | 569726 | 同一 |
| furniture render-proxy vertices | 483334 | 74546 | -84.58% |
| full load | 27.494s | 25.209s | -8.31% |

- 135家具プロキシの参照頂点を削減。178軽量プロキシメッシュ、14空間区画バッチ。元の衝突モデルは保持。固定画像6枚の最大平均画素差0.00237/255。実画像16枚。
- 同一runでもFPS改善が5%未満で、2Fでわずかに退行したため公開ゲート不合格。Stage207公開版維持。根本的な残課題は描画三角形・シェーダー等の負荷。描画命令数の削減と実FPS改善を混同しない。
- 実行 https://github.com/pokky0310/deft-lamington-082597/actions/runs/51463000977 artifact 17716903598。Stage209候補では限定された静的屋外景観の距離別LODを検証予定。実機性能未確認。


## 2026-12-24 — Stage209 未公開候補
同一run、Stage207公開版と距離別LOD候補を比較。1F/2F 実歩行、headless Chrome / SwiftShader、モバイル844×390。
- 平均FPS 1.6639 → 1.6725 (+0.52%)、全体ロード 21.622s → 20.944s。別runと絶対値比較しない。
- 103対象meshのうちLOD生成済み1件、source 7,615 triangles → proxy 6,189 triangles。実描画でLOD使用0、削減0。生成コスト制限によるスキップ32。実プレイ効果を確認できなかった。
- 固定画面6枚の最大平均画素差0.00451/255、35以上変化の最大比率0.00395%。しかし1F FPS退行、合算5%改善基準未達のため不公開。Stage207維持。
- 実行 https://github.com/pokky0310/deft-lamington-082597/actions/runs/51464579025 artifact 17719030453。
- 次のStage210は公開物を変更せず診断用QAのみ。影、材質、解像度、屋外・住宅描画、実描画命令、scene renderを切り分ける。GPU実行時間とCPU render時間の区別に注意。


## 2026-12-27 — Stage210 描画ボトルネック診断（公開変更なし）
GitHub Actionsの実ブラウザ。headless Chrome / ANGLE SwiftShader、モバイル844×390、固定カメラ。各モード3ウォームアップ＋12計測フレーム、順次比較。通常比率0.52→0.50へ小幅な自動画質変動あり。GPU timer queryは利用可能だが今回はGPU実行時間未測定。

| mode | 1F FPS | 2F FPS | calls 1F / 2F | triangles 1F / 2F |
|---|---:|---:|---:|---:|
| full | 1.312 | 1.660 | 1406 / 1267 | 1004509 / 571890 |
| noShadow | 1.267 | 1.655 | 1406 / 1267 | 1004509 / 571890 |
| flat | 3.698 | 4.774 | 1406 / 1267 | 1004509 / 571890 |
| lowRes | 2.161 | 2.763 | 1406 / 1267 | 1004509 / 571890 |
| noOutdoor | 2.301 | 2.487 | 1221 / 842 | 550524 / 289927 |
| noHouse | 2.646 | 3.469 | 345 / 640 | 718742 / 470458 |
| noDraw | 32.389 | 46.048 | 0 / 0 | 0 / 0 |
| noScene | 60.453 | 60.211 | 0 / 0 | 0 / 0 |

- 通常復帰時のFPSは1F 1.426、2F 1.687。影は既に無効。簡易材質は同draw calls/trianglesで約2.8倍。低解像度は0.338/0.325。屋外・住宅停止は診断のためのみで常用不可。
- 描画命令省略でも32/46 FPS、scene render停止では60/60 FPS。描画・シェーディング側が優先。ソフトウェア描画による測定値であり実機FPSではない。
- 住宅1F/2Fの正常描画復帰を撮影。各階KeyW移動1.160m、WebGL context lossなし。診断ログの完了マーカー後、公開ゲートを意図的に失敗させStage207維持。
- 実行 https://github.com/pokky0310/deft-lamington-082597/actions/runs/52097373221 artifact 17970374709。
- Stage211では静的ルート内の非金属・高粗度・不透明材質に限定して直接光のBRDFを軽量化する。元の材質は維持、対象だけ別材質を用い、厳格な画素差・実歩行FPS・ロード・衝突ゲートで判定。


## 2026-12-27 — Stage211 未公開候補
同一run、Stage207公開版 vs Stage211。モバイル844×390、比率0.52固定、headless SwiftShader、実歩行20フレーム/階。

| 指標 | Stage207 | Stage211 |
|---|---:|---:|
| 合算FPS | 1.69163 | 1.67932 |
| 1F FPS | 1.56185 | 1.54744 |
| 2F FPS | 1.84493 | 1.83577 |
| 1F calls / triangles | 1402 / 1000079 | 1402 / 1000079 |
| 2F calls / triangles | 1265 / 569726 | 1265 / 569726 |
| full load | 21.175s | 21.029s |
- 静的高粗度の非金属材質への軽量な直接光反射近似。42材質、47プログラムcompile、16,741累積draw、compile失敗0。画像6枚の最大平均画素差0.007393/255、35以上差の最大割合0.00304%。
- 合算FPS -0.73%、1F・2F退行、1F p95 662.5→705.1ms。画像差は十分小さいが改善にならず不公開。Stage207維持。
- 実行 https://github.com/pokky0310/deft-lamington-082597/actions/runs/52098227029 artifact 17971552656。
- 次は高頻度の静的照明計算を頂点/事前計算へ移し、より広い材質に適用する方式を検討。個別候補の比較と画素差・実歩行ゲートを継続。
