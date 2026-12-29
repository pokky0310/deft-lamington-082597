using System;
using System.Collections;
using System.IO;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.SceneManagement;
using World159.U04;
using World159.Performance;
namespace World159.U18 {
 // Opt-in real-render startup smoke test. Normal play is not affected.
 public sealed class World159U18ReadySmoke:MonoBehaviour {
  [Serializable] sealed class Evidence {
   public string schema="W159_U18_RENDER_SMOKE_1",utc,platform,device,graphics,unity,error,screenshot;
   public bool firstPlayableRendered,screenshotSaved,editor,completed,actualInputTested;
   public double unityReadySeconds,firstPlayableRenderSeconds;
   public int width,height;
  }
  World159U04GaragePlayer player;
  string output;
  bool captured,finished;
  Evidence result;
  [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
  static void Install(){
   var args=Environment.GetCommandLineArgs();int i=Array.IndexOf(args,"--world159-u18-smoke");
   if(i<0)return;
   if(!Debug.isDebugBuild||i+1>=args.Length||!Path.IsPathRooted(args[i+1])){Debug.LogError("U18 smoke requires a development build and absolute output folder.");Application.Quit(2);return;}
   var go=new GameObject("WORLD159 U18 rendered smoke");DontDestroyOnLoad(go);
   var smoke=go.AddComponent<World159U18ReadySmoke>();smoke.output=args[i+1];
  }
  void Awake(){
   result=new Evidence{utc=DateTime.UtcNow.ToString("o"),editor=Application.isEditor,unity=Application.unityVersion,platform=Application.platform.ToString(),device=SystemInfo.deviceModel,graphics=SystemInfo.graphicsDeviceName};
   SceneManager.sceneLoaded+=Loaded;Camera.onPostRender+=Rendered;
   for(int i=0;i<SceneManager.sceneCount;i++)Loaded(SceneManager.GetSceneAt(i),LoadSceneMode.Additive);
  }
  void Loaded(Scene s,LoadSceneMode _){foreach(var root in s.GetRootGameObjects()){var p=root.GetComponent<World159U04GaragePlayer>();if(p){player=p;break;}}}
  void Rendered(Camera c){
   if(captured||finished||!player||c!=player.view||!player.PlayableReady||!World159PerformanceProbe.IsPlayable||SystemInfo.graphicsDeviceType==GraphicsDeviceType.Null)return;
   captured=true;result.firstPlayableRendered=true;result.firstPlayableRenderSeconds=Time.realtimeSinceStartupAsDouble;result.unityReadySeconds=World159PerformanceProbe.PlayableAt;result.width=Screen.width;result.height=Screen.height;
   StartCoroutine(Capture());
  }
  IEnumerator Capture(){
   yield return new WaitForEndOfFrame();Texture2D screenshot=null;
   try{
    Directory.CreateDirectory(output);
    screenshot=ScreenCapture.CaptureScreenshotAsTexture();
    if(!screenshot||screenshot.width<16||screenshot.height<16)throw new InvalidOperationException("Actual screenshot unavailable.");
    byte[] png=screenshot.EncodeToPNG();if(png==null||png.Length<100)throw new InvalidOperationException("Encoded screenshot unavailable.");
    result.screenshot="first-playable.png";File.WriteAllBytes(Path.Combine(output,result.screenshot),png);result.screenshotSaved=true;
    Finish(null);
   }catch(Exception e){Finish(e.Message);}
   finally{if(screenshot)Destroy(screenshot);}
  }
  void Update(){if(!finished&&Time.realtimeSinceStartupAsDouble>180)Finish("No completed rendered smoke result within 180 Unity seconds.");}
  void Finish(string error){
   if(finished)return;finished=true;result.error=error;result.completed=error==null&&result.firstPlayableRendered&&result.screenshotSaved;
   try{Directory.CreateDirectory(output);File.WriteAllText(Path.Combine(output,"render-smoke.json"),JsonUtility.ToJson(result,true));}
   catch(Exception e){result.completed=false;Debug.LogException(e);}
   Debug.Log("WORLD159_U18_RENDER_SMOKE "+JsonUtility.ToJson(result));Application.Quit(result.completed?0:3);
  }
  void OnDestroy(){Camera.onPostRender-=Rendered;SceneManager.sceneLoaded-=Loaded;}
 }
}
