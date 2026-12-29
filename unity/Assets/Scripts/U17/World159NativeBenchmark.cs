using System;
using System.Collections;
using System.IO;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.Rendering;
using Unity.Profiling;
using World159.U04;
using World159.Performance;
namespace World159.U17 {
 // Development-only measurement. Rendered camera frame intervals, not guessed frame rate.
 public sealed class World159NativeBenchmark : MonoBehaviour {
  public static World159NativeBenchmark Instance{get;private set;}
  World159U04GaragePlayer player;double firstRender=-1,requestedAt;bool auto,measuring,awaitFirst,paused;
  readonly RenderSampleSeries samples=new RenderSampleSeries();
  readonly FrameTiming[] timings=new FrameTiming[1];
  ProfilerRecorder draws,triangles;double drawTotal,triTotal,cpuTotal,gpuTotal;int drawCount,triCount,cpuCount,gpuCount,movingFrames,modalFrames,zoneChanges;
  float travelled;Vector3 lastPosition;string firstZone,lastZone,reportPath;
  GUIStyle text;string message="";float messageUntil;
  public bool Busy=>awaitFirst||measuring;
  [Serializable] public sealed class Report {
   public string schema="W159_U17_NATIVE_RENDER_BENCHMARK_1",utc,device,platform,unity,graphics,firstZone,lastZone,reason,screenshot,screenshotError;
   public bool editor,completed,frameTimingAvailable,drawCountersAvailable,gpuTimingAvailable;
   public double runtimeReadySeconds,firstRenderedPlayableSeconds,elapsedSeconds,averageFps,meanFrameMs,p95FrameMs,p99FrameMs,worstFrameMs,averageDrawCalls,averageTriangles,averageCpuMs,averageGpuMs;
   public int renderedFrameIntervals,movingFrames,modalFrames,zoneChanges,drawSamples,triangleSamples,cpuSamples,gpuSamples,width,height,targetFrameRate;
   public float travelledMeters,renderWidthScale,renderHeightScale;
  }
  [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
  static void ResetStatic(){Instance=null;}
  [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
  static void Install(){
   if(!(Debug.isDebugBuild||Application.isEditor)||Instance)return;
   var go=new GameObject("WORLD159 U17 actual render benchmark");DontDestroyOnLoad(go);go.AddComponent<World159NativeBenchmark>();
  }
  void Awake(){
   Instance=this;auto=Array.IndexOf(Environment.GetCommandLineArgs(),"--world159-native-benchmark")>=0;
   SceneManager.sceneLoaded+=Loaded;Camera.onPostRender+=Rendered;
   for(int i=0;i<SceneManager.sceneCount;i++)Loaded(SceneManager.GetSceneAt(i),LoadSceneMode.Additive);
  }
  void Loaded(Scene scene,LoadSceneMode mode){
   foreach(var root in scene.GetRootGameObjects()){var p=root.GetComponent<World159U04GaragePlayer>();if(p){player=p;break;}}
  }
  Vector3 Position()=>player.driver&&player.driver.Mounted?player.carRoot.transform.position:player.Feet;
  string Zone()=>player.driver&&player.driver.Outdoor?(player.driver.Mounted?"outdoor-driving":"outdoor-walking"):player.State.AtHouse?"residence":player.State.InPassenger?"passenger-lift":"garage";
  public bool Begin(){
   if(!player||!player.PlayableReady||firstRender<0||Busy)return false;
   requestedAt=Time.realtimeSinceStartupAsDouble;awaitFirst=true;message="30秒間、通常どおり操作してください";messageUntil=Time.unscaledTime+4;return true;
  }
  void StartCounters(){
   try{draws=ProfilerRecorder.StartNew(ProfilerCategory.Render,"Draw Calls Count",1);}catch{}
   try{triangles=ProfilerRecorder.StartNew(ProfilerCategory.Render,"Triangles Count",1);}catch{}
  }
  void StopCounters(){if(draws.Valid)draws.Dispose();if(triangles.Valid)triangles.Dispose();}
  static void ReadCounter(ProfilerRecorder r,ref double total,ref int count){if(r.Valid&&r.Count>0&&r.LastValue>=0){total+=r.LastValue;count++;}}
  void Rendered(Camera cam){
   if(!player||cam!=player.view||!player.PlayableReady||!World159PerformanceProbe.IsPlayable||SystemInfo.graphicsDeviceType==GraphicsDeviceType.Null)return;
   double now=Time.realtimeSinceStartupAsDouble;int frame=Time.frameCount;
   if(firstRender<0){firstRender=now;Debug.Log("WORLD159_U17_FIRST_RENDERED_PLAYABLE "+firstRender.ToString("F3"));}
   if(auto&&!Busy){auto=false;Begin();}
   if(awaitFirst){awaitFirst=false;measuring=true;samples.Start(now,frame);lastPosition=Position();firstZone=lastZone=Zone();travelled=0;movingFrames=modalFrames=zoneChanges=drawCount=triCount=cpuCount=gpuCount=0;drawTotal=triTotal=cpuTotal=gpuTotal=0;StartCounters();return;}
   if(!measuring||!samples.Add(now,frame))return;
   var p=Position();float d=Vector3.Distance(p,lastPosition);travelled+=d;if(d>.005f)movingFrames++;lastPosition=p;
   string z=Zone();if(z!=lastZone){zoneChanges++;lastZone=z;}
   if(player.settings&&player.settings.Open||player.parking&&player.parking.MenuOpen||player.activities&&player.activities.MenuOpen)modalFrames++;
   ReadCounter(draws,ref drawTotal,ref drawCount);ReadCounter(triangles,ref triTotal,ref triCount);
   try{if(FrameTimingManager.GetLatestTimings(1,timings)>0){double c=timings[0].cpuFrameTime,g=timings[0].gpuFrameTime;if(c>0&&!double.IsInfinity(c)){cpuTotal+=c;cpuCount++;}if(g>0&&!double.IsInfinity(g)){gpuTotal+=g;gpuCount++;}}}catch{}
   if(samples.Elapsed>=30||samples.Full)Finish(samples.Elapsed>=30?"30-second rendered sample":"sample capacity",samples.Elapsed>=30);
  }
  void Update(){
   if(paused)return;
   if(Input.GetKeyDown(KeyCode.F9))Begin();
   if(awaitFirst&&Time.realtimeSinceStartupAsDouble-requestedAt>8){awaitFirst=false;message="描画フレームを取得できません";messageUntil=Time.unscaledTime+5;}
   if(measuring){if(Time.realtimeSinceStartupAsDouble-requestedAt>45)Finish("render interrupted",false);else try{FrameTimingManager.CaptureFrameTimings();}catch{}}
  }
  void Finish(string reason,bool completed){
   if(!measuring)return;measuring=false;StopCounters();
   var report=new Report{utc=DateTime.UtcNow.ToString("o"),device=SystemInfo.deviceModel,platform=Application.platform.ToString(),unity=Application.unityVersion,graphics=SystemInfo.graphicsDeviceName,editor=Application.isEditor,completed=completed,reason=reason,
    runtimeReadySeconds=World159PerformanceProbe.PlayableAt,firstRenderedPlayableSeconds=firstRender,elapsedSeconds=samples.Elapsed,averageFps=samples.AverageFps,meanFrameMs=samples.MeanMs,p95FrameMs=samples.Percentile(.95),p99FrameMs=samples.Percentile(.99),worstFrameMs=samples.Percentile(1),
    renderedFrameIntervals=samples.Count,movingFrames=movingFrames,modalFrames=modalFrames,zoneChanges=zoneChanges,travelledMeters=travelled,firstZone=firstZone,lastZone=lastZone,drawCountersAvailable=drawCount>0||triCount>0,frameTimingAvailable=cpuCount>0,gpuTimingAvailable=gpuCount>0,
    drawSamples=drawCount,triangleSamples=triCount,cpuSamples=cpuCount,gpuSamples=gpuCount,averageDrawCalls=drawCount>0?drawTotal/drawCount:-1,averageTriangles=triCount>0?triTotal/triCount:-1,averageCpuMs=cpuCount>0?cpuTotal/cpuCount:-1,averageGpuMs=gpuCount>0?gpuTotal/gpuCount:-1,width=Screen.width,height=Screen.height,targetFrameRate=Application.targetFrameRate,renderWidthScale=ScalableBufferManager.widthScaleFactor,renderHeightScale=ScalableBufferManager.heightScaleFactor};
   try{
    string dir=Path.Combine(Application.persistentDataPath,"WORLD159-QA");Directory.CreateDirectory(dir);
    reportPath=Path.Combine(dir,DateTime.UtcNow.ToString("yyyyMMdd_HHmmss_fff")+"_render.json");File.WriteAllText(reportPath,JsonUtility.ToJson(report,true));
    message="平均 "+report.averageFps.ToString("F1")+" FPS / P95 "+report.p95FrameMs.ToString("F1")+" ms";messageUntil=Time.unscaledTime+12;
    Debug.Log("WORLD159_U17_NATIVE_BENCHMARK "+JsonUtility.ToJson(report));if(completed)StartCoroutine(Screenshot(report,reportPath));
   }catch(Exception e){Debug.LogWarning("QA report: "+e.Message);message="計測結果の保存に失敗";messageUntil=Time.unscaledTime+8;}
  }
  IEnumerator Screenshot(Report report,string path){
   yield return new WaitForEndOfFrame();Texture2D image=null;
   try{image=ScreenCapture.CaptureScreenshotAsTexture();if(!image)throw new InvalidOperationException("No rendered screenshot");string png=Path.ChangeExtension(path,".png");File.WriteAllBytes(png,image.EncodeToPNG());report.screenshot=Path.GetFileName(png);}
   catch(Exception e){report.screenshotError=e.Message;}
   finally{if(image)Destroy(image);}
   try{File.WriteAllText(path,JsonUtility.ToJson(report,true));}catch(Exception e){Debug.LogWarning(e.Message);}
  }
  void OnGUI(){
   if(!player||!player.PlayableReady||Event.current.type!=EventType.Repaint||!Busy&&Time.unscaledTime>=messageUntil)return;
   if(text==null)text=new GUIStyle(GUI.skin.label){fontSize=16,normal={textColor=Color.white}};
   var safe=Screen.safeArea;float width=Mathf.Min(380,safe.width-20);var r=new Rect(safe.center.x-width/2,Screen.height-safe.yMax+5,width,24);
   var previous=GUI.color;GUI.color=new Color(0,0,0,.72f);GUI.DrawTexture(r,Texture2D.whiteTexture);GUI.color=Color.white;GUI.Label(r,measuring?"実測 "+Math.Min(30,samples.Elapsed).ToString("F1")+" / 30秒":" "+message,text);GUI.color=previous;
  }
  void OnApplicationPause(bool value){paused=value;if(value){awaitFirst=false;if(measuring)Finish("app paused",false);}}
  void OnApplicationFocus(bool focused){if(!focused&&measuring)Finish("focus lost",false);}
  void OnDestroy(){Camera.onPostRender-=Rendered;SceneManager.sceneLoaded-=Loaded;if(measuring)Finish("destroyed",false);StopCounters();if(Instance==this)Instance=null;}
 }
}
