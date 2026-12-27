// Separate export command. No browser engine, account secrets, Apple signing or paid CI.
using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEngine;
namespace World159.Editor {
    public static class World159NativeIOSExport {
        // The incomplete U02 house pilot is deliberately barred from export as the full game.
        [Serializable] class Gate { public bool fullGameVerified; public string baseline; }
        [MenuItem("WORLD159/Export full native iOS project")]
        public static void ExportInteractive() {
            try {
                var dir = EditorUtility.SaveFolderPanel("Export Xcode project", Path.GetDirectoryName(Application.dataPath), "Build-iOS");
                if (!string.IsNullOrEmpty(dir)) Export(dir);
            } catch (Exception ex) { Debug.LogException(ex); EditorUtility.DisplayDialog("Export blocked",ex.Message,"OK"); }
        }
        public static void BatchExport() {
            try {
                string target = Environment.GetEnvironmentVariable("WORLD159_IOS_EXPORT_PATH");
                if (string.IsNullOrWhiteSpace(target)) throw new InvalidOperationException("WORLD159_IOS_EXPORT_PATH missing");
                Export(target); EditorApplication.Exit(0);
            } catch(Exception ex) { Debug.LogException(ex); EditorApplication.Exit(1); }
        }
        static void Export(string target) {
            string root = Path.GetDirectoryName(Application.dataPath);
            string gatePath = Path.Combine(root, "qa", "native-fidelity-gate.json");
            if (!File.Exists(gatePath)) throw new InvalidOperationException("Full-game verification missing. Do not export U02 as finished.");
            Gate gate = JsonUtility.FromJson<Gate>(File.ReadAllText(gatePath));
            if (gate == null || !gate.fullGameVerified || gate.baseline != "WORLD159 Stage207")
                throw new InvalidOperationException("Original WORLD159 fidelity not verified; full-game export blocked.");
            if (!BuildPipeline.IsBuildTargetSupported(BuildTargetGroup.iOS, BuildTarget.iOS))
                throw new InvalidOperationException("Install iOS Build Support through Unity Hub.");
            target = Path.GetFullPath(target);
            if (Directory.Exists(target) && Directory.EnumerateFileSystemEntries(target).Any())
                throw new InvalidOperationException("Select an empty export directory to avoid mixing builds.");
            if (target.StartsWith(Application.dataPath + Path.DirectorySeparatorChar, StringComparison.OrdinalIgnoreCase))
                throw new InvalidOperationException("Export outside Assets.");
            var scenes = EditorBuildSettings.scenes.Where(s => s.enabled && File.Exists(s.path)).Select(s => s.path).ToArray();
            if (scenes.Length == 0) throw new InvalidOperationException("No validated game scenes configured.");
            PlayerSettings.productName="TRANSFORMING WORLD";
            PlayerSettings.SetApplicationIdentifier(NamedBuildTarget.iOS,"org.transformingworld.world159");
            PlayerSettings.SetScriptingBackend(NamedBuildTarget.iOS,ScriptingImplementation.IL2CPP);
            PlayerSettings.defaultInterfaceOrientation=UIOrientation.LandscapeLeft;
            PlayerSettings.iOS.appleEnableAutomaticSigning=false;
            if (EditorUserBuildSettings.activeBuildTarget != BuildTarget.iOS)
                throw new InvalidOperationException("Switch to iOS in Build Profiles first, or launch Unity with -buildTarget iOS.");
            AssetDatabase.SaveAssets();
            var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions {
                scenes=scenes, locationPathName=target, target=BuildTarget.iOS, options=BuildOptions.None
            });
            if (report.summary.result != BuildResult.Succeeded || !File.Exists(Path.Combine(target,"Unity-iPhone.xcodeproj","project.pbxproj")))
                throw new InvalidOperationException("Unity iOS export failed: " + report.summary.result);
            Debug.Log("WORLD159_XCODE_EXPORT_PASS: " + target);
        }
    }
}
