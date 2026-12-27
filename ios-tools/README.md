# WORLD159：Windows + iPhone 無料ネイティブアプリ化

**このブランチはビルド経路の準備。U02の住宅パイロットを完成版と称して配布しない。**
元のStage207の世界・画面・操作の照合が完了するまで、完成版の書き出しを
`unity/qa/native-fidelity-gate.json` で停止する。ブラウザ版と既存Unityブランチには変更を加えない。

## Windowsで先に必要な準備
- [Unity Hub](https://unity.com/download) をインストールし、利用条件を満たす場合は無料の Unity Personal を有効にする。
- Hubで Unity **6000.0.60f1** と **iOS Build Support** をインストール。
- [Git for Windows](https://git-scm.com/download/win) と [GitHub CLI](https://cli.github.com/) をインストール。
- [AltStore Classic の Windows 手順](https://faq.altstore.io/altstore-classic/how-to-install-altstore-windows) と [AltServer](https://faq.altstore.io/altstore-classic/altserver) を参照。
  Apple Accountは自分のWindows/iPhoneで入力する。チャットやGitHubにAppleのパスワードや認証コードを送らない。
  無料開発署名は7日で失効し、更新が必要。

## 移植完了後の実際の手順
1. 完成したUnityプロジェクトをUnity Hubで開く。元のStage207と比較・動作検証する。
2. `WORLD159 > Export full native iOS project` で空のフォルダにXcodeプロジェクトを書き出す。
   (Unityでexportする前に移植確認のゲートを満たす必要がある。)
3. Xcodeプロジェクト一式をZIPにする。ファイル名は `world159-xcode.zip`。
   ZIP内には `Unity-iPhone.xcodeproj/project.pbxproj` と全関連ファイルが必要。
4. WindowsからGitHubへの送信は、公開リポジトリにゲームのビルド成果物が作られることに同意してから実行。
   Windowsで `gh auth login` を行い、以下で**非公開のdraft release**にXcode ZIPを置く。
   ```powershell
   $repo = 'pokky0310/deft-lamington-082597'
   $tag = 'world159-ios-export-' + (Get-Date -Format 'yyyyMMdd-HHmmss') + '-' + ([guid]::NewGuid().ToString('N').Substring(0,8))
   $zip = (Resolve-Path .\world159-xcode.zip).Path
   $sha = (Get-FileHash $zip -Algorithm SHA256).Hash.ToLowerInvariant()
   gh release create $tag $zip -R $repo --draft --target world159-native-ios --title 'WORLD159 Xcode export (draft)' --notes 'Build input only. Do not publish.'
   if ($LASTEXITCODE -ne 0) { throw 'Upload failed. Stop here.' }
   ```
   ブランチ `world159-native-ios` の `ios-tools/build-request.json` に以下の内容を1回のコミットとして追加/更新する。
   ```json
   {"format":1,"release_tag":"上記の$tag","sha256":"上記の$sha"}
   ```
   GitHub Actionsが標準のmacOS runnerで実行される。GitHub Actionsの公開リポジトリ標準runnerは無料枠。
   大きなアップロードや追加サービスの利用前に課金条件を確認。課金を有効にしない。
5. Actionsの `WORLD159-native-ios-unsigned` artifactから `WORLD159_UNSIGNED.ipa` を取得。
   これは署名前のiPhone実機ARM64ビルド。UnityFrameworkを含むこととIPA構造を検査する。
   **対象リポジトリは公開なので、Actionsのログや成果物は第三者に閲覧され得る。**
   下書きのXcode入力は公開しないが、成果物の公開可能性に同意できない場合はこのルートを使わない。
6. AltStore Classicで自分のApple Accountを使い、IPAを自分のiPhoneに署名・インストール。
   iPhoneで開発者モードの有効化を求められたら、AltStore公式手順に従う。署名の更新は7日以内に行う。
   SafariやWebのホーム画面ショートカットではなく、インストールされたUnityアプリを起動する。

## 検証の意味
- pipeline-checkは内部の最小iPhone ARM64バイナリでSDK/IPA梱包をテスト。テスト用IPAは公開しない。
- native-gameは実際のUnity Xcode exportが用意されてから実行する。
- Unityのコンパイル、実機インストール、FPS、ロード、フルゲームの同等性は別々に実測する。
- Apple Developer ProgramやTestFlightの登録はこのルートでは行わない。
