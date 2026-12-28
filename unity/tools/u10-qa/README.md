# WORLD159 U10 独立性能計測・負荷制御モジュール

この差分は U09 の保存場所を確認できない状態で作成した**独立モジュール**。
GitHubで確認できた U02 ブランチから分離し、元の WORLD159、U02、公開ページを変更しない。
U09（海洋、水中、飛行、レース、変形等）へ統合したものではない。
既存のゲームスクリプトを変更せず、Unity 6 のプロジェクトへ移植するための準備。

## 改善対象

- 実ゲームの2秒ごとの平均FPS、平均・P95・最大フレーム時間、Unity確保/予約メモリ、解像度、品質段階を測定。メインループでバッファ再確保なし。P95は窓の終端だけ並べ替える。
- ゲーム操作可能になるまでの Unity 起動時計を記録する。ゲーム側で操作可能を明示するまで「未測定」とする（OSの起動時間は含まない）。
- 60FPSを目標に、連続する負荷超過窓でのみ品質を1段階下げ、連続6安定窓で回復。8秒切替間隔、起動後5秒ウォームアップ。通常は計測のみ。
- 明示的に許可した場合のみ、影の描画距離とネイティブLODGroupの距離バイアスを段階的に調整。対応カメラが指定された場合のみ動的解像度を変更する。元の設定を復元できる。
- 大量の魚・CPU車・航空機・船の**見た目の更新**のみ距離別に間引くためのタイミング関数。IDで更新時刻を分散し、停止復帰時の一括追い付き更新を禁止。位置・当たり判定・操作・交通・競技・ミッション・AI判断・リフトの更新には適用禁止。
- 画面解像度、影、LOD距離の変更は設計オプション。U02独自住宅LODとの連携はまだ行っていない。

## U09 正本へ移植する手順（正本を入手後）

1. 既存の `Assets/Scripts/Performance` と名前空間の衝突を確認し、2つの .cs を追加。元のゲーム資産、既存コントローラーは上書きしない。
2. 起動時にプローブが自動生成される。初期ゲーム進行（スポーン、衝突、操作有効）完了時に `World159.Performance.World159PerformanceProbe.MarkPlayable();` を1回呼ぶ。
3. 住宅1F、2F、ガレージ、都市車両、海上、水中、変形、航空、レース、ミッションごとの開始で `MarkPhase("garage")` 等を1回呼ぶ。状態が毎フレーム変化する場所には入れない。
4. 最初は計測のみで、全エリアの基準を取得。Android/iOS実機またはUnity Editorで3回同条件測定し、ベースラインのFPS中央値・P95・メモリ・起動時間を比較。
5. 必要に応じて `Instance.ConfigureAdaptive(true)` を呼び、影/汎用LODの復元を含めて検証。カメラを渡すのは、動的解像度をサポートし、他の制御機能との競合を解消したときだけ。車や人物などのネイティブLODGroup設定を実際に使う場合にLOD変化が生じる。
6. 見た目の高負荷処理に限り、各オブジェクトに `double nextVisualRefresh = -1;` と安定IDを保持し、以下を利用。ゲームの物理、位置、操縦、AIは既存更新のまま維持する。

```cs
var tier = World159.Performance.World159PerformanceProbe.CurrentTier;
double interval = World159.Performance.VisualCadence.IntervalSeconds(
    (transform.position - cameraPosition).sqrMagnitude, tier);
if (World159.Performance.VisualCadence.Due(
    ref nextVisualRefresh, Time.realtimeSinceStartupAsDouble, interval, stableId))
{
    RefreshCosmeticVisualOnly(); // 既存の見た目の更新。位置やゲームロジックを含めない。
}
```

7. `Instance.SaveReport()` を呼んで実測ログを保存。終了/バックグラウンド移行時も試行。出力は `Application.persistentDataPath/world159_u10_perf.json`。起動の実測点がない場合は -1。各セッションの最新180窓を保持する。
8. 影/解像度の劣化、HUDの可読性、海の表示、リフト、車、ミッション進行を確認。問題があれば `ConfigureAdaptive(false)` で元の設定に復元し、見た目更新の変更を戻す。

## 検証範囲

```sh
dotnet run --project unity/tools/u10-qa/World159U10QA.csproj -c Release
```

純C#のテストは窓統計、負荷の段階変化、時間リセット、近景の毎フレーム更新、800要素の合成更新回数を検証する。
800要素のテストは実際の魚や車両描画ではなく、FPS向上を保証しない。Unity Editor、iPhone実機、ビルド・署名・ロード時間の確認は別途必要。
既存アプリの実画面キャプチャ未取得。U09に未統合なので、完成版として公開しない。
