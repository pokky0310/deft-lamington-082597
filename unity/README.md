# TRANSFORMING WORLD — WORLD159 Unity U01

独立したUnityネイティブ版の引き継ぎ。対象: Unity 6.0 (6000.0.60f1), Built-in Render Pipeline, iPhone/Android向け。ブラウザ版Stage207、Godot N01のどちらも変更しません。

## 開く順番
1. Unity HubでUnity 6.0の指定バージョン、iOS Build Support（iPhone用）またはAndroid Build Supportを準備。
2. ZIPを展開し、Unity Hubの「Add / Add project from disk」で `WORLD159_UNITY_U01` フォルダそのものを指定する。GitHubソースだけを取得した場合は先に `python tools/prepare_from_public.py`（Python 3 + numpy）。素材のStage207識別情報・SHA-256が変われば中断します。
3. 初回Editorインポート完了後、メニュー `WORLD159 > Configure Mobile Pilot` を実行（Input設定変更で再起動を求められたら再起動）。`WORLD159 > Validate Imported Assets` を実行してから `WORLD159 > Open Native Pilot`、Play。
4. PCはWASD・Shift・Space・C・V・右ドラッグ・1/2（テスト階ボタン）、G（男女切替）。スマホは画面左移動、右ドラッグ視点、右ボタン。左右自然・上下反転。1F/2Fボタンは開発用の直接配置で、移動用エレベーターではありません。

## Unityへ実際に引き継いだ内容
- Stage207住宅の到達可能な4,038元メッシュ／2,825,291三角形を、N01の260区画としてEditorでネイティブMeshアセットへインポート。WebView/Three.js不使用。静的頂点照明近似・透明材質2種類。6区画のみ32bit index、その他16bit。元形状・色を保持した座標変換。
- N01床/壁メッシュと122家具AABBをMeshCollider/BoxColliderへ変換。移動・走行・ジャンプ・しゃがみ・視点切替・カメラ押し戻し・タッチUIのUnity実装。全衝突一致や螺旋階段の連続昇降はまだUnityで未検証。
- 元男性Dreyar（14,238三角形）・元女性Eve（27,207三角形）。元UV、JPEG、7クリップずつ（合計352フレーム）を保持。UVシームを保持しつつ、元の面頂点の重複を削減。頂点フレームは16bit量子化（最大誤差0.000019m程度）。元Catmull-Rom補間、足元の接地補正、30Hz頂点更新、再利用バッファ。男女は選択時のみ読み込む。しゃがみは暫定縦変形、元の姿勢別補正・乗車・着座は未移植。
- 独自の軽量Built-in ShaderLabシェーダーを用意。住宅は静的頂点照明、人物は元のテクスチャによるアンリット描画。URP/Metal実機での性能・視覚一致は未測定。照明、ガラス描画やカメラ動線はN01から差が出る可能性があります。

## テスト（重要）
Unity Editorが利用できない開発環境でデータ変換を検証しました。Unity EditorでのC# APIコンパイル、インポート、Play Mode、実機FPSは未確認です。過去のGodot試験結果はUnityの合格とは見なしません。Unityの実検証は `WORLD159 > Validate Imported Assets` を実行し、Main sceneのWORLD159 Unity U01オブジェクトの `Run Qa On Play` を有効にしてPlay（テスト用）。スタンドアロンの起動引数 `--world159-qa` でも試験でき、各階の歩行や入力・衝突をJSONに記録し、グラフィック環境で実撮影します。実測結果は `Application.persistentDataPath`。

ライセンス認証済みEditorがあるPCのヘッドレス資産検証：
`Unity -batchmode -nographics -projectPath <PROJECT_PATH> -executeMethod World159.Editor.World159EditorTools.BatchValidate -logFile unity-validate.log`
`U01_EDITOR_VALIDATION_PASS` と終了コード0を確認してください。

## スマホアプリとして開くには
- iPhone: Unityの `WORLD159 > Build iOS Xcode Project` はXcodeプロジェクトまで。macOS/XcodeでApple Team ID・端末署名を設定し、実機ビルドまたはTestFlightへ。署名済みIPAやTestFlight配布はまだない。
- Android: Android Build Supportを導入し、`WORLD159 > Build Android Debug APK` で開発ビルド。端末へのインストール・動作確認は別途。
- 既成UnityライセンスやApple認証情報をチャットに送る必要はありません。本人のUnity Hub・Xcodeの正規サインインで行います。

## 次の引継ぎ
Unityの実動作検証→原版との差分（キャラクター姿勢・階段・玄関/リフト・ドア）→都市と車両のゾーン化→署名による実機比較。目標60FPSだが、現在はUnityでのFPS改善を確認していない。
