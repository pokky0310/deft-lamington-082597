# TRANSFORMING WORLD — Stage一括開発ショートカット

## 使い方（GitHub上で1回の実行）

1. リポジトリの **Actions** を開く。
2. **TRANSFORMING WORLD — Stage Batch** を選ぶ。
3. **Run workflow** を押す。
4. `apply_patch` を **ON** にして実行する。

これで現在の `world159-next.py` にまとめた変更を、1回のStageとして処理する。

- 既定のOFFは読み取り専用チェック。誤公開を防ぐ。
- ONにすると、既存の成功済みPages成果物を取得し、公開中HTMLとの一致を確認してからパッチを適用する。
- `patch_many([...])` に関連する変更を複数登録できる。全アンカーが各1回だけ一致した場合に限り、まとめて適用する。
- 構文検査と、QAモードに応じた実ブラウザ検証を実施する。
- 一時QAページを削除し、ゲーム本体以外の既存アセットが変わっていないことを確認する。
- すべて成功した場合だけGitHub Pagesへ公開し、公開HTMLとビルドマーカーを再照合する。
- どこかで失敗した場合は公開工程へ進まない。

## Stageの変更をまとめる方法

`world159-next.py` を1つのStageの変更一覧として扱う。小さな変更ごとにコミットせず、同じStageに属する改善を1つの `patch_many([...])` にまとめる。

```python
BASE_RUN = 0
LABEL = "WORLD159 StageXXX: short description"
QA = "visual"  # visual / movement / syntax

from world159_batch import patch_many, qa_page, write_qa

patch_many([
    ("unique old snippet A", "replacement A"),
    ("unique old snippet B", "replacement B"),
    ("unique old snippet C", "replacement C"),
])

# visual / movement の場合は、変更箇所に対応する実ブラウザQAも定義する。
```

実際の変更では、例示文字列を対象ゲームコードの正確なアンカーと置換内容に差し替える。アンカーの一致数が0または2以上なら中断する。

## QAモード

- `visual`: 実ゲームをブラウザで起動し、描画状態とスクリーンショットを確認。
- `movement`: 実際のキー・タッチ操作を含む動作確認。
- `syntax`: 構文検査中心。画面・操作の確認が必要な変更には使わない。

## 運用ルール

- 1 Stageに関連改善をまとめる。
- 公開前のベースHTML照合、アンカー一意性、構文検査、QA、アセット差分検査は省略しない。
- テスト失敗時は自動公開しない。原因をまとめて修正してから再実行する。
- `apply_patch` は意図してONにする。OFFのままならゲームを変更・公開しない。
