using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEngine;
using World159.U16;
namespace World159.Editor {
 public static class World159U18WindowsBuild {
  [Serializable] sealed class BuildEvidence {
   public string schema="W159_U18_WINDOWS_BUILD_1",unity,utc,status,output,error;
   public int enabledScenes,errors,warnings;
   public long bytes;
   public bool windowsDevelopment,editorCompiled,sceneAssemblyVerified,playerBuildSucceeded,renderedSmokeVerified,fullGameVerified,iosVerified;
  }
  static void Need(bool ok,string reason){if(!ok)throw new InvalidOperationException(reason);}
  static string ProjectRoot=>Path.GetFullPath(Path.Combine(Application.dataPath,".."));
  static string Arg(string name){
   string[] args=Environment.GetCommandLineArgs();
   for(int i=0;i+1<args.Length;i++)if(args[i]==name)return args[i+1];
   return null;
  }
  static void Save(BuildEvidence evidence){
   string dir=Path.Combine(ProjectRoot,"qa");Directory.CreateDirectory(dir);
   File.WriteAllText(Path.Combine(dir,"u18-windows-build.json"),JsonUtility.ToJson(evidence,true));
  }
  static string CheckOutput(string target){
   Need(!string.IsNullOrWhiteSpace(target)&&Path.IsPathRooted(target),"An absolute output exe path is required.");
   string exe=Path.GetFullPath(target);
   Need(Path.GetExtension(exe).Equals(".exe",StringComparison.OrdinalIgnoreCase),"Windows output must be an .exe.");
   string dir=Path.GetDirectoryName(exe);
   string root=ProjectRoot.TrimEnd(Path.DirectorySeparatorChar,Path.AltDirectorySeparatorChar);
   // Build into a dedicated new directory, never into Assets or over an existing build.
   Need(!dir.Equals(root,StringComparison.OrdinalIgnoreCase)&&!dir.StartsWith(root+Path.DirectorySeparatorChar,StringComparison.OrdinalIgnoreCase),"Build output must be outside the Unity project.");
   Need(!Directory.Exists(dir)||!Directory.EnumerateFileSystemEntries(dir).Any(),"Build output directory is not empty. Select a new directory.");
   Directory.CreateDirectory(dir);return exe;
  }
  public static void BatchBuild(){
   var result=new BuildEvidence{unity=Application.unityVersion,utc=DateTime.UtcNow.ToString("o"),status="STARTED",editorCompiled=true,windowsDevelopment=true};
   try{
    Need(Application.unityVersion=="6000.0.60f1","Install the pinned Unity Editor version 6000.0.60f1.");
    var target=BuildTarget.StandaloneWindows64;
    Need(BuildPipeline.IsBuildTargetSupported(BuildTargetGroup.Standalone,target),"Install Windows Build Support in Unity Hub.");
    result.output=CheckOutput(Arg("-world159Output"));
    Save(result);
    Need(World159U17Assembly.AssembleCore(),"Scene assembly cancelled.");
    result.sceneAssemblyVerified=true;
    var paths=EditorBuildSettings.scenes.Where(s=>s.enabled).Select(s=>s.path).ToArray();
    Need(paths.Length==51&&paths[0]==World159Boot.BootPath&&paths[1]==World159Boot.GamePath&&paths.Distinct().Count()==paths.Length&&paths.All(File.Exists),"Final build scene list not verified.");
    result.enabledScenes=paths.Length;
    // Development Windows build uses Mono; iOS backend and release settings are not changed.
    PlayerSettings.SetScriptingBackend(NamedBuildTarget.Standalone,ScriptingImplementation.Mono2x);
    PlayerSettings.productName="TRANSFORMING WORLD159 U18 QA";
    PlayerSettings.companyName="TRANSFORMING WORLD";
    AssetDatabase.SaveAssets();
    var build=BuildPipeline.BuildPlayer(new BuildPlayerOptions{scenes=paths,locationPathName=result.output,target=target,options=BuildOptions.Development});
    result.bytes=(long)build.summary.totalSize;result.errors=build.summary.totalErrors;result.warnings=build.summary.totalWarnings;
    string data=Path.Combine(Path.GetDirectoryName(result.output),Path.GetFileNameWithoutExtension(result.output)+"_Data");
    Need(build.summary.result==BuildResult.Succeeded&&File.Exists(result.output)&&Directory.Exists(data)&&File.Exists(Path.Combine(Path.GetDirectoryName(result.output),"UnityPlayer.dll")),"Unity Windows build failed: "+build.summary.result);
    result.playerBuildSucceeded=true;result.status="WINDOWS_PLAYER_BUILT";Save(result);
    Debug.Log("WORLD159_U18_WINDOWS_PLAYER_BUILT "+JsonUtility.ToJson(result));EditorApplication.Exit(0);
   }catch(Exception e){result.status="FAILED";result.error=e.ToString();try{Save(result);}catch(Exception save){Debug.LogException(save);}Debug.LogException(e);EditorApplication.Exit(1);}
  }
 }
}
