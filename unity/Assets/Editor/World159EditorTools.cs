using System;
using System.IO;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;
namespace World159.Editor {
    public static class World159EditorTools {
        const string MainScene="Assets/Scenes/Main.unity";
        [MenuItem("WORLD159/Open Native Pilot")]
        public static void OpenPilot(){Configure();EditorSceneManager.OpenScene(MainScene);}
        [MenuItem("WORLD159/Configure Mobile Pilot")]
        public static void Configure(){
            PlayerSettings.companyName="TRANSFORMING WORLD";PlayerSettings.productName="WORLD159 Unity U02";PlayerSettings.bundleVersion="0.2.0";PlayerSettings.defaultInterfaceOrientation=UIOrientation.LandscapeLeft;PlayerSettings.colorSpace=ColorSpace.Linear;
            PlayerSettings.SetApplicationIdentifier(NamedBuildTarget.iOS,"org.transformingworld.world159");PlayerSettings.SetApplicationIdentifier(NamedBuildTarget.Android,"org.transformingworld.world159");PlayerSettings.SetScriptingBackend(NamedBuildTarget.iOS,ScriptingImplementation.IL2CPP);PlayerSettings.SetScriptingBackend(NamedBuildTarget.Android,ScriptingImplementation.IL2CPP);
            EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(MainScene,true)};
            // This pilot uses direct legacy touch/key polling. No external input dependency is required.
            var settings=AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/ProjectSettings.asset");if(settings.Length>0){var serialized=new SerializedObject(settings[0]);var input=serialized.FindProperty("activeInputHandler");if(input!=null&&input.intValue!=0){input.intValue=0;serialized.ApplyModifiedProperties();Debug.LogWarning("Active input handler set to legacy. Restart Unity if requested.");}}
            AssetDatabase.SaveAssets();
        }
        [MenuItem("WORLD159/Validate Imported Assets")]
        public static void ValidateImportedAssets(){
            var house=AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Resources/World159/house.w159house");if(house==null)throw new InvalidDataException("House not imported");var meshes=house.GetComponentsInChildren<MeshFilter>(true);long triangles=0;foreach(var m in meshes)triangles+=(long)m.sharedMesh.GetIndexCount(0)/3;if(meshes.Length!=260||triangles!=1410409)throw new InvalidDataException($"House mismatch: {meshes.Length}, {triangles}");
            var lod=house.GetComponent<World159HouseLod>();if(lod==null||lod.SectorCount!=260||lod.VariantCount!=40)throw new InvalidDataException("LOD data missing");
            int far=0;long farTriangles=0;foreach(var m in AssetDatabase.LoadAllAssetsAtPath("Assets/Resources/World159/house.w159house"))if(m is Mesh mesh&&mesh.name.EndsWith("_far",StringComparison.Ordinal)){far++;farTriangles+=(long)mesh.GetIndexCount(0)/3;}
            if(far!=40)throw new InvalidDataException("Far mesh count mismatch: "+far);
            Debug.Log($"U02_FAR_MESHES: {far} alternatives, {farTriangles} alternative triangles");
            var colliders=house.GetComponentsInChildren<Collider>(true);if(colliders.Length!=124)throw new InvalidDataException("Collision proxy count mismatch: "+colliders.Length);
            foreach(string g in new[]{"male","female"}){var data=Resources.Load<TextAsset>("World159/avatar_"+g);var tex=Resources.Load<Texture2D>("World159/avatar_"+g+"_tex");if(data==null||tex==null)throw new InvalidDataException("Avatar resources missing: "+g);using(var stream=new MemoryStream(data.bytes,false)){var a=World159Data.ReadAvatar(stream);if(a.Clips.Count!=7||a.Indices.Length/3!=(g=="male"?14238:27207))throw new InvalidDataException("Avatar topology/clip mismatch");var p=new float[a.Vertices*3];a.Clips["walk"].Sample(.3f,true,p);foreach(float x in p)if(float.IsNaN(x)||float.IsInfinity(x))throw new InvalidDataException("Motion sample invalid");Debug.Log($"UNITY_ASSET_AVATAR {g}: {a.Map.Length} vertices, {a.Indices.Length/3} triangles, {a.Clips.Count} clips, texture {tex.width}x{tex.height}");}}
            if(AssetDatabase.LoadAssetAtPath<Shader>("Assets/Shaders/World159MobileUnlit.shader")==null)throw new InvalidDataException("Shader missing");if(AssetDatabase.LoadAssetAtPath<SceneAsset>(MainScene)==null)throw new InvalidDataException("Scene missing");
            Debug.Log($"UNITY_IMPORTED_ASSETS_OK: {meshes.Length} meshes, {triangles} triangles, {colliders.Length} colliders");
        }
        // A licensed Unity Editor is necessary for this command. A failure is never reported as a passed Unity run.
        public static void BatchValidate(){try{ValidateImportedAssets();Debug.Log("U02_EDITOR_VALIDATION_PASS");EditorApplication.Exit(0);}catch(Exception e){Debug.LogException(e);EditorApplication.Exit(2);}}
        [MenuItem("WORLD159/Build iOS Xcode Project")]
        public static void BuildIOS(){if(!BuildPipeline.IsBuildTargetSupported(BuildTargetGroup.iOS,BuildTarget.iOS)){EditorUtility.DisplayDialog("iOS module missing","Install iOS Build Support in Unity Hub. Xcode signing is performed separately.","OK");return;}string path=EditorUtility.SaveFolderPanel("Export Xcode project",Directory.GetParent(Application.dataPath).FullName,"Build-iOS");if(string.IsNullOrEmpty(path))return;Configure();ValidateImportedAssets();Build(path,BuildTarget.iOS);}
        [MenuItem("WORLD159/Build Android Debug APK")]
        public static void BuildAndroid(){if(!BuildPipeline.IsBuildTargetSupported(BuildTargetGroup.Android,BuildTarget.Android)){EditorUtility.DisplayDialog("Android module missing","Install Android Build Support + SDK/NDK/OpenJDK in Unity Hub.","OK");return;}string path=EditorUtility.SaveFilePanel("Export debug APK",Directory.GetParent(Application.dataPath).FullName,"WORLD159_U02.apk","apk");if(string.IsNullOrEmpty(path))return;Configure();ValidateImportedAssets();EditorUserBuildSettings.buildAppBundle=false;Build(path,BuildTarget.Android);}
        static void Build(string path,BuildTarget target){var report=BuildPipeline.BuildPlayer(new BuildPlayerOptions{scenes=new[]{MainScene},locationPathName=path,target=target,options=BuildOptions.Development});if(report.summary.result!=BuildResult.Succeeded)throw new InvalidOperationException("Build failed: "+report.summary.result);Debug.Log("Build completed: "+path);}
    }
}
