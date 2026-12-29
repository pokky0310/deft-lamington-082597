# TRANSFORMING WORLD159 U18 — Windows開発版の作成

**このZIPはゲームの元データ＋ビルド自動化一式です。Windowsの完成済みEXEでも、iPhone用アプリでもありません。**

1. Windows 10/11 64ビットのPCに Unity Hub をインストールし、自分のUnityアカウントでサインイン・ライセンス認証します。
2. Hubから **Unity 6000.0.60f1** をインストールします。Windows向けビルドサポートが必要です。初回はネット接続と十分な空き容量（目安30GB以上）が必要です。
3. 最新のU18 ZIPを新しいフォルダーに展開します。Assets、Packages、ProjectSettings、qa、BUILD_AND_PLAY_WINDOWS.cmd が同じ場所にあることを確認します。
   - Windowsのダウンロード保護でスクリプトが許可されない場合は、ダウンロード元を確認し、ZIPのプロパティで「許可する」がある場合は選択して再展開します。PC全体の実行ポリシーを変更する必要はありません。
4. **BUILD_AND_PLAY_WINDOWS.cmd** をダブルクリックします。Unityを自動検出し、元素材からシーンを作成する処理とWindows用実行ファイルのビルドを実行します。初回のインポートとビルドには時間がかかります。Unity Hubで同じプロジェクトを開いたままにしないでください。
5. 成功した場合だけゲームが起動します。生成した Player フォルダー全体を保存しておけば、次回は WORLD159-U18.exe から起動できます。F9で30秒の実プレイFPSを測定できます。

## 確認用オプション

- エディターの場所が標準と異なる場合：PowerShellをこのフォルダーで開き、「.\BUILD_AND_PLAY_WINDOWS.ps1 -UnityEditor 'D:\Unity\6000.0.60f1\Editor\Unity.exe'」
- ビルド後、実際に描画したゲーム画面と起動時間の記録も取得する場合：「.\BUILD_AND_PLAY_WINDOWS.ps1 -SmokeTest」
- 環境の事前確認のみ：「.\BUILD_AND_PLAY_WINDOWS.ps1 -CheckOnly」
- ビルドのみ：「.\BUILD_AND_PLAY_WINDOWS.ps1 -SkipPlay」

ビルド失敗時は画面に出る QA フォルダーの unity-build.log と u18-windows-build.json を共有してください。
描画スモークテストの証拠は QA/RenderedSmoke に保存されます。これは実際のWindowsプレイヤーの起動・描画の確認であり、操作・全機能・iPhone性能を保証するものではありません。

元の公開WebGLゲームは変更しません。Windows開発ビルドにはMonoを使用します。Unity Editor上の実コンパイル、Windows実機の初回ビルド、プレイ操作、iOSビルドと実機FPSについては合格結果が出るまで未確認です。
