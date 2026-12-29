using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.SceneManagement;
namespace World159.U05 {
    [Serializable] public sealed class WorldIndex {
        [Serializable] public sealed class Chunk {
            public string filename,scene;public Vector3 minimum,maximum;public string[] roadUuids,terrainUuids,obstacleUuids;public int meshes,bytes;public bool always;
            public float Distance(Vector3 p){float x=Mathf.Max(0,Mathf.Max(minimum.x-p.x,p.x-maximum.x)),z=Mathf.Max(0,Mathf.Max(minimum.z-p.z,p.z-maximum.z));return Mathf.Sqrt(x*x+z*z);}
        }
        public string schema,baseline;public int sourceRoadNodes,roadTriangles;public Chunk[] chunks;
        public static WorldIndex Load(){
            var f=Resources.Load<TextAsset>("World159/U05/world-index");
            if(!f)throw new InvalidOperationException("U05 source world index missing");
            var d=JsonUtility.FromJson<WorldIndex>(f.text);
            if(d==null||d.schema!="W159_U05_WORLD_1"||d.sourceRoadNodes!=155||d.chunks==null)throw new InvalidOperationException("Invalid U05 source world index");
            return d;
        }
    }
    // Additive scene I/O only on departure and as the player approaches an original captured area.
    // Assets are never replaced by fabricated geometry. Scene-sized bounds can overfetch.
    public sealed class World159U05World : MonoBehaviour {
        public const int RoadLayer=26,ObstacleLayer=27;
        public const int RoadMask=1<<RoadLayer,ObstacleMask=1<<ObstacleLayer;
        WorldIndex index;readonly Dictionary<string,Scene> loaded=new Dictionary<string,Scene>();
        AsyncOperation pending,unload;string pendingScene;bool requested,active;float clock;
        public string Error{get;private set;}
        public string CaptureError{get;private set;}
        bool captureActive,pendingCapture;Vector3 captureCenter,capturePlayer;float captureRadius;
        public bool CaptureActive=>captureActive;
        public int CaptureNeeded{get{if(index==null)return 0;int n=0;foreach(var c in index.chunks)if(c.always||c.Distance(captureCenter)<=captureRadius)n++;return n;}}
        public int CaptureLoaded{get{if(index==null)return 0;int n=0;foreach(var c in index.chunks)if((c.always||c.Distance(captureCenter)<=captureRadius)&&loaded.ContainsKey(c.scene))n++;return n;}}
        public bool CaptureReady=>captureActive&&CaptureError==null&&Error==null&&pending==null&&(unload==null||unload.isDone)&&CaptureNeeded>0&&CaptureLoaded==CaptureNeeded;
        public void BeginCaptureView(Vector3 eye,Vector3 target,Vector3 playerPosition){
            RequestCore();captureActive=true;captureCenter=target;capturePlayer=playerPosition;captureRadius=Mathf.Clamp(200+Vector3.Distance(eye,target)*.35f,200,650);CaptureError=null;clock=.15f;
        }
        public void CaptureTick(float dt){if(captureActive)Tick(captureCenter,dt,true);}
        public void EndCaptureView(){captureActive=false;clock=.15f;CaptureError=null;}
        void LoadError(string error,bool fromCapture){if(fromCapture)CaptureError=error;else Error=error;Debug.LogError(error);}
        public bool FactoryCaptureHeight(Vector3 target,float width,float depth,out float maxY){
            maxY=float.NegativeInfinity;if(!loaded.TryGetValue("U05_OriginalIndustrialCampus",out var scene)||!scene.isLoaded)return false;
            foreach(var root in scene.GetRootGameObjects())foreach(var renderer in root.GetComponentsInChildren<Renderer>(false)){
                if(!renderer.enabled)continue;var b=renderer.bounds;
                if(b.size.y<.05f||b.max.y<=0||b.min.x<target.x-width*.5f-1||b.max.x>target.x+width*.5f+1||b.min.z<target.z-depth*.5f-1||b.max.z>target.z+depth*.5f+1)continue;
                maxY=Mathf.Max(maxY,b.max.y);
            }
            return !float.IsNegativeInfinity(maxY);
        }
        public int Loaded=>loaded.Count;
        public int CoreCount{get;private set;}
        public bool CoreReady{
            get{if(index==null||Error!=null)return false;foreach(var c in index.chunks)if(c.always&&!loaded.ContainsKey(c.scene))return false;return true;}
        }
        public void Initialize(){
            if(index!=null)return;index=WorldIndex.Load();
            foreach(var c in index.chunks)if(c.always)CoreCount++;
            SceneManager.sceneLoaded+=OnLoaded;
        }
        public void RequestCore(){Initialize();requested=true;}
        void OnLoaded(Scene scene,LoadSceneMode mode){
            if(index==null)return;
            foreach(var c in index.chunks)if(c.scene==scene.name){
                loaded[scene.name]=scene;foreach(var g in scene.GetRootGameObjects())g.SetActive(active);break;
            }
        }
        public void Visible(bool value){if(active==value)return;active=value;foreach(var scene in loaded.Values)if(scene.isLoaded)foreach(var g in scene.GetRootGameObjects())g.SetActive(active);}
        public void Tick(Vector3 p,float dt,bool exterior){
            if(!requested||index==null||Error!=null||captureActive&&CaptureError!=null)return;
            if(pending!=null){if(!pending.isDone)return;pending=null;if(!loaded.ContainsKey(pendingScene)){LoadError("Source scene loaded without anchor: "+pendingScene,pendingCapture);return;}}
            if(unload!=null&&!unload.isDone)return;
            clock+=dt;if(clock<.15f)return;clock=0;
            // Hysteresis avoids constant reloads at a boundary. Core scene surfaces remain available.
            foreach(var c in index.chunks){
                if(c.always||captureActive&&c.Distance(capturePlayer)<=200||!loaded.TryGetValue(c.scene,out var scene))continue;
                if((!exterior||c.Distance(p)>(captureActive?captureRadius+100:350))&&scene.isLoaded){loaded.Remove(c.scene);unload=SceneManager.UnloadSceneAsync(scene);return;}
            }
            WorldIndex.Chunk best=null;float score=float.PositiveInfinity;
            foreach(var c in index.chunks){
                if(loaded.ContainsKey(c.scene))continue;
                float distance=c.Distance(p);
                if(!c.always&&(!exterior||distance>(captureActive?captureRadius:200)))continue;
                // Road and ground are essential. Remaining chunks load one at a time.
                float priority=(c.always?-100000:0)+distance+c.bytes/1000000f*.1f;
                if(priority<score){best=c;score=priority;}
            }
            if(best==null)return;
            try{pendingScene=best.scene;pendingCapture=captureActive;pending=SceneManager.LoadSceneAsync(best.scene,LoadSceneMode.Additive);if(pending==null)throw new InvalidOperationException(best.scene+" absent from build settings");}
            catch(Exception e){LoadError(e.Message,captureActive);Debug.LogException(e);}
        }
        void OnDestroy(){SceneManager.sceneLoaded-=OnLoaded;}
    }
}
