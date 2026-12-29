using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using UnityEngine;
using World159.U04;
namespace World159.U12 {
    // Stage207 source settings catalog and native adapters. Unported actions are deliberately
    // disabled instead of presenting an apparently working control. U12 is not a release build.
    [DefaultExecutionOrder(80)]
    public sealed class World159NativeSettings : MonoBehaviour {
        public World159U04GaragePlayer player;public World159.U13.World159U13Environment environment;
        public bool Ready{get;private set;}public bool Open{get;private set;}
        public bool SuppressGameHud=>Ready&&(Open||hudHidden||captureFrame);
        public bool HistoryOpen=>history!=null&&history.Open;
        World159.U15.World159HistoryGallery history;World159.U15.World159CaptureController capture;
        bool capturePanelOpen;World159.U16.World159SourceWater water;World159.U16.World159SourceRoof roof;
        public bool CaptureBusy=>capture&&capture.Busy;
        public bool ModalFreeze=>HistoryOpen||CaptureBusy;
        public bool ShouldCenterCamera=>Ready&&model.Bool("autoCam")&&Time.unscaledTime-lastLook>.65f;
        public float MoveOpacity=>Opacity("move",Driving);public float RideOpacity=>Opacity("quick",Driving);public float MapOpacity=>Opacity("map",Driving);
        const string Key="world159.native.settings.v1";
        static readonly string[] LayoutKeys={"move","jump","crouch","prone","quick","bottom","map","settingsButton","settingsPanel"};
        static readonly string[] CornerValues={"top-left","top-right","bottom-left","bottom-right"};
        static readonly string[] SizeValues={"small","medium","large"};
        SourceSettingsCatalog catalog;SettingsModel model,layoutDraft;
        readonly List<Row> rows=new List<Row>();float contentHeight,scroll,pickerScroll;
        sealed class Row {public SourceControl spec;public string heading;public float y,h;}
        SourceControl picker,rangeDrag;bool layoutOpen,hudHidden,captureFrame,pointerDown,dragged,ignoreRelease;
        int pointerId=-99,layoutIndex;string layoutMode="walk",layoutOrientation="landscape";bool layoutMove,layoutScaleDrag,layoutOpacityDrag;
        Vector2 down,last,layoutGrab;float scrollStart,lastLook,scaleRequested=.52f,scaleApplied=.52f,qualityClock,startedAt;
        string notice="";float noticeUntil;
        GUIStyle title,label,small,button;float guiScale;Texture2D pixel;
        bool Driving=>player&&player.driver&&player.driver.Mounted;
        string Orientation=>Screen.width>=Screen.height?"landscape":"portrait";
        static string Mode(bool driving)=>driving?"drive":"walk";
        static string N(float x)=>x.ToString("0.####",CultureInfo.InvariantCulture);
        Rect Safe(){Rect s=Screen.safeArea;return new Rect(s.x,Screen.height-s.yMax,s.width,s.height);}
        float K=>Scale(Safe());
        static float Scale(Rect s)=>Mathf.Clamp(Mathf.Min(s.width,s.height)/390f,.6f,4f);
        static Rect ClampRect(Rect r,Rect area){
            r.width=Mathf.Min(r.width,area.width);r.height=Mathf.Min(r.height,area.height);
            r.x=Mathf.Clamp(r.x,area.xMin,area.xMax-r.width);r.y=Mathf.Clamp(r.y,area.yMin,area.yMax-r.height);return r;
        }
        static Rect AtRightBottom(Rect s,float k,float right,float bottom,float w,float h)=>new Rect(s.xMax-(right+w)*k,s.yMax-(bottom+h)*k,w*k,h*k);
        Rect BaseRect(string key,Rect s,bool driving){
            float k=Scale(s);switch(key){
              case "jump":return AtRightBottom(s,k,12,145,54,54);
              case "crouch":return AtRightBottom(s,k,75,82,54,54);
              case "prone":return AtRightBottom(s,k,12,82,54,54);
              case "quick":return AtRightBottom(s,k,108,14,121,42);
              case "bottom":return driving?AtRightBottom(s,k,10,68,144,166):AtRightBottom(s,k,12,14,90,42);
              case "move":return new Rect(s.xMin+26*k,s.yMax-139*k,112*k,112*k);
              case "settingsButton":return new Rect(s.xMax-92*k,s.yMin+8*k,84*k,48*k);
              case "settingsPanel":
                float width=Mathf.Min(s.width-16*k,(s.width>=s.height?540:344)*k);
                return new Rect(s.center.x-width*0.5f,s.yMin+8*k,width,s.height-16*k);
              case "map":
                int corner=player&&player.driver&&player.driver.traffic?player.driver.traffic.MapCorner:Array.IndexOf(CornerValues,model.Get("mapCorner60"));
                int size=player&&player.driver&&player.driver.traffic?player.driver.traffic.MapSize:Array.IndexOf(SizeValues,model.Get("mapSize60"));
                float n=Mathf.Min(Mathf.Min(s.width,s.height)*.44f,(size==0?108:size==2?176:142)*k);
                float top=s.yMin+(corner==1?64:12)*k;
                return new Rect(corner%2==0?s.xMin+12*k:s.xMax-n-12*k,corner<2?top:s.yMax-n-12*k,n,n);
            }
            throw new ArgumentException("Unknown native layout key "+key);
        }
        Rect Place(string key,Rect baseline,Rect area,bool driving,string orientation,SettingsModel source){
            if(source==null||!source.TryLayout(key,Mode(driving),orientation,out var p))return ClampRect(baseline,area);
            float w=baseline.width*p.scale,h=baseline.height*p.scale;
            return ClampRect(new Rect(area.xMin+p.x*area.width-w*.5f,area.yMin+p.y*area.height-h*.5f,w,h),area);
        }
        Rect Actual(string key,bool driving)=>Place(key,BaseRect(key,Safe(),driving),Safe(),driving,Orientation,model);
        float Opacity(string key,bool driving)=>Ready&&model.TryLayout(key,Mode(driving),Orientation,out var p)?p.opacity:1;
        public Rect ControlRect(int index,bool driving){
            if(!driving){
                if(index==0)return Actual("jump",false);if(index==1)return Actual("crouch",false);if(index==2)return Actual("prone",false);
                if(index==3)return Actual("bottom",false);
                // The original source has no dedicated run layout entry. Preserve the native run action.
                return ClampRect(AtRightBottom(Safe(),K,138,82,54,54),Safe());
            }
            var origin=BaseRect("bottom",Safe(),true);var placed=Actual("bottom",true);float k=Scale(Safe()),sx=placed.width/origin.width,sy=placed.height/origin.height;
            float x=(index%2==0?76:0)*k,y=(2-index/2)*58*k;
            return new Rect(placed.x+x*sx,placed.y+y*sy,68*k*sx,50*k*sy);
        }
        public float ControlOpacity(int index,bool driving)=>driving?Opacity("bottom",true):index==0?Opacity("jump",false):index==1?Opacity("crouch",false):index==2?Opacity("prone",false):index==3?Opacity("bottom",false):1;
        public Rect RideRect(bool driving)=>Actual("quick",driving);
        public Rect MoveRect()=>Actual("move",Driving);
        public bool MoveTouch(Vector2 p){
            var s=Safe();if(!model.TryLayout("move",Mode(Driving),Orientation,out _))return p.x<s.xMin+s.width*.36f&&p.y>s.yMin+s.height*.40f;
            var r=MoveRect();r.xMin-=16*K;r.xMax+=16*K;r.yMin-=16*K;r.yMax+=16*K;return r.Contains(p);
        }
        public Rect MapRect(Rect fallback)=>Ready?Actual("map",Driving):fallback;
        public bool ViewSteering=>Ready&&model.Bool("viewSteering117");
        public void SteeringDrag(World159.U14.ViewSteeringState state,Vector2 delta,double currentYaw,bool touch,float width){
            if(!Ready)return;lastLook=Time.unscaledTime;
            state.Drag(delta.x,delta.y,currentYaw,model.Number("sensitivity"),model.Number("pitchSense118"),model.Number("pitchDead118"),model.Bool("cameraX83"),model.Bool("cameraY83"),touch,width);
        }
        public Vector2 AdjustLook(Vector2 delta){
            if(!Ready)return delta;lastLook=Time.unscaledTime;float gain=model.Number("sensitivity")/12f;
            return new Vector2(delta.x*gain*(model.Bool("cameraX83")?-1:1),delta.y*gain*(model.Bool("cameraY83")?-1:1));
        }
        void Start(){
            try{
                if(!player)throw new InvalidOperationException("Native player missing");
                var a=Resources.Load<TextAsset>("World159/U12/source-settings");if(!a)throw new InvalidDataException("Original source settings missing");
                catalog=JsonUtility.FromJson<SourceSettingsCatalog>(a.text);catalog.Validate();
                model=new SettingsModel(catalog,LayoutKeys);
                try{if(PlayerPrefs.HasKey(Key))model.Restore(JsonUtility.FromJson<SettingsSave>(PlayerPrefs.GetString(Key)));}catch(Exception e){Debug.LogWarning("Settings restore: "+e.Message);}
                string section="";float y=4;
                foreach(var spec in catalog.controls){
                    if(section!=spec.section){section=spec.section;rows.Add(new Row{heading=section,y=y,h=34});y+=34;}
                    rows.Add(new Row{spec=spec,y=y,h=64});y+=64;
                }
                if(Debug.isDebugBuild||Application.isEditor){rows.Add(new Row{heading="開発計測",y=y,h=34});y+=34;rows.Add(new Row{spec=new SourceControl{id="nativeBenchmark17",label="実プレイ30秒FPS計測",kind="action",adapter="nativeQA",section="開発計測"},y=y,h=64});y+=64;}
                contentHeight=y+18;startedAt=Time.unscaledTime;history=new World159.U15.World159HistoryGallery();capture=gameObject.AddComponent<World159.U15.World159CaptureController>();capture.Initialize(player);water=gameObject.AddComponent<World159.U16.World159SourceWater>();water.Initialize();roof=gameObject.AddComponent<World159.U16.World159SourceRoof>();roof.Initialize(player);Ready=true;ApplyAll();
            }catch(Exception e){Ready=false;Debug.LogException(e);enabled=false;}
        }
        void Notice(string value){notice=value;noticeUntil=Time.unscaledTime+4;}
        void Save(){PlayerPrefs.SetString(Key,JsonUtility.ToJson(model.Save()));PlayerPrefs.Save();}
        int GraphicsBudget {
            get{string q=model.Get("quality");return q=="low"?0:q=="high"?2:1;}
        }
        void ApplyGraphics(){
            string q=model.Get("quality"),sh=model.Get("shadowMode47");
            // Native built-in pipeline adaptation. Only low's .52 ratio was source-observed;
            // the standard/high ratios, native LOD and shadow distances require device validation.
            scaleRequested=q=="low"?.52f:q=="standard"?.8f:q=="high"?1f:.75f;
            if(model.Bool("lightweight55"))scaleRequested=Mathf.Min(scaleRequested,Mathf.Min(800f/Screen.width,480f/Screen.height));
            scaleRequested=Mathf.Clamp(scaleRequested,.25f,1);scaleApplied=scaleRequested;
            if(player.view)player.view.allowDynamicResolution=true;
            ScalableBufferManager.ResizeBuffers(scaleApplied,scaleApplied);
            QualitySettings.lodBias=q=="low"?.8f:q=="high"?1.4f:1f;
            QualitySettings.shadows=sh=="off"?ShadowQuality.Disable:sh=="high"?ShadowQuality.All:ShadowQuality.HardOnly;
            QualitySettings.shadowDistance=sh=="off"?0:sh=="low"?30:sh=="medium"?80:130;
            qualityClock=0;
        }
        void AdaptGraphics(){
            if(!model.Bool("autoResolution"))return;
            qualityClock+=Time.unscaledDeltaTime;if(qualityClock<3||Time.unscaledTime-startedAt<6)return;qualityClock=0;
            float fps=player.CurrentFps;if(fps<=5)return;
            float lower=Mathf.Min(scaleRequested,.52f),next=scaleApplied;
            if(fps<48)next=Mathf.Max(lower,scaleApplied-.05f);else if(fps>57)next=Mathf.Min(scaleRequested,scaleApplied+.025f);
            if(Mathf.Abs(next-scaleApplied)>.001f){scaleApplied=next;ScalableBufferManager.ResizeBuffers(next,next);}
        }
        void ApplyAll(){
            ApplyGraphics();ApplyTraffic();ApplyMap();ApplyActivities();ApplyMarine();ApplyBuildingCollision();ApplyEnvironment();ApplyWater();AudioListener.volume=model.Number("p4-volume");
        }
        void ApplyWater(){if(water&&water.Ready)water.Configure(model.Get("p4-water"),model.Get("quality")=="high");}
        void ApplyEnvironment(){if(environment&&environment.Ready)environment.Configure(model.Get("p4-weather"),model.Get("p4-time"),model.Get("p4-effects"),model.Get("p4-camera"),model.Get("quality"));}
        void ApplyTraffic(){if(player.driver&&player.driver.traffic)player.driver.traffic.SetTrafficCount(Mathf.RoundToInt(model.Number("trafficCount55")));}
        void ApplyMap(){if(player.driver&&player.driver.traffic)player.driver.traffic.SetMapLayout(Array.IndexOf(CornerValues,model.Get("mapCorner60")),Array.IndexOf(SizeValues,model.Get("mapSize60")));}
        void ApplyActivities(){if(player.activities){player.activities.SetRequestedCounts(Mathf.RoundToInt(model.Number("planes58")),Mathf.RoundToInt(model.Number("shipCount62")),GraphicsBudget);player.activities.SetPolice(model.Bool("police62"));player.activities.SelectActivity(model.Get("activitySelect62"));}}
        void ApplyMarine(){if(player.marine)player.marine.SetFishBudget(Mathf.RoundToInt(model.Number("fish58")));}
        void ApplyBuildingCollision(){if(player.driver)player.driver.SetBuildingCollision(model.Bool("buildingCollision118"));}
        void Apply(SourceControl spec){
            switch(spec.adapter){
              case "graphics":if(spec.id=="p4-auto")model.Set("quality",model.Bool("p4-auto")?"auto":"standard");else if(spec.id=="quality")model.Set("p4-auto",model.Get("quality")=="auto"?"true":"false");ApplyGraphics();ApplyActivities();ApplyEnvironment();ApplyWater();break;
              case "collision":ApplyBuildingCollision();break;
              case "traffic":ApplyTraffic();break;
              case "map":ApplyMap();break;
              case "activity":ApplyActivities();break;
              case "marine":ApplyMarine();break;
              case "audio":AudioListener.volume=model.Number("p4-volume");break;
              case "pending":if(SteeringSetting(spec.id)){if(player.driver)player.driver.ResetViewSteering();}else if(spec.id=="p4-water")ApplyWater();else if(Available(spec))ApplyEnvironment();break;
            }
        }
        void SyncLive(){
            if(player.driver&&player.driver.traffic){var t=player.driver.traffic;model.Set("trafficCount55",N(t.count));model.Set("mapCorner60",CornerValues[t.MapCorner]);model.Set("mapSize60",SizeValues[t.MapSize]);}
            if(player.activities&&player.activities.Ready){var a=player.activities;model.Set("activitySelect62",a.SelectedActivity);model.Set("police62",a.PoliceEnabled?"true":"false");model.Set("planes58",N(a.RequestedAirCount));model.Set("shipCount62",N(a.RequestedShipCount));}
            if(player.parking)model.Set("world100Vehicle",player.parking.ActiveVehicleId);
            if(player.marine)model.Set("fish58",N(player.marine.RequestedFishCount));
        }
        public bool TryOpen(Vector2 p){
            if(!Ready||Open||captureFrame||!Actual("settingsButton",Driving).Contains(p))return false;
            if(player.parking&&(player.parking.MenuOpen||player.parking.Following)||player.activities&&player.activities.MenuOpen||player.driver&&player.driver.traffic&&player.driver.traffic.MapOpen)return false;
            SyncLive();Open=true;scroll=0;picker=null;layoutOpen=false;ignoreRelease=true;return true;
        }
        void Close(){Open=false;picker=null;layoutOpen=false;layoutDraft=null;rangeDrag=null;pointerDown=false;pointerId=-99;Save();}
        void Change(SourceControl s,string v){
            if(s.adapter=="vehicle"){
                if(player.parking&&player.parking.OpenForVehicle(v)){Close();return;}
                Notice("車両の変更はB1の駐車端末付近で操作してください");return;
            }
            if(model.Set(s.id,v)){Apply(s);Save();}
        }
        static bool SteeringSetting(string id)=>id=="viewSteering117"||id=="pitchSense118"||id=="pitchDead118";
        bool Available(SourceControl s)=>s.adapter!="pending"||s.id=="p4-water"&&water&&water.Ready||s.id=="roof117"&&roof&&roof.Ready||(s.id=="captureStart59"||s.id=="compareSettings61")&&capture&&capture.Ready||s.id=="historyMenu118"&&history!=null&&history.Ready||(SteeringSetting(s.id)||s.id=="reset117")&&player&&player.driver||environment&&environment.Ready&&(s.id=="p4RaceStart"||s.id=="p4-weather"||s.id=="p4-time"||s.id=="p4-effects"||s.id=="p4-camera");
        void Action(SourceControl s){
            switch(s.id){
              case "historyMenu118":if(history!=null&&history.Begin()){pointerDown=false;pointerId=-99;ignoreRelease=false;}else Notice("元の開発写真が未取得です");break;
              case "reset117":if(player.ResetToSpawn()){if(environment)environment.CancelRace();if(roof)roof.ResetClosed();Close();}else Notice("駐車・納車が完了してから初期位置へ戻してください");break;
              case "p4RaceStart":if(environment&&environment.ToggleRace())Close();break;
              case "layoutOpen43":OpenLayout();break;
              case "activityStart62":
                if(player.activities&&player.activities.StartSelected())Close();else Notice("乗車して屋外へ出てから開始してください");break;
              case "activityStop62":if(player.activities){player.activities.StopSelected();Notice("自由探索");}break;
              case "hud117":hudHidden=!hudHidden;Close();break;
              case "nativeBenchmark17":if(World159.U17.World159NativeBenchmark.Instance&&World159.U17.World159NativeBenchmark.Instance.Begin())Close();else Notice("ゲーム描画準備後に計測できます");break;
              case "roof117":if(roof&&roof.Toggle()){Notice(roof.Status);Close();}else if(roof)Notice(roof.Status);break;
              case "captureStart59":StartCapture("all");break;
              case "compareSettings61":StartCapture("compare");break;
              case "testCapture60":case "photo117":StartCapture("test");break;
            }
        }
        void StartCapture(string mode){
            if(!capture){Notice("撮影装置の準備が必要です");return;}
            if(capture.Begin(mode)){capturePanelOpen=true;pointerDown=false;pointerId=-99;ignoreRelease=false;}
            else Notice(capture.Status);
        }
        Rect CaptureBox(){var s=Safe();float w=Mathf.Min(460*K,s.width-16*K);return new Rect(s.center.x-w*.5f,s.center.y-90*K,w,180*K);}
        Rect CaptureCancel(){var p=CaptureBox();return new Rect(p.xMax-130*K,p.yMax-50*K,120*K,40*K);}
        Rect CaptureCopy(){var p=CaptureBox();return new Rect(p.x+10*K,p.yMax-50*K,Mathf.Min(230*K,p.width-150*K),40*K);}
        void CaptureInput(){
            if(Input.GetKeyDown(KeyCode.Escape)){if(capture.Busy)capture.Cancel();else capturePanelOpen=false;return;}
            Vector2? pressed=null;
            for(int i=0;i<Input.touchCount;i++){var t=Input.GetTouch(i);if(t.phase==TouchPhase.Began){pressed=Point(t.position);break;}}
            if(Input.touchCount==0&&Input.GetMouseButtonDown(0))pressed=Point(Input.mousePosition);
            if(!pressed.HasValue)return;
            if(CaptureCancel().Contains(pressed.Value)){if(capture.Busy)capture.Cancel();else capturePanelOpen=false;}
            else if(!capture.Busy&&!string.IsNullOrEmpty(capture.LastZip)&&CaptureCopy().Contains(pressed.Value))GUIUtility.systemCopyBuffer=capture.LastZip;
        }
        void DrawCapture(){
            Fill(Safe(),new Color(0,0,0,.8f));var p=CaptureBox();float k=K;
            Fill(p,new Color(.04f,.085f,.115f,1));GUI.Label(new Rect(p.x+12*k,p.y+4*k,p.width-24*k,30*k),"自動撮影",title);
            var desc=new GUIStyle(label){wordWrap=true,alignment=TextAnchor.UpperLeft};
            GUI.Label(new Rect(p.x+12*k,p.y+36*k,p.width-24*k,55*k),capture.Status,desc);
            var track=new Rect(p.x+12*k,p.y+91*k,p.width-24*k,15*k);Fill(track,new Color(.18f,.28f,.32f,1));
            float f=capture.Planned>0?(float)capture.Completed/capture.Planned:0;Fill(new Rect(track.x,track.y,track.width*Mathf.Clamp01(f),track.height),new Color(.18f,.69f,.72f,1));
            GUI.Label(new Rect(p.x+12*k,p.y+108*k,p.width-24*k,20*k),capture.Completed+" / "+capture.Planned+"  ·  成功 "+capture.Success,small);
            if(!capture.Busy&&!string.IsNullOrEmpty(capture.LastZip))Bar(CaptureCopy(),"ZIP 保存先をコピー",true);
            Bar(CaptureCancel(),capture.Busy?"キャンセル":"閉じる");
        }
        Rect Panel()=>Actual("settingsPanel",Driving);
        Rect Content(){var p=Panel();float k=K;return new Rect(p.x+10*k,p.y+56*k,p.width-20*k,p.height-66*k);}
        Rect CloseRect(){var p=Panel();return new Rect(p.xMax-132*K,p.y+6*K,122*K,44*K);}
        float MaxScroll()=>Mathf.Max(0,contentHeight*K-Content().height);
        Rect RowRect(Row row){var c=Content();return new Rect(c.x,c.y+row.y*K-scroll,c.width,row.h*K);}
        Rect Control(Row row){var r=RowRect(row);return new Rect(r.x,r.y+21*K,r.width,40*K);}
        Rect SliderArea(Row row){var r=Control(row);return new Rect(r.x+12*K,r.y+6*K,r.width-24*K,r.height-12*K);}
        Row FindRow(Vector2 p){if(!Content().Contains(p))return null;foreach(var r in rows)if(r.spec!=null&&RowRect(r).Contains(p))return r;return null;}
        Rect PickerPanel(){var s=Safe();float k=K,w=Mathf.Min(530*k,s.width-24*k);return new Rect(s.center.x-w*.5f,s.yMin+12*k,w,s.height-24*k);}
        Rect PickerContent(){var p=PickerPanel();return new Rect(p.x+8*K,p.y+52*K,p.width-16*K,p.height-60*K);}
        float PickerMax()=>picker==null?0:Mathf.Max(0,picker.options.Length*44*K-PickerContent().height);
        void SetSlider(Row r,float x){
            var a=SliderArea(r);float v=Mathf.Lerp(r.spec.min,r.spec.max,Mathf.Clamp01((x-a.xMin)/a.width));model.Set(r.spec.id,N(v));
        }
        void Begin(Vector2 p,int id){
            if(ignoreRelease)return;pointerId=id;pointerDown=true;down=last=p;dragged=false;rangeDrag=null;
            if(layoutOpen){BeginLayout(p);return;}
            scrollStart=picker!=null?pickerScroll:scroll;
            if(picker!=null)return;
            var row=FindRow(p);
            if(row!=null&&Available(row.spec)&&row.spec.kind=="range"&&SliderArea(row).Contains(p)){rangeDrag=row.spec;SetSlider(row,p.x);}
        }
        void Move(Vector2 p){
            if(!pointerDown)return;last=p;if((p-down).sqrMagnitude>Mathf.Pow(7*K,2))dragged=true;
            if(layoutOpen){MoveLayout(p);return;}
            if(rangeDrag!=null){foreach(var row in rows)if(row.spec==rangeDrag){SetSlider(row,p.x);break;}return;}
            if(dragged){if(picker!=null)pickerScroll=Mathf.Clamp(scrollStart+down.y-p.y,0,PickerMax());else scroll=Mathf.Clamp(scrollStart+down.y-p.y,0,MaxScroll());}
        }
        void End(Vector2 p,bool canceled){
            if(ignoreRelease){ignoreRelease=false;return;}
            if(!pointerDown)return;pointerDown=false;pointerId=-99;
            if(layoutOpen){EndLayout(p,canceled);return;}
            if(rangeDrag!=null){var s=rangeDrag;rangeDrag=null;Apply(s);Save();return;}
            if(dragged||canceled)return;
            if(picker!=null){
                var pc=PickerContent();if(pc.Contains(p)){int i=Mathf.FloorToInt((p.y-pc.y+pickerScroll)/(44*K));if(i>=0&&i<picker.options.Length){var s=picker;string value=s.options[i].value;picker=null;Change(s,value);}}else picker=null;return;
            }
            if(CloseRect().Contains(p)){Close();return;}
            var row=FindRow(p);if(row==null||!Control(row).Contains(p))return;
            var spec=row.spec;if(!Available(spec)){Notice("元の機能の native 移植確認待ち");return;}
            if(spec.kind=="bool")Change(spec,model.Bool(spec.id)?"false":"true");
            else if(spec.kind=="action")Action(spec);
            else if(spec.kind=="select"){picker=spec;pickerScroll=0;}
            else if(spec.kind=="range"){SetSlider(row,p.x);Apply(spec);Save();}
        }
        static Vector2 Point(Vector2 p)=>new Vector2(p.x,Screen.height-p.y);
        void Update(){
            if(!Ready)return;AdaptGraphics();history?.Tick();
            if(HistoryOpen){UpdateHistoryInput();return;}
            if(capturePanelOpen){CaptureInput();return;}
            if(!Open){
                if(Input.GetKeyDown(KeyCode.F10)&&!captureFrame){SyncLive();Open=true;scroll=0;picker=null;layoutOpen=false;ignoreRelease=false;}
                return;
            }
            if(Input.GetKeyDown(KeyCode.Escape)){
                if(layoutOpen){layoutOpen=false;layoutDraft=null;}else if(picker!=null)picker=null;else Close();return;
            }
            if(Input.touchCount>0){
                for(int i=0;i<Input.touchCount;i++){
                    var t=Input.GetTouch(i);var p=Point(t.position);
                    if(t.phase==TouchPhase.Began&&pointerId==-99)Begin(p,t.fingerId);
                    else if(t.fingerId==pointerId&&(t.phase==TouchPhase.Moved||t.phase==TouchPhase.Stationary))Move(p);
                    else if((t.fingerId==pointerId||ignoreRelease)&&(t.phase==TouchPhase.Ended||t.phase==TouchPhase.Canceled))End(p,t.phase==TouchPhase.Canceled);
                }
            }else{
                if(ignoreRelease&&!Input.GetMouseButton(0))ignoreRelease=false;
                var p=Point(Input.mousePosition);
                if(Input.GetMouseButtonDown(0))Begin(p,-2);else if(Input.GetMouseButton(0)&&pointerId==-2)Move(p);else if(Input.GetMouseButtonUp(0))End(p,false);
                float wheel=Input.mouseScrollDelta.y;if(!layoutOpen&&Mathf.Abs(wheel)>.01f){if(picker!=null)pickerScroll=Mathf.Clamp(pickerScroll-wheel*55*K,0,PickerMax());else scroll=Mathf.Clamp(scroll-wheel*55*K,0,MaxScroll());}
            }
        }
        Vector2 historyDown;int historyPointer=-99;bool historyMoved;
        Rect HistoryCloseRect(){var s=Safe();return new Rect(s.xMax-142*K,s.yMax-48*K,132*K,40*K);}
        void HistoryPress(Vector2 p,int id){historyPointer=id;historyDown=p;historyMoved=false;}
        void HistoryRelease(Vector2 p,int id,bool canceled){
            if(historyPointer!=id)return;historyPointer=-99;
            if(canceled||historyMoved||(p-historyDown).sqrMagnitude>100*K*K)return;
            if(HistoryCloseRect().Contains(p)){history.Close();return;}
            history.Advance();
        }
        void UpdateHistoryInput(){
            if(Input.GetKeyDown(KeyCode.Escape)){history.Close();historyPointer=-99;return;}
            if(Input.GetKeyDown(KeyCode.Return)||Input.GetKeyDown(KeyCode.Space))history.Advance();
            if(Input.touchCount>0){for(int i=0;i<Input.touchCount;i++){
                var t=Input.GetTouch(i);var p=Point(t.position);
                if(t.phase==TouchPhase.Began&&historyPointer==-99)HistoryPress(p,t.fingerId);
                else if(t.fingerId==historyPointer){if(t.phase==TouchPhase.Moved&&(p-historyDown).sqrMagnitude>100*K*K)historyMoved=true;
                    if(t.phase==TouchPhase.Ended||t.phase==TouchPhase.Canceled)HistoryRelease(p,t.fingerId,t.phase==TouchPhase.Canceled);}
            }}else{var p=Point(Input.mousePosition);if(Input.GetMouseButtonDown(0))HistoryPress(p,-2);else if(Input.GetMouseButton(0)&&(p-historyDown).sqrMagnitude>100*K*K)historyMoved=true;else if(Input.GetMouseButtonUp(0))HistoryRelease(p,-2,false);}
        }
        void DrawHistory(){
            var s=Safe();float k=K;Fill(s,new Color(.016f,.025f,.04f,1));
            var frame=new Rect(s.x+8*k,s.y+8*k,s.width-16*k,s.height-113*k);
            if(history.Texture)GUI.DrawTexture(frame,history.Texture,ScaleMode.ScaleToFit,false);
            if(history.Loading)GUI.Label(frame,"写真を読み込み中",button);
            if(!string.IsNullOrEmpty(history.Error))GUI.Label(frame,history.Error,button);
            var row=history.Display;if(row!=null){
                GUI.Label(new Rect(s.x+12*k,s.yMax-100*k,s.width-24*k,25*k),row.world+"   /   "+row.title,title);
                var desc=new GUIStyle(small){wordWrap=true,alignment=TextAnchor.UpperLeft};
                GUI.Label(new Rect(s.x+12*k,s.yMax-72*k,s.width-156*k,56*k),row.description,desc);
            }
            GUI.Label(new Rect(s.xMax-142*k,s.yMax-80*k,132*k,25*k),(history.Index+1)+" / "+history.Count,button);
            Bar(HistoryCloseRect(),"ゲームに戻る",true);
        }
        void OnApplicationFocus(bool focus){if(!focus){historyPointer=-99;pointerDown=false;pointerId=-99;ignoreRelease=false;rangeDrag=null;if(Ready)Save();}}
        void OnApplicationPause(bool paused){if(paused&&Ready)Save();}
        void Style(){
            float k=K;if(label!=null&&Mathf.Abs(k-guiScale)<.01f)return;guiScale=k;
            label=new GUIStyle(GUI.skin.label){fontSize=Mathf.RoundToInt(14*k),normal={textColor=Color.white},alignment=TextAnchor.MiddleLeft,clipping=TextClipping.Clip};
            title=new GUIStyle(label){fontSize=Mathf.RoundToInt(18*k),fontStyle=FontStyle.Bold};
            small=new GUIStyle(label){fontSize=Mathf.RoundToInt(11*k),normal={textColor=new Color(.72f,.83f,.89f)}};
            button=new GUIStyle(label){alignment=TextAnchor.MiddleCenter,wordWrap=true};
            if(!pixel){pixel=new Texture2D(1,1);pixel.SetPixel(0,0,Color.white);pixel.Apply();}
        }
        void Fill(Rect r,Color c){GUI.color=c;GUI.DrawTexture(r,pixel);GUI.color=Color.white;}
        void Bar(Rect r,string text,bool active=false,bool available=true,float alpha=1){Fill(r,available?active?new Color(.13f,.39f,.43f,.97f*alpha):new Color(.13f,.21f,.28f,.96f*alpha):new Color(.13f,.17f,.21f,.78f*alpha));GUI.color=new Color(1,1,1,available?alpha:.45f*alpha);GUI.Label(r,text,button);GUI.color=Color.white;}
        string Display(SourceControl s){
            string v=model.Get(s.id);
            if(s.kind=="bool")return v=="true"?"ON":"OFF";
            if(s.kind=="select")foreach(var o in s.options)if(o.value==v)return o.label;
            return v;
        }
        void DrawPanel(){
            var p=Panel();float k=K,alpha=Opacity("settingsPanel",Driving);Fill(p,new Color(.035f,.075f,.105f,.97f*alpha));
            GUI.Label(new Rect(p.x+12*k,p.y+7*k,p.width-150*k,42*k),"ゲーム設定",title);Bar(CloseRect(),"設定を閉じる ×",false,true,alpha);
            Rect c=Content();GUI.BeginGroup(c);
            foreach(var row in rows){
                var r=new Rect(0,row.y*k-scroll,c.width,row.h*k);if(r.yMax<0||r.yMin>c.height)continue;
                if(row.spec==null){GUI.Label(r,row.heading,small);continue;}
                var s=row.spec;bool ready=Available(s);GUI.color=new Color(1,1,1,ready?alpha:.55f*alpha);GUI.Label(new Rect(r.x,r.y,r.width,r.height*.35f),s.label+(ready?"":"  ·  移植確認待ち"),label);GUI.color=Color.white;
                var ctrl=new Rect(r.x,r.y+21*k,r.width,40*k);
                if(s.kind=="range"){
                    Fill(ctrl,new Color(.13f,.21f,.28f,.96f*alpha));float f=Mathf.InverseLerp(s.min,s.max,model.Number(s.id));var track=new Rect(ctrl.x+12*k,ctrl.center.y-3*k,ctrl.width-24*k,6*k);Fill(track,new Color(.27f,.39f,.44f,alpha));
                    Fill(new Rect(track.x,track.y,track.width*f,track.height),new Color(.18f,.69f,.72f,alpha));Fill(new Rect(track.x+track.width*f-5*k,track.center.y-12*k,10*k,24*k),new Color(.8f,.95f,.95f,alpha));GUI.Label(new Rect(ctrl.x,ctrl.y,ctrl.width,ctrl.height),Display(s),button);
                }else Bar(ctrl,s.kind=="action"?s.label:Display(s)+(s.kind=="select"?"  ▾":""),s.kind=="bool"&&model.Bool(s.id),ready,alpha);
            }
            GUI.EndGroup();
            if(contentHeight*k>c.height){float h=c.height*c.height/(contentHeight*k),f=MaxScroll()>.001f?scroll/MaxScroll():0;Fill(new Rect(c.xMax-3*k,c.y+(c.height-h)*f,3*k,h),new Color(.54f,.72f,.78f,alpha));}
            if(picker!=null){
                Fill(Safe(),new Color(0,0,0,.55f));var box=PickerPanel();Fill(box,new Color(.04f,.085f,.115f,.99f));GUI.Label(new Rect(box.x+12*k,box.y+3*k,box.width-24*k,44*k),picker.label+"    ×",title);
                var list=PickerContent();GUI.BeginGroup(list);
                for(int i=0;i<picker.options.Length;i++){var rr=new Rect(0,i*44*k-pickerScroll,list.width,41*k);if(rr.yMax<0||rr.yMin>list.height)continue;var o=picker.options[i];Bar(rr,o.label,model.Get(picker.id)==o.value);}
                GUI.EndGroup();
            }
        }
        void OpenLayout(){layoutOpen=true;layoutMode=Driving?"drive":"walk";layoutOrientation=Orientation;layoutIndex=0;layoutDraft=new SettingsModel(catalog,LayoutKeys);layoutDraft.Restore(model.Save());}
        string LayoutTarget=>LayoutKeys[layoutIndex];
        Rect LayoutFooter(){var s=Safe();return new Rect(s.xMin+8*K,s.yMax-152*K,s.width-16*K,144*K);}
        Rect Preview(){
            var s=Safe();float k=K;var outer=new Rect(s.xMin+10*k,s.yMin+10*k,s.width-20*k,s.height-170*k);
            float ratio=layoutOrientation=="landscape"?844f/390:390f/844;float w=Mathf.Min(outer.width,outer.height*ratio),h=w/ratio;
            return new Rect(outer.center.x-w*.5f,outer.center.y-h*.5f,w,h);
        }
        Rect PreviewRect(string key){var a=Preview();bool drive=layoutMode=="drive";return Place(key,BaseRect(key,a,drive),a,drive,layoutOrientation,layoutDraft);}
        LayoutOverride CurrentLayout(){
            var a=Preview();var old=layoutDraft.GetLayout(LayoutTarget,layoutMode,layoutOrientation);if(old!=null)return old;
            var r=PreviewRect(LayoutTarget);return new LayoutOverride{key=LayoutTarget,mode=layoutMode,orientation=layoutOrientation,x=(r.center.x-a.x)/a.width,y=(r.center.y-a.y)/a.height};
        }
        Rect FooterButton(int col,int row,int columns){var f=LayoutFooter();float k=K,w=(f.width-(columns+1)*6*k)/columns;return new Rect(f.x+6*k+col*(w+6*k),f.y+6*k+row*34*k,w,31*k);}
        Rect LayoutSlider(int i){var f=LayoutFooter();return new Rect(f.x+85*K,f.y+(74+28*i)*K,f.width-170*K,24*K);}
        void BeginLayout(Vector2 p){
            layoutMove=layoutScaleDrag=layoutOpacityDrag=false;
            if(LayoutSlider(0).Contains(p)){layoutScaleDrag=true;MoveLayout(p);return;}
            if(LayoutSlider(1).Contains(p)){layoutOpacityDrag=true;MoveLayout(p);return;}
            if(Preview().Contains(p)){
                for(int i=0;i<LayoutKeys.Length;i++)if(LayoutKeys[i]!="settingsPanel"&&PreviewRect(LayoutKeys[i]).Contains(p)){layoutIndex=i;break;}
                if(PreviewRect(LayoutTarget).Contains(p)){layoutMove=true;layoutGrab=p-PreviewRect(LayoutTarget).center;}
            }
        }
        void MoveLayout(Vector2 p){
            var c=CurrentLayout();if(layoutMove){var preview=Preview();var at=p-layoutGrab;c.x=(at.x-preview.x)/preview.width;c.y=(at.y-preview.y)/preview.height;layoutDraft.SetLayout(c);}
            else if(layoutScaleDrag||layoutOpacityDrag){var r=LayoutSlider(layoutScaleDrag?0:1);float f=Mathf.Clamp01((p.x-r.x)/r.width);if(layoutScaleDrag)c.scale=Mathf.Lerp(.8f,1.5f,f);else c.opacity=Mathf.Lerp(.35f,1,f);layoutDraft.SetLayout(c);}
        }
        void EndLayout(Vector2 p,bool canceled){
            bool was=layoutMove||layoutScaleDrag||layoutOpacityDrag;layoutMove=layoutScaleDrag=layoutOpacityDrag=false;if(was||dragged||canceled)return;
            if(FooterButton(0,0,4).Contains(p))layoutMode=layoutMode=="walk"?"drive":"walk";
            else if(FooterButton(1,0,4).Contains(p))layoutOrientation=layoutOrientation=="landscape"?"portrait":"landscape";
            else if(FooterButton(2,0,4).Contains(p))layoutIndex=(layoutIndex+LayoutKeys.Length-1)%LayoutKeys.Length;
            else if(FooterButton(3,0,4).Contains(p))layoutIndex=(layoutIndex+1)%LayoutKeys.Length;
            else if(FooterButton(0,1,3).Contains(p))layoutDraft.ResetLayout(layoutMode,layoutOrientation);
            else if(FooterButton(1,1,3).Contains(p)){layoutDraft=null;layoutOpen=false;}
            else if(FooterButton(2,1,3).Contains(p)){model=layoutDraft;layoutDraft=null;layoutOpen=false;Save();}
        }
        string LayoutLabel(string key){foreach(var t in catalog.layoutTargets)if(t.value==key)return t.label;return key;}
        void DrawLayout(){
            Fill(Safe(),new Color(.025f,.055f,.075f,.98f));var a=Preview();Fill(a,new Color(.15f,.23f,.27f));
            foreach(var key in LayoutKeys){if(key=="settingsPanel"&&key!=LayoutTarget)continue;var r=PreviewRect(key);Bar(r,LayoutLabel(key),key==LayoutTarget,true,layoutDraft.GetLayout(key,layoutMode,layoutOrientation)?.opacity??1);}
            var f=LayoutFooter();Fill(f,new Color(.04f,.10f,.13f,.99f));
            Bar(FooterButton(0,0,4),layoutMode=="walk"?"徒歩":"運転");Bar(FooterButton(1,0,4),layoutOrientation=="landscape"?"横画面":"縦画面");Bar(FooterButton(2,0,4),"前の対象");Bar(FooterButton(3,0,4),"次の対象");
            Bar(FooterButton(0,1,3),"初期配置");Bar(FooterButton(1,1,3),"閉じる");Bar(FooterButton(2,1,3),"保存して適用",true);
            var value=CurrentLayout();
            for(int i=0;i<2;i++){var r=LayoutSlider(i);float t=i==0?Mathf.InverseLerp(.8f,1.5f,value.scale):Mathf.InverseLerp(.35f,1,value.opacity);GUI.Label(new Rect(f.x+6*K,r.y,80*K,r.height),i==0?"大きさ":"透明度",small);Fill(new Rect(r.x,r.center.y-3*K,r.width,6*K),new Color(.28f,.43f,.48f));Fill(new Rect(r.x+r.width*t-6*K,r.y,12*K,r.height),Color.white);GUI.Label(new Rect(r.xMax+6*K,r.y,70*K,r.height),Mathf.RoundToInt((i==0?value.scale:value.opacity)*100)+"%",small);}
            GUI.Label(new Rect(f.x+6*K,f.yMax-18*K,f.width-12*K,18*K),LayoutLabel(LayoutTarget)+" · ドラッグして配置",small);
        }
        void OnGUI(){
            if(!Ready||captureFrame||Event.current.type!=EventType.Repaint)return;Style();GUI.depth=-250;
            if(HistoryOpen){DrawHistory();return;}
            if(capturePanelOpen){DrawCapture();return;}
            if(layoutOpen){DrawLayout();return;}
            if(Open)DrawPanel();else if(!(player.parking&&(player.parking.MenuOpen||player.parking.Following)||player.activities&&player.activities.MenuOpen||player.driver&&player.driver.traffic&&player.driver.traffic.MapOpen))Bar(Actual("settingsButton",Driving),"設定",false,true,Opacity("settingsButton",Driving));
            if(!hudHidden&&!Open&&(model.Bool("debugToggle62")||model.Bool("trafficDebug55"))){var area=Safe();var d=player.driver;var t=d?d.traffic:null;var a=player.activities;var r=new Rect(area.x+10*K,area.y+79*K,370*K,95*K);Fill(r,new Color(.04f,.08f,.11f,.83f));string info="";if(model.Bool("debugToggle62")){info="接触 "+(d?d.CollisionHits:0)+" · "+(d?d.LastCollision:"なし");if(t)info+="\n"+t.DebugSummary;if(a)info+="\n"+a.DebugSummary;}if(model.Bool("trafficDebug55")&&t)info+="\n"+t.SignalDebugSummary;var debugStyle=new GUIStyle(small){wordWrap=true,alignment=TextAnchor.UpperLeft};GUI.Label(new Rect(r.x+6*K,r.y+4*K,r.width-12*K,r.height-8*K),info,debugStyle);}
            if(!hudHidden&&!Open&&model.Bool("telemetryToggle59")){var s=Safe();var p=player.driver&&player.driver.Mounted?player.carRoot.transform.position:player.Feet;GUI.Label(new Rect(s.x+10*K,s.y+45*K,420*K,30*K),"X "+p.x.ToString("0.0")+"  Y "+p.y.ToString("0.0")+"  Z "+(-p.z).ToString("0.0")+"  方位 "+player.CameraYaw.ToString("0.0"),small);}
            if(Time.unscaledTime<noticeUntil){var s=Safe();var r=new Rect(s.center.x-190*K,s.yMax-48*K,380*K,36*K);Bar(r,notice);}
        }
        void OnDestroy(){history?.Dispose();if(pixel)Destroy(pixel);}
    }
}
