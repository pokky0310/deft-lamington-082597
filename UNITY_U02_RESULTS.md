# TRANSFORMING WORLD — WORLD159 Unity U02

Unity 6.0 (6000.0.60f1), Built-in Render Pipeline、iPhone/Android向け。U01を独立して引き継いだ住宅パイロット。ブラウザStage207、Godot N01、Unity U01はそのまま保存。

## 開き方
1. ZIPを解凍し、Unity Hub > Add project from disk > WORLD159_UNITY_U02 フォルダを指定。
2. Unity 6.0の指定バージョンを使い、初回インポート完了後、WORLD159 > Configure Mobile Pilot（必要であればエディタ再起動）> Validate Imported Assets > Open Native Pilot > Play。
3. PC: WASD・Shift・Space・C・V・右ドラッグ・1/2（開発用階移動）・G（男女切替）・L（LOD切替）。スマホ: 左移動・右視点・画面ボタン。上下反転、左右自然。LOD OFFはU02近距離モデルのみ。
4. FPSと住宅モデルの現在選択中の三角形合計を表示。これは実際の画面内提出三角形数ではない。

## U02：描画負荷改善
- U01 2,825,291三角形から、近距離1,410,409三角形（50.1%減）、全遠距離選択時858,775（69.6%減）。
- 元の4,038元メッシュの境界を越えず、VTK 9.3.1のDecimateProで辺とトポロジーの保持を優先する。元頂点・元頂点色のペアを検査。透明5,068三角形は未変更。近距離8mm、遠距離35mmの双方向サンプル表面距離を品質ゲートとし、不合格は元モデルを保持。有限サンプルなので連続表面の最大誤差は保証しない。
- 260区画のうち40区画に遠距離メッシュを追加。カメラから両メッシュの合成AABBまでの距離、画面縦解像度、FOV、ヒステリシス（投影誤差1.5px以下で遠距離、2.0px超で近距離）で0.15秒ごとに切替。単一RendererのsharedMeshを差し替え、フレーム毎の新規Mesh生成なし。近距離と遠距離両方の静的メッシュをロードするので、実際のメモリと切替時のGPU負荷は要測定。
- U01の衝突バイナリを完全に保持（2メッシュ+122箱）、男女アバターの原データもバイト一致。
- 住宅バイナリ60,355,562バイト→44,569,950バイト（26.2%減、遠距離メッシュ40個も含む）。Unityビルド容量・起動時間・実機FPSの測定値ではない。
- EGL/GLES3ソフトウェアレンダラーによる同一カメラの元モデル/近距離/遠距離の実描画比較は qa/render_proxy。Unityの描画結果ではない。1F/2F/外観近距離の画素最大RGB差8以下の割合は99.44%, 98.18%, 99.84%。遠距離を近くで強制表示した画像も含むが、ゲームは距離に応じ切替。

## 検証
qa/mobile_qa.json: Pythonで近/遠データ・衝突payload・アバターの同一性検査済み。qa/u01_baseline_data_qa.json はU01の原データ検証記録。
Unity実行環境・ライセンスがないため、Unity Editor APIコンパイル・インポート・Play・モバイルFPS・ロード時間は未実測。
UnityのMainシーンで Run Qa On Play を有効にしてPlay、または起動引数 --world159-qa で自動QA。1F/2F歩行・ジャンプ・しゃがみ・視点・衝突・男女切替・LOD強制遠距離/近距離・スクリーンショットを試験し、画面ありの場合90フレームずつ平均FPS/中央値/P95フレーム時間をJSONに書き出す。ロード計測はUnityのStartからシーン準備完了までで、アプリ起動全体を含まない。測定は Application.persistentDataPath/unity_u02_qa.json。
Editor headless assets: Unity -batchmode -nographics -projectPath <PROJECT_PATH> -executeMethod World159.Editor.World159EditorTools.BatchValidate -logFile unity-validate.log 。成功は U02_EDITOR_VALIDATION_PASS。

## ソースから生成
Python 3.12、numpy、vtk==9.3.1（PillowとMesa EGL/GLES3は任意の画像比較時のみ）。python tools/prepare_from_public.py は固定Stage207素材を検証・U01から再構築・U02変換・照合。環境変数 WORLD159_RENDER_PROXY=1 で代替レンダラーによる比較も実行。GitHubのCIはライセンス不要のデータテストであり、Unity実行テストではない。素材が元のStage207から変わった場合、処理は停止。

## 次
Unity Editorでの実動作検証とiPhone実機速度計測、次に人物姿勢・螺旋階段/玄関/リフト/ドア、都市・車両の移植。iPhoneアプリ化にはUnity iOS Build Support、Mac/Xcodeでの正規署名が必要。IPA/APKはまだ未作成。目標60FPS・ロード10秒以内は未達成判定ではなく未測定。


Local proxy QA: {
  "renderer": "llvmpipe (LLVM 19.1.7, 256 bits)",
  "unity_runtime_verified": false,
  "width": 960,
  "height": 540,
  "comparison": [
    {
      "view": 0,
      "variant": "near",
      "mean_abs_rgb_255": 0.4636612654320988,
      "rmse_rgb_255": 2.403022050857544,
      "pixels_max_delta_le_8_pct": 99.44116512345678
    },
    {
      "view": 0,
      "variant": "far",
      "mean_abs_rgb_255": 1.2553285751028807,
      "rmse_rgb_255": 8.184385299682617,
      "pixels_max_delta_le_8_pct": 97.19714506172839
    },
    {
      "view": 1,
      "variant": "near",
      "mean_abs_rgb_255": 0.6407407407407407,
      "rmse_rgb_255": 2.0425076484680176,
      "pixels_max_delta_le_8_pct": 98.18248456790123
    },
    {
      "view": 1,
      "variant": "far",
      "mean_abs_rgb_255": 1.5607683899176954,
      "rmse_rgb_255": 3.5603573322296143,
      "pixels_max_delta_le_8_pct": 94.50327932098766
    },
    {
      "view": 2,
      "variant": "near",
      "mean_abs_rgb_255": 0.05810249485596708,
      "rmse_rgb_255": 1.1063965559005737,
      "pixels_max_delta_le_8_pct": 99.84452160493828
    },
    {
      "view": 2,
      "variant": "far",
      "mean_abs_rgb_255": 0.06578960905349794,
      "rmse_rgb_255": 1.2766757011413574,
      "pixels_max_delta_le_8_pct": 99.88483796296296
    }
  ]
}
Local binary QA: {
  "near_triangles": 1410409,
  "all_far_triangles": 858775,
  "far_variants": 40,
  "near_far_binary_exact": true,
  "original_collision_payload_exact": true,
  "original_avatar_data_exact": true,
  "collision_payload_sha256": "17fc47137b552e6ff3c42c4a89237325c8886da0233b36b58b268f4d4533bed7",
  "unity_runtime_verified": false
}