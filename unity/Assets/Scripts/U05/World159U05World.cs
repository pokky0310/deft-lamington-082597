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
            if(!requested||index==null||Error!=null)return;
            if(pending!=null){if(!pending.isDone)return;pending=null;if(!loaded.ContainsKey(pendingScene)){Error="Source scene loaded without anchor: "+pendingScene;Debug.LogError(Error);return;}}
            if(unload!=null&&!unload.isDone)return;
            clock+=dt;if(clock<.15f)return;clock=0;
            // Hysteresis avoids constant reloads at a boundary. Core scene surfaces remain available.
            foreach(var c in index.chunks){
                if(c.always||!loaded.TryGetValue(c.scene,out var scene))continue;
                if((!exterior||c.Distance(p)>350)&&scene.isLoaded){loaded.Remove(c.scene);unload=SceneManager.UnloadSceneAsync(scene);return;}
            }
            WorldIndex.Chunk best=null;float score=float.PositiveInfinity;
            foreach(var c in index.chunks){
                if(loaded.ContainsKey(c.scene))continue;
                float distance=c.Distance(p);
                if(!c.always&&(!exterior||distance>200))continue;
                // Road and ground are essential. Remaining chunks load one at a time.
                float priority=(c.always?-100000:0)+distance+c.bytes/1000000f*.1f;
                if(priority<score){best=c;score=priority;}
            }
            if(best==null)return;
            try{pendingScene=best.scene;pending=SceneManager.LoadSceneAsync(best.scene,LoadSceneMode.Additive);if(pending==null)throw new InvalidOperationException(best.scene+" absent from build settings");}
            catch(Exception e){Error=e.Message;Debug.LogException(e);}
        }
        void OnDestroy(){SceneManager.sceneLoaded-=OnLoaded;}
    }
}
