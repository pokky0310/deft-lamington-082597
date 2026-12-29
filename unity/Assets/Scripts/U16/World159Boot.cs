using System;
using UnityEngine;
using UnityEngine.SceneManagement;
using World159.U15;
using World159.Performance;
namespace World159.U16 {
    // Separate empty startup scene, original photos only, no artificial delay before gameplay.
    [DefaultExecutionOrder(10000)]
    [DisallowMultipleComponent]
    public sealed class World159Boot : MonoBehaviour {
        public const string GamePath="Assets/Scenes/U13/NativeEnvironment.unity";
        public const string BootPath="Assets/Scenes/U16/Startup.unity";
        public Camera startupCamera;
        World159HistoryGallery photos;AsyncOperation loading;GUIStyle title,caption,body;
        double startedAt;int imageIndex;string failure;bool gameSceneLoaded;
        void Awake(){DontDestroyOnLoad(gameObject);Application.targetFrameRate=60;QualitySettings.vSyncCount=0;Screen.orientation=ScreenOrientation.LandscapeLeft;}
        void Start(){
            startedAt=Time.realtimeSinceStartupAsDouble;
            try{
                photos=new World159HistoryGallery(true);
                if(photos.Ready&&photos.Count==BootRules.PhotoCount)photos.Begin();
            }catch(Exception e){Debug.LogWarning("WORLD159 boot photos: "+e.Message);}
            try{
                int index=SceneUtility.GetBuildIndexByScenePath(GamePath);
                if(index<0)throw new InvalidOperationException("Native game scene is not in Build Profiles");
                loading=SceneManager.LoadSceneAsync(index,LoadSceneMode.Single);
                if(loading==null)throw new InvalidOperationException("Native game scene could not be loaded");
            }catch(Exception e){failure=e.Message;Debug.LogError("WORLD159 U16 startup: "+e.Message);}
        }
        void Update(){
            if(World159PerformanceProbe.IsPlayable){Close();return;}
            if(loading!=null&&loading.isDone&&!gameSceneLoaded){
                gameSceneLoaded=true;if(startupCamera)startupCamera.enabled=false;
            }
            if(photos==null||!photos.Ready||!string.IsNullOrEmpty(failure))return;
            // Lazy current/next decode; no 8-photo burst or wait-for-photo gate.
            photos.Tick();int wanted=BootRules.PhotoIndex(Time.realtimeSinceStartupAsDouble-startedAt);
            if(wanted!=imageIndex){int steps=(wanted-imageIndex+BootRules.PhotoCount)%BootRules.PhotoCount;
                for(int i=0;i<steps;i++)photos.Advance();imageIndex=wanted;}
        }
        void Close(){if(startupCamera)startupCamera.enabled=false;photos?.Dispose();photos=null;Destroy(gameObject);}
        void Styles(float k){
            if(title==null){title=new GUIStyle(GUI.skin.label){fontStyle=FontStyle.Bold};caption=new GUIStyle(GUI.skin.label);body=new GUIStyle(GUI.skin.label){wordWrap=true};}
            title.fontSize=Mathf.RoundToInt(26*k);caption.fontSize=Mathf.RoundToInt(16*k);body.fontSize=Mathf.RoundToInt(14*k);
            title.normal.textColor=caption.normal.textColor=body.normal.textColor=Color.white;
        }
        static void Fill(Rect r,Color color){var before=GUI.color;GUI.color=color;GUI.DrawTexture(r,Texture2D.whiteTexture);GUI.color=before;}
        void OnGUI(){
            if(World159PerformanceProbe.IsPlayable||Event.current.type!=EventType.Repaint)return;
            int depth=GUI.depth;GUI.depth=-10000;
            var whole=new Rect(0,0,Screen.width,Screen.height);var safe=Screen.safeArea;var r=new Rect(safe.x,Screen.height-safe.yMax,safe.width,safe.height);
            float k=Mathf.Clamp(Mathf.Min(r.width/700,r.height/390),.65f,3);
            Styles(k);Fill(whole,new Color(.025f,.055f,.074f,1));
            if(photos!=null&&photos.Texture){
                GUI.DrawTexture(new Rect(r.x,r.y,r.width,r.height-100*k),photos.Texture,ScaleMode.ScaleToFit);
                var row=photos.Display;if(row!=null)GUI.Label(new Rect(r.x+16*k,r.y+8*k,r.width-32*k,30*k),row.world+"  /  "+row.title,caption);
            }
            float bottom=r.yMax-100*k;
            Fill(new Rect(r.x,bottom,r.width,100*k),new Color(.025f,.055f,.074f,.98f));
            GUI.Label(new Rect(r.x+16*k,bottom,r.width-32*k,32*k),"TRANSFORMING WORLD159",title);
            string status=failure!=null?"起動できません: "+failure:gameSceneLoaded?"操作準備中":"ワールドを準備中";
            GUI.Label(new Rect(r.x+16*k,bottom+32*k,r.width-32*k,34*k),status,body);
            if(failure==null){
                var track=new Rect(r.x+16*k,bottom+75*k,r.width-32*k,6*k);int percent=BootRules.Percent(loading!=null?loading.progress:0,gameSceneLoaded,false);
                Fill(track,new Color(.15f,.23f,.27f));Fill(new Rect(track.x,track.y,track.width*percent/100f,track.height),new Color(.2f,.73f,.81f));
                GUI.Label(new Rect(r.x+16*k,bottom+80*k,r.width-32*k,19*k),percent+"%  ·  実際のシーン読み込み進捗",body);
            }
            GUI.depth=depth;
        }
        void OnDestroy(){photos?.Dispose();photos=null;}
    }
}
