using System;
using UnityEngine;
using UnityEngine.Rendering;
using World159.U04;
using World159.U05;
using World159.U06;
using World159.U07;
namespace World159.U08 {
    [Serializable] public sealed class SourceVehicleMesh {public string role,sourceNode,sourceGeometry;public float[] positions,normals,uv,color;public int[] indices;public float roughness,metalness;}
    [Serializable] public sealed class SourceVehicleMeshes {public string schema;public SourceVehicleMesh[] meshes;}
    [DefaultExecutionOrder(25)]
    public sealed class World159U08Activities : MonoBehaviour {
        public World159U04GaragePlayer player;public World159U05Driving driver;public World159U06Traffic traffic;
        public Mesh[] meshes;public Material[] materials;
        public bool MenuOpen{get;private set;}
        public bool Ready{get;private set;}
        ActivityData data;AircraftRoutes air;World159WaterGrid water;
        readonly ActivityRun run=new ActivityRun();readonly PoliceRules police=new PoliceRules();
        const string SaveKey="world159_native_activity_v1";
        readonly Matrix4x4[][] matrices={new Matrix4x4[12],new Matrix4x4[24],new Matrix4x4[12],new Matrix4x4[6],new Matrix4x4[6],new Matrix4x4[6]};
        readonly int[] counts=new int[6];
        static readonly float[] aircraftScale={.88f,1,1.18f},wingWidths={4.3f,5.5f,5.8f},wingLengths={.78f,1.09f,1.38f},tailHeights={.55f,.77f,.96f},tailLengths={.39f,.5f,.62f};
        static readonly int[] airLevels={0,3,4,8,12},seaLevels={0,2,4,6};
        int selected,quality,airCount=3,shipCount=6;double clock;float accumulator;
        string notice="";GUIStyle label,entry,small,title;float lastGuiScale;
        public ActivityPoint Target=>run.Target;
        public int RequestedAirCount=>airCount;public int RequestedShipCount=>shipCount;public bool PoliceEnabled=>police.Enabled;
        public string SelectedActivity=>Ready?data.catalog[selected].id:"urban";
        public string DebugSummary {get{if(!Ready)return "飛行機 -- / 船 --";string plane="--",ship="--";if(EffectiveAircraftCount>0){var p=air.Plane(0,clock);plane=p.phase+" "+p.x.ToString("0.0")+","+p.z.ToString("0.0");}if(EffectiveShipCount>0&&data.routes.Length>0){var p=AircraftRoutes.Ship(data.routes[0],clock,data.shipSurface);ship=p.x.ToString("0.0")+","+p.z.ToString("0.0");}return "飛行機1 "+plane+" · 船1 "+ship;}}
        public int EffectiveAircraftCount=>Math.Min(airCount,quality==0?4:12);public int EffectiveShipCount=>Math.Min(shipCount,quality==0?2:6);
        public void SetRequestedCounts(int air,int ships,int budget){airCount=Mathf.Clamp(air,0,12);shipCount=Mathf.Clamp(ships,0,6);quality=Mathf.Clamp(budget,0,2);accumulator=1;}
        public void SetPolice(bool value){police.Enable(value);if(!value&&traffic&&traffic.Simulation!=null)traffic.Simulation.PoliceTargetId=-1;}
        public bool SelectActivity(string id){if(!Ready)return false;for(int i=0;i<data.catalog.Length;i++)if(data.catalog[i].id==id){selected=i;return true;}return false;}
        public bool StartSelected(){if(!Ready||!driver.Outdoor||!driver.Mounted){notice="乗車して屋外へ出てから開始";return false;}run.Start(data.catalog[selected]);notice="最初のチェックポイントへ移動";MenuOpen=false;return true;}
        public void StopSelected(){if(!Ready)return;run.Stop();notice="自由探索";}
        void Awake(){
            try{var a=Resources.Load<TextAsset>("World159/U08/activities");var w=Resources.Load<TextAsset>("World159/U07/water-grid");if(!a||!w||!player||!driver||!traffic||meshes==null||meshes.Length!=6||materials==null||materials.Length!=6)throw new InvalidOperationException("Original U08 assembly missing");
                for(int i=0;i<6;i++)if(!meshes[i]||!materials[i])throw new InvalidOperationException("Source vehicle asset missing");
                data=JsonUtility.FromJson<ActivityData>(a.text);data.Validate();water=new World159WaterGrid(w.bytes);air=new AircraftRoutes(data.airport);airCount=data.counts.planes;shipCount=Math.Min(data.counts.ships,2);
                try{if(PlayerPrefs.HasKey(SaveKey))run.Restore(JsonUtility.FromJson<ActivitySave>(PlayerPrefs.GetString(SaveKey)),data.catalog);}catch(Exception e){Debug.LogWarning("U08 progress load: "+e.Message);}
                driver.LandCollision+=OnLandCollision;Ready=true;
            }catch(Exception e){Debug.LogException(e);enabled=false;}
        }
        void OnLandCollision(){if(driver.Mounted&&driver.Outdoor&&driver.LandDriving)police.Raise(1);}
        static Vector3 Pos(AirSeaPose p)=>new Vector3((float)p.x,(float)p.y,(float)-p.z);
        // Reflect the original Three.js Z coordinate and YXZ Euler order, not the existing car-facing convention.
        static Quaternion Rot(double yaw,double pitch=0,double bank=0)=>Quaternion.AngleAxis((float)(-yaw*Mathf.Rad2Deg),Vector3.up)*Quaternion.AngleAxis((float)(-pitch*Mathf.Rad2Deg),Vector3.right)*Quaternion.AngleAxis((float)(bank*Mathf.Rad2Deg),Vector3.forward);
        void Add(int mesh,AirSeaPose p,Vector3 scale,double pitch=0)=>Add(mesh,Pos(p),Rot(p.yaw,pitch,p.bank),scale);
        void Add(int mesh,Vector3 p,Quaternion q,Vector3 scale){int index=counts[mesh];if(index<matrices[mesh].Length){matrices[mesh][index]=Matrix4x4.TRS(p,q,scale);counts[mesh]++;}}
        static float Distance2D(AirSeaPose p,Vector3 focus){float x=(float)p.x-focus.x,z=(float)-p.z-focus.z;return x*x+z*z;}
        void UpdateMatrices(Vector3 focus){
            Array.Clear(counts,0,counts.Length);
            int planes=Math.Min(airCount,quality==0?4:12),ships=Math.Min(shipCount,quality==0?2:6);
            for(int i=0;i<planes;i++){
                var p=air.Plane(i,clock);if(Distance2D(p,focus)>950*950)continue;
                int k=i%3;float v=(i<2?3.6f:1)*aircraftScale[k];var q=Rot(p.yaw,0,p.bank);Vector3 pos=Pos(p),back=new Vector3((float)-Math.Sin(p.yaw),0,(float)Math.Cos(p.yaw));
                Add(0,p,Vector3.one*v,Math.PI/2);Add(1,pos,q,new Vector3(wingWidths[k]*v,.11f,wingLengths[k]*v));
                Add(1,pos+back*1.31f+Vector3.up*.25f,q,new Vector3(2.1f*v,.1f,.49f));
                Add(2,pos+back*1.3f+Vector3.up*.54f,q,new Vector3(.13f,tailHeights[k],tailLengths[k]));
            }
            for(int i=0;i<ships;i++){
                var route=data.routes[i];var p=AircraftRoutes.Ship(route,clock,data.shipSurface);float radius=quality==0?410:720;
                if(Distance2D(p,focus)>radius*radius||!water.Sample(p.x,p.z,out var w)||w.Depth<4)continue;
                p.y=w.surface+.28;float v=route.id%4==0?1.22f:1;Vector3 pos=Pos(p),back=new Vector3((float)-Math.Sin(p.yaw),0,(float)Math.Cos(p.yaw));var q=Rot(p.yaw);
                Add(3,p,new Vector3(2.1f*v,2.8f*v,1.2f),Math.PI/2);
                Add(4,pos+Vector3.up*.67f,q,new Vector3(2.2f*v,1,6.9f*v));
                Add(5,pos+back*1.23f+Vector3.up*1.46f,q,new Vector3(1.38f*v,1,1.7f*v));
            }
        }
        string Mode(){if(!driver.MorphAvailable)return "land";var v=driver.morph;if(v.Mode==NexusMode.Dive)return "dive";if(v.Mode==NexusMode.Sea)return "sea";if(v.FlightFraction>.75)return "air";return "land";}
        static string ModeName(string mode)=>mode=="land"?"陸上":mode=="air"?"飛行":mode=="sea"?"海上":"潜航";
        void LateUpdate(){
            if(!Ready)return;float dt=Mathf.Min(Time.deltaTime,.1f);clock+=dt;
            if(!driver.Outdoor){MenuOpen=false;traffic.ActivityTarget=null;Array.Clear(counts,0,counts.Length);accumulator=1;return;}
            Vector3 focus=driver.Mounted?driver.car.transform.position:player.Feet;
            if(traffic.MapOpen)MenuOpen=false;
            string mode=Mode();bool eligible=driver.Mounted&&!driver.Transferring;
            if(!(player.settings&&player.settings.ModalFreeze)&&run.Tick(dt,mode,focus.x,focus.y,-focus.z,eligible)){notice="完了 "+run.LastElapsed.ToString("0.00")+"秒 / ベスト "+run.Last.best.ToString("0.00")+"秒";if(run.Last.reward>0)notice+=" / 累計報酬 "+run.Last.reward;PlayerPrefs.SetString(SaveKey,JsonUtility.ToJson(run.Save()));PlayerPrefs.Save();}
            if(traffic.Simulation!=null)police.Tick(dt,eligible&&mode=="land",new Pose(focus.x,-focus.z,driver.SourceYaw),driver.Speed,traffic.Simulation);
            traffic.ActivityTarget=run.Target==null?(Pose?)null:new Pose(run.Target.x,run.Target.z);
            accumulator+=dt;float interval=quality==0?.16f:quality==1?.08f:.05f;
            if(accumulator>=interval){accumulator=0;UpdateMatrices(focus);}
            for(int i=0;i<6;i++)if(counts[i]>0){if(SystemInfo.supportsInstancing)Graphics.DrawMeshInstanced(meshes[i],0,materials[i],matrices[i],counts[i],null,ShadowCastingMode.Off,true,gameObject.layer,null,LightProbeUsage.Off);else for(int j=0;j<counts[i];j++)Graphics.DrawMesh(meshes[i],matrices[i][j],materials[i],gameObject.layer);}
        }
        float Scale()=>Mathf.Max(.68f,Mathf.Min(Screen.safeArea.width/844f,Screen.safeArea.height/390f));
        Rect OpenRect(){Rect s=Screen.safeArea;float k=Scale();return new Rect(s.center.x-62*k,Screen.height-s.yMax+10*k,124*k,36*k);}
        Rect Panel(){Rect s=Screen.safeArea;float k=Scale(),w=Mathf.Min(s.width-24*k,680*k),h=Mathf.Min(s.height-16*k,370*k);return new Rect(s.center.x-w/2,Screen.height-s.yMax+(s.height-h)/2,w,h);}
        Rect Item(int i){Rect p=Panel();float k=Scale(),w=(p.width-30*k)/2,h=(p.height-136*k)/5;return new Rect(p.x+10*k+(i/5)*(w+10*k),p.y+44*k+(i%5)*h,w,h-4*k);}
        Rect Control(int i){Rect p=Panel();float k=Scale(),w=(p.width-40*k)/3;return new Rect(p.x+10*k+(i%3)*(w+10*k),p.yMax-(i/3==0?82:42)*k,w,36*k);}
        static Vector2 GuiPoint(Vector2 point)=>new Vector2(point.x,Screen.height-point.y);
        public bool Consume(Vector2 p){if(!Ready||!driver.Outdoor||traffic.MapOpen)return false;if(!MenuOpen&&OpenRect().Contains(p)){MenuOpen=true;return true;}return MenuOpen;}
        public void HandleMenuInput(){if(!MenuOpen)return;if(Input.touchCount>0){for(int i=0;i<Input.touchCount;i++){var t=Input.GetTouch(i);if(t.phase==TouchPhase.Began){MenuPress(GuiPoint(t.position));break;}}}else if(Input.GetMouseButtonDown(0))MenuPress(GuiPoint(Input.mousePosition));if(Input.GetKeyDown(KeyCode.Escape))MenuOpen=false;}
        void MenuPress(Vector2 p){
            for(int i=0;i<data.catalog.Length;i++)if(Item(i).Contains(p)){selected=i;return;}
            for(int i=0;i<6;i++)if(Control(i).Contains(p)){switch(i){
                case 0:if(driver.Outdoor&&driver.Mounted){run.Start(data.catalog[selected]);notice="最初のチェックポイントへ移動";MenuOpen=false;}else notice="乗車後に開始してください";break;
                case 1:run.Stop();notice="自由探索";break;
                case 2:MenuOpen=false;break;
                case 3:police.Enable(!police.Enabled);if(!police.Enabled&&traffic.Simulation!=null)traffic.Simulation.PoliceTargetId=-1;break;
                case 4:airCount=airLevels[(Array.IndexOf(airLevels,airCount)+1)%airLevels.Length];quality=airCount>4||shipCount>2?1:0;accumulator=1;break;
                case 5:shipCount=seaLevels[(Array.IndexOf(seaLevels,shipCount)+1)%seaLevels.Length];quality=airCount>4||shipCount>2?1:0;accumulator=1;break;
            }return;}
        }
        void InitGui(){float k=Scale();if(label!=null&&Mathf.Abs(lastGuiScale-k)<.001f)return;lastGuiScale=k;label=new GUIStyle(GUI.skin.label){fontSize=Mathf.RoundToInt(14*k),normal={textColor=Color.white},alignment=TextAnchor.MiddleCenter};small=new GUIStyle(label){fontSize=Mathf.RoundToInt(11*k)};entry=new GUIStyle(label){fontSize=Mathf.RoundToInt(13*k),alignment=TextAnchor.MiddleLeft,wordWrap=true,padding=new RectOffset(7,7,1,1)};title=new GUIStyle(label){fontSize=Mathf.RoundToInt(18*k),fontStyle=FontStyle.Bold};}
        static void Fill(Rect r,Color c){GUI.color=c;GUI.DrawTexture(r,Texture2D.whiteTexture);GUI.color=Color.white;}
        void DrawControl(Rect r,string text,bool active=false){Fill(r,active?new Color(.1f,.43f,.34f,.98f):new Color(.14f,.23f,.29f,.96f));GUI.Label(r,text,label);}
        void OnGUI(){if(Event.current.type!=EventType.Repaint)return;if(!Ready||!driver.Outdoor||traffic.MapOpen||player&&player.settings&&player.settings.SuppressGameHud)return;InitGui();GUI.depth=-100;float k=Scale();Rect open=OpenRect();
            if(!MenuOpen){DrawControl(open,"レース・任務");if(police.Level>0)GUI.Label(new Rect(open.x-8*k,open.yMax,140*k,24*k),"警戒 "+police.Level+" / 3",label);
                if(run.Route!=null){var p=driver.car.transform.position;var t=run.Target;double dx=t.x-p.x,dz=t.z+p.z,dist=Math.Sqrt(dx*dx+dz*dz);string line=run.Route.name+"  "+run.Index+"/"+run.Route.points.Length+"  "+run.Elapsed.ToString("0.0")+"秒";
                    var s=Screen.safeArea;Rect hud=new Rect(s.center.x-170*k,open.yMax+26*k,340*k,44*k);Fill(hud,new Color(.04f,.10f,.14f,.82f));GUI.Label(new Rect(hud.x,hud.y,hud.width,22*k),line,label);GUI.Label(new Rect(hud.x,hud.y+22*k,hud.width,22*k),ModeName(run.Route.mode)+" / 次の目標 "+Math.Round(dist)+"m"+(t.hasAltitude?" / 高度 "+Math.Round(t.y)+"m":""),label);
                    if(player.view){Vector3 wp=new Vector3((float)t.x,t.hasAltitude?(float)t.y:.9f,(float)-t.z),sp=player.view.WorldToScreenPoint(wp);if(sp.z>0){var r=new Rect(sp.x-41*k,Screen.height-sp.y-10*k,82*k,20*k);if(r.x>0&&r.xMax<Screen.width&&r.y>110*k&&r.yMax<Screen.height-100*k){Fill(r,new Color(.09f,.40f,.28f,.85f));GUI.Label(r,"目標 "+Math.Round(dist)+"m",small);}}}
                }else if(run.Last!=null)GUI.Label(new Rect(open.center.x-160*k,open.yMax+28*k,320*k,25*k),notice,label);return;}
            Fill(new Rect(0,0,Screen.width,Screen.height),new Color(.02f,.06f,.09f,.96f));Rect p0=Panel();Fill(p0,new Color(.07f,.13f,.18f,1));GUI.Label(new Rect(p0.x,p0.y+6*k,p0.width,30*k),"レース・ミッション",title);
            for(int i=0;i<data.catalog.Length;i++){var route=data.catalog[i];Rect r=Item(i);Fill(r,i==selected?new Color(.12f,.40f,.34f,1):new Color(.14f,.22f,.28f,1));string text=route.name+" / "+ModeName(route.mode);if(run.Results.TryGetValue(route.id,out var result))text+="  "+result.best.ToString("0.0")+"秒";GUI.Label(r,text,entry);}
            DrawControl(Control(0),driver.Mounted?"開始":"乗車後に開始",driver.Mounted);DrawControl(Control(1),"中止");DrawControl(Control(2),"閉じる");
            DrawControl(Control(3),police.Enabled?"警察AI: ON":"警察AI: OFF",police.Enabled);DrawControl(Control(4),"航空機: "+Math.Min(airCount,quality==0?4:12));DrawControl(Control(5),"船舶: "+Math.Min(shipCount,quality==0?2:6));
        }
        void OnDestroy(){if(driver)driver.LandCollision-=OnLandCollision;if(traffic)traffic.ActivityTarget=null;}
    }
}
