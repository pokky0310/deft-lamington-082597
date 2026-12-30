using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEditor.Build.Reporting;
using UnityEngine;
using World159.U04;
using World159.U05;
using World159.U16;
namespace World159.Editor {
 public static class World159U17Assembly {
  [Serializable] sealed class Staged {public string schema;public int sourceWorldAssets,worldChunks,landVehicleCount,modeFleetCount;}
  [Serializable] sealed class Result {public string status,utc,unity,error;public int enabledScenes;public bool nativeRuntimeVerified,devicePerformanceMeasured;}
  static readonly string[] paths={"Assets/Scenes/U04/GarageResidence.unity","Assets/Scenes/U05/NativeDrive.unity","Assets/Scenes/U06/NativeTraffic.unity","Assets/Scenes/U07/NativeNexus.unity","Assets/Scenes/U08/NativeActivities.unity","Assets/Scenes/U09/NativeMarine.unity","Assets/Scenes/U10/NativeFleet.unity","Assets/Scenes/U12/NativeSettings.unity",World159Boot.GamePath,World159Boot.BootPath};
  static readonly Action[] builders={World159U04SceneBuilder.BuildGarage,World159U05SceneBuilder.Build,World159U06SceneBuilder.Build,World159U07SceneBuilder.Build,World159U08SceneBuilder.Build,World159U09SceneBuilder.Build,World159U10SceneBuilder.Build,World159U12SceneBuilder.Build,World159U13SceneBuilder.Build,World159U16SceneBuilder.Build};
  static void Require(bool ok,string msg){if(!ok)throw new InvalidOperationException(msg);}
  static void Preflight(){
   Require(File.Exists("qa/u17-staged-project.json"),"Extract verified U17 source package first (not the Git-only checkout).");
   var r=JsonUtility.FromJson<Staged>(File.ReadAllText("qa/u17-staged-project.json"));
   Require(r!=null&&r.schema=="W159_U17_STAGED_PROJECT_1"&&r.sourceWorldAssets>=60&&r.worldChunks==45&&r.landVehicleCount==27&&r.modeFleetCount==27,"Invalid U17 source staging report.");
   Require(WorldIndex.Load().chunks.Length==r.worldChunks,"World chunk index incomplete.");
   Require(AssetDatabase.IsValidFolder("Assets/Models/World159/Captured")&&AssetDatabase.IsValidFolder("Assets/Models/World159/U10/Fleet"),"Required original geometry missing.");
   PlayerSettings.colorSpace=ColorSpace.Linear;
   PlayerSettings.defaultInterfaceOrientation=UIOrientation.LandscapeLeft;
   var input=AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/ProjectSettings.asset").FirstOrDefault();
   if(input){var so=new SerializedObject(input);var p=so.FindProperty("activeInputHandler");if(p!=null)Require(p.intValue!=1,"Select Input Manager (Old) or Both in Player settings, then restart Unity.");}
   // Avatar materials are created via Shader.Find at runtime; retain the shader in player builds.
   var shader=Shader.Find("WORLD159/MobileUnlit");
   Require(shader,"MobileUnlit shader was not imported.");
   var graphics=AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/GraphicsSettings.asset").FirstOrDefault();
   Require(graphics,"Graphics settings unavailable.");
   var gs=new SerializedObject(graphics);var arr=gs.FindProperty("m_AlwaysIncludedShaders");
   Require(arr!=null&&arr.isArray,"Always Included Shaders list unavailable.");
   bool found=false;for(int i=0;i<arr.arraySize;i++)if(arr.GetArrayElementAtIndex(i).objectReferenceValue==shader)found=true;
   if(!found){int i=arr.arraySize;arr.InsertArrayElementAtIndex(i);arr.GetArrayElementAtIndex(i).objectReferenceValue=shader;gs.ApplyModifiedProperties();}
  }
  static void SaveResult(string status,string error=null){
   Directory.CreateDirectory("qa");
   File.WriteAllText("qa/u17-assembly-result.json",JsonUtility.ToJson(new Result{status=status,error=error,utc=DateTime.UtcNow.ToString("o"),unity=Application.unityVersion,enabledScenes=EditorBuildSettings.scenes.Count(s=>s.enabled)},true));
  }
  static void VerifyAssembly(){
   var world=WorldIndex.Load();
   var required=new[]{World159Boot.BootPath,World159Boot.GamePath,"Assets/Scenes/U05/ResidenceDrive.unity","Assets/Scenes/U04/GarageB2.unity","Assets/Scenes/U04/GarageB3.unity","Assets/Scenes/U04/GarageB4.unity"}.Concat(world.chunks.Select(c=>"Assets/Scenes/U05/"+c.scene+".unity")).ToArray();
   Require(required.Distinct().Count()==required.Length&&required.All(File.Exists),"Missing/duplicate final scene paths.");
   var scene=EditorSceneManager.OpenScene(World159Boot.GamePath);
   var player=scene.GetRootGameObjects().Select(x=>x.GetComponent<World159U04GaragePlayer>()).FirstOrDefault(x=>x);
   Require(player&&player.view&&player.driver&&player.parking&&player.marine&&player.activities&&player.settings&&player.settings.environment,"U13+ game scene references incomplete.");
   EditorBuildSettings.scenes=required.Select(s=>new EditorBuildSettingsScene(s,true)).ToArray();
   EditorSceneManager.OpenScene(World159Boot.BootPath);AssetDatabase.SaveAssets();
  }
  [MenuItem("WORLD159/U17/Assemble verified source project")]
  public static void Assemble(){AssembleCore();}
  public static bool AssembleCore(){
   if(!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())return false;
   try{
    Preflight();
    if(!File.Exists(World159Boot.BootPath)){
     int start=Array.FindIndex(paths,p=>!File.Exists(p));Require(start>=0,"Incomplete assembly.");
     Require(!paths.Skip(start).Any(File.Exists),"Inconsistent partial assembly. Extract a fresh copy; existing scenes are not overwritten.");
     if(start>0)EditorSceneManager.OpenScene(paths[start-1]);
     for(int i=start;i<builders.Length;i++){Debug.Log("WORLD159 U17 assemble "+paths[i]);builders[i]();Require(File.Exists(paths[i]),"Stage did not save: "+paths[i]);}
    }
    VerifyAssembly();
    // Optional garage display: preserve the existing boot scene/gameplay even when a source preview fails.
    try{World159U11ModeValidation.StagePreviews();}catch(Exception e){Debug.LogWarning("U19 garage preview staging unavailable: "+e.Message);}
    SaveResult("EDITOR_SCENES_ASSEMBLED");Debug.Log("WORLD159_U17_EDITOR_ASSEMBLED. Play to measure actual rendering.");return true;
   }catch(Exception e){SaveResult("EDITOR_ASSEMBLY_FAILED",e.ToString());throw;}
  }
  public static void BatchAssemble(){try{if(!AssembleCore())throw new InvalidOperationException("Assembly cancelled");EditorApplication.Exit(0);}catch(Exception e){Debug.LogException(e);EditorApplication.Exit(1);}}
  [MenuItem("WORLD159/U17/Build Windows development QA")]
  public static void BuildWindows(){
   Require(File.Exists(World159Boot.BootPath)&&EditorBuildSettings.scenes.FirstOrDefault()?.path==World159Boot.BootPath,"Assemble U17 first.");
   Require(BuildPipeline.IsBuildTargetSupported(BuildTargetGroup.Standalone,BuildTarget.StandaloneWindows64),"Install Windows Build Support.");
   string exe=EditorUtility.SaveFilePanel("Windows development QA: select a new or empty output folder","","WORLD159-U17-QA","exe");if(string.IsNullOrEmpty(exe))return;
   string folder=Path.GetDirectoryName(Path.GetFullPath(exe));Require(!Directory.Exists(folder)||!Directory.EnumerateFileSystemEntries(folder).Any(),"New/empty output directory required.");
   var options=new BuildPlayerOptions{scenes=EditorBuildSettings.scenes.Where(x=>x.enabled).Select(x=>x.path).ToArray(),locationPathName=exe,target=BuildTarget.StandaloneWindows64,options=BuildOptions.Development};
   var report=BuildPipeline.BuildPlayer(options);Require(report.summary.result==BuildResult.Succeeded,"Windows development build failed: "+report.summary.result);
   Debug.Log("WORLD159 U17 Windows development QA build produced; not a verified full game or iOS release.");
  }
 }
}
